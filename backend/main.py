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

# Database
from database.news_repository import store_news_in_database

# Data Engineering
from data_ingestion.ingestion_orchestractor import (
    run_ingestion_pipeline
)


# File paths
RAW_FILE = Path("data/raw/news.json")

PROCESSED_FILE = Path(
    "data/processed/cleaned_news.json"
)


def run_pipeline():

    print("\n================================")
    print(" NEWS INTELLIGENCE MASTER PIPELINE")
    print("================================\n")

    # ---------------------------------
    # STAGE 1: NEWS DATA COLLECTION
    # ---------------------------------

    print("\nSTAGE 1: NEWS DATA COLLECTION")

    # STEP 1: DATA COLLECTION

    print("\nSTEP 1: Fetching News")

    articles = fetch_news(
        keyword="artificial intelligence",
        max_articles=10
    )

    if not articles:

        print("No articles fetched. Pipeline stopped.")

        return

    save_raw_news(articles)

    # STEP 2: DATA NORMALIZATION

    print("\nSTEP 2: Data Normalization")

    normalized_articles = normalize_news(
        articles
    )

    save_normalized_news(
        normalized_articles
    )

    # STEP 3: DATA SANITIZATION

    print("\nSTEP 3: Data Sanitization")

    sanitized_articles = sanitize_news(
        normalized_articles
    )

    print(
        f"Sanitized articles: {len(sanitized_articles)}"
    )

    # STEP 4: DATA VALIDATION

    print("\nSTEP 4: Data Validation")

    valid_articles, rejected_articles = validate_news(
        sanitized_articles
    )

    # STEP 5: DUPLICATE DETECTION

    print("\nSTEP 5: Duplicate Detection")

    unique_articles = remove_duplicates(
        valid_articles
    )

    # STEP 6: SAVE CLEANED DATA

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
        f"Final cleaned data saved: {PROCESSED_FILE}"
    )

    # STEP 7: DATABASE INSERTION

    print("\nSTEP 7: Storing News in PostgreSQL")

    store_news_in_database()

    # ---------------------------------
    # STAGE 1 SUMMARY
    # ---------------------------------

    print("\n================================")
    print(" NEWS COLLECTION SUMMARY")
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

    print("\nNEWS COLLECTION COMPLETED!")

    # ---------------------------------
    # STAGE 2: DATA INGESTION PIPELINE
    # ---------------------------------

    print("\n================================")
    print(" STAGE 2: DATA INGESTION & HYGIENE")
    print("================================")

    try:

        run_ingestion_pipeline()

    except Exception as error:

        print(
            "\nDATA INGESTION PIPELINE FAILED:",
            error
        )

        raise

    # ---------------------------------
    # FINAL MASTER PIPELINE SUMMARY
    # ---------------------------------

    print("\n================================")
    print(" MASTER PIPELINE COMPLETED")
    print("================================")

    print("Stage 1: News Collection - COMPLETED")

    print("Stage 2: Data Ingestion - COMPLETED")

    print("\nNEWS INTELLIGENCE PIPELINE FINISHED SUCCESSFULLY!")


# ---------------------------------
# MAIN EXECUTION
# ---------------------------------

if __name__ == "__main__":

    run_pipeline()
