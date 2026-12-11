import json
import hashlib

from pathlib import Path


RAW_FILE = Path("data/raw/news.json")

NORMALIZED_FILE = Path(
    "data/normalized/normalized_news.json"
)


def generate_article_id(article):

    url = article.get("url")

    if url:

        unique_value = url.lower().strip()

    else:

        unique_value = (
            str(article.get("title", "")).lower().strip()
            + str(article.get("source", "")).lower().strip()
        )

    return hashlib.sha256(
        unique_value.encode("utf-8")
    ).hexdigest()[:16]


def normalize_article(article):

    source = article.get("source") or {}

    # Support different API response structures
    if isinstance(source, dict):
        source_name = source.get("name")
        source_url = source.get("url")
    else:
        source_name = source
        source_url = article.get("source_url")

    normalized = {

        "article_id": generate_article_id(article),

        "title": article.get("title"),

        "description": article.get("description"),

        "content": article.get("content"),

        "url": article.get("url"),

        "image_url": (
            article.get("image_url")
            or article.get("image")
            or article.get("urlToImage")
        ),

        "published_at": (
            article.get("published_at")
            or article.get("publishedAt")
        ),

        "source": source_name,

        "source_url": source_url,

        "keyword": article.get("keyword"),

        "collected_at": article.get("collected_at"),

        "language": article.get("language") or "en",

        "country": article.get("country") or "in"
    }

    return normalized


def normalize_news(articles):

    normalized_articles = []

    for article in articles:

        if not isinstance(article, dict):
            continue

        normalized = normalize_article(article)

        normalized_articles.append(normalized)

    return normalized_articles


def save_normalized_news(articles):

    NORMALIZED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        NORMALIZED_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            articles,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Normalized data saved: {NORMALIZED_FILE}")