<<<<<<< HEAD
# news-flash
=======
# NewsFlash

A small Python news-analysis exercise built around the [NewsData.io API](https://newsdata.io/register?utm_source=chatgpt.com). It also accepts up to two RSS feed URLs. NewsData.io's current free plan is documented as limited to 200 API credits per day and the previous 48 hours of news; the API key is required for live collection.

## Setup

1. Create a NewsData.io account at the link above and copy your API key.
2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies and configure environment values:

   ```powershell
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

4. Put your key in `.env` as `NEWSDATA_API_KEY=...`.
5. Start the dashboard:

   ```powershell
   streamlit run app.py
   ```

`GEMINI_API_KEY` enables source-grounded summaries and claim comparisons (the default provider is Gemini when this key is set). Set `LLM_PROVIDER=openai` and `OPENAI_API_KEY` to use OpenAI instead. Do not put a Gemini key in `OPENAI_API_KEY`. `DATABASE_PATH` defaults to `data/news.db`; article URLs are unique in SQLite so repeated fetches do not create duplicates. The app does not need an LLM key to collect, store, embed, cluster, or rank headlines.

## Exercise checklist

1. **Collect and normalize:** NewsData.io latest-news endpoint plus optional RSS parsing; records include headline, publication date, source, description, and URL.
2. **Persist and deduplicate:** SQLite articles table with a unique normalized URL.
3. **Headline embeddings:** TF-IDF numerical vectors for up to 20 headlines, persisted as JSON.
4. **Similarity:** cosine-similarity matrix.
5. **Manual pair labels:** `data/manual_article_pairs.csv`.
6. **Event clusters:** DBSCAN grouping over headline-vector cosine distances.
7. **User profiles:** Technology, Climate, and Business keyword profiles with ranked matches.
8. **Grounded summary:** Gemini JSON output restricted to supplied articles and checked source IDs (OpenAI is also supported).
9. **Claim pairs:** Twenty labeled fixtures in `data/claim_pairs.csv`; Gemini returns entailment, contradiction, or neutral predictions.
10. **LangGraph:** fetch → analyze → optional summarize, with empty-feed conditional routing.
11. **Failure simulations:** unit tests cover missing API/LLM credentials, an unavailable database path, empty feed behavior, and failed email execution logging. Live feed/network failures are displayed in the dashboard.
12. **Dashboard:** Streamlit collection, exploration, similarity, clusters, recommendations, summaries, and claim comparison.
13. **Scheduled test email:** Configure SMTP values in `.env`; run once with `python -m newsflash.emailer --once`, or schedule daily at `EMAIL_TEST_HOUR` / `EMAIL_TEST_MINUTE`. Results are appended to `logs/email-executions.jsonl`.

Run the local tests with:

```powershell
python -m unittest discover -s tests -v
```

The sample claim statements are deliberately simple test fixtures, not real-world reporting. Never commit `.env` or share API credentials.
>>>>>>> master
