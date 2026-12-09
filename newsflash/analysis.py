from __future__ import annotations

from dataclasses import dataclass

from sklearn.cluster import DBSCAN
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from newsflash.models import Article


@dataclass(frozen=True)
class UserProfile:
    name: str
    keywords: tuple[str, ...]


PROFILES = (
    UserProfile("Technology", ("technology", "AI", "software", "chip", "cybersecurity")),
    UserProfile("Climate", ("climate", "energy", "emissions", "renewable", "environment")),
    UserProfile("Business", ("business", "market", "company", "finance", "economy")),
)


def headline_embeddings(articles: list[Article]) -> list[list[float]]:
    if not articles:
        return []
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        matrix = vectorizer.fit_transform([article.title for article in articles])
    except ValueError:
        matrix = TfidfVectorizer().fit_transform([" ".join([a.title, "news"]) for a in articles])
    return matrix.toarray().tolist()


def similarity_matrix(embeddings: list[list[float]]) -> list[list[float]]:
    if not embeddings:
        return []
    return cosine_similarity(embeddings).tolist()


def cluster_articles(
    articles: list[Article], embeddings: list[list[float]], threshold: float = 0.65
) -> list[list[Article]]:
    if not articles or len(articles) != len(embeddings):
        return []
    similarities = cosine_similarity(embeddings)
    labels = DBSCAN(eps=1 - threshold, min_samples=2, metric="precomputed").fit_predict(
        1 - similarities
    )
    clusters: dict[int, list[Article]] = {}
    for article, label in zip(articles, labels):
        if label >= 0:
            clusters.setdefault(int(label), []).append(article)
    return list(clusters.values())


def rank_for_profile(articles: list[Article], profile: UserProfile) -> list[tuple[Article, int]]:
    scored: list[tuple[Article, int]] = []
    for article in articles:
        text = f"{article.title} {article.description}".casefold()
        score = sum(text.count(keyword.casefold()) for keyword in profile.keywords)
        if score:
            scored.append((article, score))
    return sorted(scored, key=lambda item: (-item[1], item[0].published_at))
