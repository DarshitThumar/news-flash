import json

from pathlib import Path

# Ingestion
from ingestion.gnews_fetcher import (
    fetch_news,
    save_raw_news
)

# Normalization
from normalization.normalizer import (
    normalize_news,
    save_normalized_news
)

# Validation
from validation.sanitizer import sanitize_news

from validation.validator import validate_news

from validation.deduplicator import remove_duplicates


# File paths
RAW_FILE = Path("data/raw/news.json")

PROCESSED_FILE = Path(
    "data/processed/cleaned_news.json"
)


def run_pipeline():

    print("\n================================")
    print(" NEWS INTELLIGENCE DATA PIPELINE")
    print("================================\n")

    # ---------------------------------
    # STEP 1: DATA COLLECTION
    # ---------------------------------

    print("\nSTEP 1: Fetching News")

    articles = fetch_news(
        keyword="artificial intelligence",
        max_articles=10
    )

    if not articles:

        print("No articles fetched. Pipeline stopped.")

        return

    save_raw_news(articles)

    # ---------------------------------
    # STEP 2: DATA NORMALIZATION
    # ---------------------------------

    print("\nSTEP 2: Data Normalization")

    normalized_articles = normalize_news(
        articles
    )

    save_normalized_news(
        normalized_articles
    )

    # ---------------------------------
    # STEP 3: DATA SANITIZATION
    # ---------------------------------

    print("\nSTEP 3: Data Sanitization")

    sanitized_articles = sanitize_news(
        normalized_articles
    )

    print(
        f"Sanitized articles: {len(sanitized_articles)}"
    )

    # ---------------------------------
    # STEP 4: DATA VALIDATION
    # ---------------------------------

    print("\nSTEP 4: Data Validation")

    valid_articles, rejected_articles = validate_news(
        sanitized_articles
    )

    # ---------------------------------
    # STEP 5: DUPLICATE DETECTION
    # ---------------------------------

    print("\nSTEP 5: Duplicate Detection")

    unique_articles = remove_duplicates(
        valid_articles
    )

    # ---------------------------------
    # STEP 6: SAVE FINAL JSON
    # ---------------------------------

    print("\nSTEP 6: Saving Cleaned Data")

    PROCESSED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        PROCESSED_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            unique_articles,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"\nFinal cleaned data saved: {PROCESSED_FILE}"
    )

    # ---------------------------------
    # PIPELINE SUMMARY
    # ---------------------------------

    print("\n================================")
    print(" PIPELINE EXECUTION SUMMARY")
    print("================================")

    print(f"Fetched Articles: {len(articles)}")

    print(
        f"Normalized Articles: {len(normalized_articles)}"
    )

    print(
        f"Sanitized Articles: {len(sanitized_articles)}"
    )

    print(
        f"Valid Articles: {len(valid_articles)}"
    )

    print(
        f"Rejected Articles: {len(rejected_articles)}"
    )

    print(
        f"Final Unique Articles: {len(unique_articles)}"
    )

    print("\nPIPELINE COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":

    run_pipeline()