import re

from urllib.parse import urlsplit, urlunsplit


def normalize_title(title):

    title = title.lower().strip()

    title = re.sub(
        r"[^\w\s]",
        "",
        title
    )

    title = re.sub(
        r"\s+",
        " ",
        title
    )

    return title


def normalize_url(url):

    parsed = urlsplit(url)

    return urlunsplit((

        parsed.scheme.lower(),

        parsed.netloc.lower(),

        parsed.path.rstrip("/"),

        parsed.query,

        ""

    ))


def remove_duplicates(articles):

    unique_articles = []

    seen_urls = set()

    seen_titles = set()

    duplicate_count = 0

    for article in articles:

        url = article.get("url")

        title = normalize_title(
            article.get("title", "")
        )

        source = normalize_title(
            article.get("source", "")
        )

        normalized_url = normalize_url(url)

        title_signature = (title, source)

        # Check URL duplicates
        if normalized_url in seen_urls:

            duplicate_count += 1

            continue

        # Check identical title from same source
        if title_signature in seen_titles:

            duplicate_count += 1

            continue

        seen_urls.add(normalized_url)

        seen_titles.add(title_signature)

        unique_articles.append(article)

    print(f"Duplicates removed: {duplicate_count}")

    print(f"Unique articles: {len(unique_articles)}")

    return unique_articles