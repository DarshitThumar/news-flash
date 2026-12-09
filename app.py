from __future__ import annotations

import csv
import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from newsflash.analysis import PROFILES, cluster_articles, headline_embeddings, rank_for_profile, similarity_matrix
from newsflash.llm import LLMService
from newsflash.models import Article
from newsflash.sources import NewsDataClient, fetch_rss
from newsflash.storage import NewsStore
from newsflash.workflow import build_workflow

load_dotenv()
st.set_page_config(page_title="NewsFlash", page_icon="🗞️", layout="wide")
st.title("NewsFlash")
st.caption("Collect, de-duplicate, group, and summarize news headlines.")

database_path = os.getenv("DATABASE_PATH", "data/news.db")
store = NewsStore(database_path)

collect_tab, explore_tab, llm_tab, workflow_tab = st.tabs(
    ["Collect", "Explore", "Summaries & claims", "Workflow"]
)

with collect_tab:
    source_choice = st.radio("News source", ["NewsData.io", "RSS"], horizontal=True)
    if source_choice == "NewsData.io":
        query = st.text_input("Search terms (optional)", placeholder="climate, technology...")
        if st.button("Fetch latest articles", type="primary"):
            try:
                client = NewsDataClient(os.getenv("NEWSDATA_API_KEY", ""))
                articles = client.fetch(query=query, limit=20)
                inserted = store.add_articles(articles)
                st.success(f"Fetched {len(articles)} articles; added {inserted} new records.")
                if not articles:
                    st.info("The feed returned no articles. Try another query later.")
            except Exception as error:
                st.error(f"NewsData.io collection failed: {error}")
    else:
        feed_urls = st.text_area(
            "RSS feed URLs (one per line)",
            value=os.getenv("RSS_FEEDS", ""),
            placeholder="https://example.com/feed.xml",
        )
        if st.button("Fetch RSS feeds", type="primary"):
            urls = [url.strip() for url in feed_urls.splitlines() if url.strip()]
            if not urls:
                st.warning("Enter at least one RSS feed URL.")
            else:
                fetched: list[Article] = []
                errors: list[str] = []
                for url in urls[:2]:
                    try:
                        fetched.extend(fetch_rss(url))
                    except Exception as error:
                        errors.append(f"{url}: {error}")
                if fetched:
                    inserted = store.add_articles(fetched)
                    st.success(f"Fetched {len(fetched)} articles; added {inserted} new records.")
                else:
                    st.info("No articles were returned from the selected feeds.")
                for error in errors:
                    st.error(f"RSS collection failed: {error}")

with explore_tab:
    articles = store.list_articles(limit=100)
    st.subheader(f"Stored articles ({len(articles)})")
    if articles:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Headline": article.title,
                        "Date": article.published_at,
                        "Source": article.source,
                        "URL": article.url,
                    }
                    for article in articles
                ]
            ),
            width="stretch",
            hide_index=True,
        )
        sample = articles[:20]
        if st.button("Embed and group first 20 headlines"):
            vectors = headline_embeddings(sample)
            store.save_embeddings(
                {
                    article.article_id: vector
                    for article, vector in zip(sample, vectors)
                    if article.article_id is not None
                }
            )
            st.session_state["embedding_vectors"] = vectors
            st.success(f"Generated and saved {len(vectors)} numerical TF-IDF vectors.")
        vectors = st.session_state.get("embedding_vectors")
        if vectors:
            st.caption("Cosine similarity matrix")
            st.dataframe(
                pd.DataFrame(similarity_matrix(vectors)),
                width="stretch",
                hide_index=True,
            )
            groups = cluster_articles(sample[: len(vectors)], vectors)
            st.caption(f"Related headline clusters ({len(groups)})")
            for number, group in enumerate(groups, 1):
                with st.expander(f"Event cluster {number} ({len(group)} headlines)"):
                    for article in group:
                        st.markdown(f"- [{article.title}]({article.url})")
        st.subheader("Profile recommendations")
        for profile in PROFILES:
            ranked = rank_for_profile(articles, profile)[:5]
            with st.expander(f"{profile.name} ({len(ranked)} matches)"):
                if ranked:
                    for article, score in ranked:
                        st.markdown(f"- [{article.title}]({article.url}) — score {score}")
                else:
                    st.write("No keyword matches yet.")
    else:
        st.info("Collect articles first. The NewsData.io API key is configured in `.env`.")

with llm_tab:
    articles = store.list_articles(limit=100)
    st.subheader("Source-grounded summary")
    if st.button("Summarize latest five articles", disabled=not articles):
        try:
            summary = LLMService().summarize(articles[:5])
            st.write(summary["summary"])
            for point in summary["key_points"]:
                st.markdown(f"- {point}")
            st.caption("Sources")
            for url in summary["source_urls"]:
                st.markdown(f"- {url}")
        except Exception as error:
            st.error(f"Summary generation failed: {error}")

    st.subheader("Claim comparison")
    claim_file = Path("data/claim_pairs.csv")
    with claim_file.open(encoding="utf-8", newline="") as file:
        claim_rows = list(csv.DictReader(file))
    count = st.selectbox("Number of claim pairs", [10, 20], index=0)
    if st.button("Compare claims"):
        pairs = [(row["claim_a"], row["claim_b"]) for row in claim_rows[:count]]
        try:
            predictions = LLMService().compare_claims(pairs)
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Claim A": row["claim_a"],
                            "Claim B": row["claim_b"],
                            "Manual label": row["label"],
                            "Prediction": prediction["label"],
                        }
                        for row, prediction in zip(claim_rows, predictions)
                    ]
                ),
                width="stretch",
                hide_index=True,
            )
        except Exception as error:
            st.error(f"Claim comparison failed: {error}")

with workflow_tab:
    st.write("Three connected LangGraph nodes: fetch → analyze → (optionally) summarize.")
    workflow_query = st.text_input("Workflow search terms", key="workflow_query")
    include_summary = st.checkbox("Include source-grounded summary")
    if st.button("Run workflow"):
        try:
            client = NewsDataClient(os.getenv("NEWSDATA_API_KEY", ""))

            def analyze(items: list[Article]) -> dict[str, int]:
                return {"articles": len(items), "embedding_vectors": len(headline_embeddings(items))}

            def summarize(items: list[Article]):
                return LLMService().summarize(items[:5])

            workflow = build_workflow(
                lambda query: client.fetch(query=query, limit=20),
                analyze,
                summarize,
            )
            result = workflow.invoke(
                {"query": workflow_query, "summarize": include_summary}
            )
            st.json(
                {
                    "fetched_articles": len(result.get("articles", [])),
                    "analysis": result.get("analysis"),
                    "summary": result.get("summary"),
                }
            )
        except Exception as error:
            st.error(f"Workflow failed: {error}")

st.sidebar.caption(f"Database: `{database_path}`")
st.sidebar.caption("Keep API keys in `.env`; never commit that file.")
