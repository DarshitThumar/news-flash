import re

from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit


def clean_text(value):

    if not isinstance(value, str):
        return value

    # Remove unnecessary whitespace
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def clean_url(value):

    if value is None:
        return None

    if not isinstance(value, str):
        return None

    value = value.strip()

    if not value:
        return None

    try:

        parsed = urlsplit(value)

        if parsed.scheme.lower() not in ("http", "https"):
            return None

        if not parsed.hostname:
            return None

        # Validate hostname and port
        parsed.port

        netloc = parsed.netloc.lower()

        return urlunsplit((

            parsed.scheme.lower(),

            netloc,

            parsed.path,

            parsed.query,

            ""

        ))

    except ValueError:

        return None


def clean_date(value):

    if not isinstance(value, str):
        return None

    try:

        date = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if date.tzinfo is None:

            date = date.replace(
                tzinfo=timezone.utc
            )

        date = date.astimezone(timezone.utc)

        return date.isoformat().replace(
            "+00:00",
            "Z"
        )

    except ValueError:

        return None


def sanitize_article(article):

    sanitized = article.copy()

    # Clean textual fields
    text_fields = [

        "title",
        "description",
        "content",
        "source",
        "keyword",
        "language",
        "country"

    ]

    for field in text_fields:

        sanitized[field] = clean_text(
            sanitized.get(field)
        )

    # Clean URLs
    url_fields = [

        "url",
        "image_url",
        "source_url"

    ]

    for field in url_fields:

        sanitized[field] = clean_url(
            sanitized.get(field)
        )

    # Standardize timestamps
    sanitized["published_at"] = clean_date(
        sanitized.get("published_at")
    )

    sanitized["collected_at"] = clean_date(
        sanitized.get("collected_at")
    )

    # Handle missing optional values
    for field in [

        "description",
        "content",
        "keyword"

    ]:

        if sanitized.get(field) is None:
            sanitized[field] = ""

    if not sanitized.get("source"):
        sanitized["source"] = "Unknown"

    if not sanitized.get("language"):
        sanitized["language"] = "en"

    if not sanitized.get("country"):
        sanitized["country"] = "in"

    return sanitized


def sanitize_news(articles):

    sanitized_articles = []

    for article in articles:

        sanitized = sanitize_article(article)

        sanitized_articles.append(sanitized)

    return sanitized_articles