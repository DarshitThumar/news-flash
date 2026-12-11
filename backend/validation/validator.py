from urllib.parse import urlsplit

from validation.schema import (
    REQUIRED_FIELDS,
    EXPECTED_FIELDS,
    FIELD_TYPES
)


def validate_article(article):

    errors = []

    # Check required fields
    for field in REQUIRED_FIELDS:

        if not article.get(field):

            errors.append(
                f"Missing required field: {field}"
            )

    # Check unexpected fields
    for field in article:

        if field not in EXPECTED_FIELDS:

            errors.append(
                f"Unexpected field: {field}"
            )

    # Check data types
    for field, expected_type in FIELD_TYPES.items():

        if field not in article:
            continue

        value = article[field]

        if not isinstance(value, expected_type):

            errors.append(
                f"Invalid data type for {field}"
            )

    # Check URL validity
    url = article.get("url")

    if isinstance(url, str):

        try:

            parsed = urlsplit(url)

            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
            ):

                errors.append("Invalid article URL")

        except ValueError:

            errors.append("Malformed article URL")

    return errors


def validate_news(articles):

    valid_articles = []

    rejected_articles = []

    for article in articles:

        errors = validate_article(article)

        if errors:

            rejected_articles.append({

                "article": article,

                "errors": errors

            })

        else:

            valid_articles.append(article)

    print(f"Valid articles: {len(valid_articles)}")

    print(f"Rejected articles: {len(rejected_articles)}")

    return valid_articles, rejected_articles