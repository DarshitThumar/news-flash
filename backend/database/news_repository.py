import json

from pathlib import Path
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from database.db_connection import SessionLocal

from database.db_setup import NewsArticle, create_tables


# Cleaned JSON file location
CLEANED_FILE = Path(
    "data/processed/cleaned_news.json"
)


# --------------------------------------------------
# 1. LOAD CLEANED JSON
# --------------------------------------------------

def load_cleaned_news():

    if not CLEANED_FILE.exists():

        raise FileNotFoundError(
            f"Cleaned JSON file not found: {CLEANED_FILE}"
        )

    with open(
        CLEANED_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        articles = json.load(file)

    if not isinstance(articles, list):

        raise ValueError(
            "Expected a list of news articles."
        )

    print(
        f"Cleaned articles loaded: {len(articles)}"
    )

    return articles


# --------------------------------------------------
# 2. CONVERT JSON DATE TO DATETIME
# --------------------------------------------------

def parse_datetime(value):

    if not value:
        return None

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


# --------------------------------------------------
# 3. PREPARE ARTICLE DATA
# --------------------------------------------------

def prepare_article(article):

    return {

        "article_id": article["article_id"],

        "title": article["title"],

        "description": article.get("description"),

        "content": article.get("content"),

        "url": article["url"],

        "image_url": article.get("image_url"),

        "published_at": parse_datetime(
            article.get("published_at")
        ),

        "source": article.get("source"),

        "source_url": article.get("source_url"),

        "keyword": article.get("keyword"),

        "collected_at": parse_datetime(
            article.get("collected_at")
        ),

        "language": article.get("language"),

        "country": article.get("country")

    }


# --------------------------------------------------
# 4. INSERT NEWS INTO POSTGRESQL
# --------------------------------------------------

def insert_news_articles(articles):

    if not articles:

        print("No articles available for insertion.")

        return

    inserted_count = 0

    duplicate_count = 0

    create_tables()

    try:

        with SessionLocal() as session:

            for article in articles:

                article_data = prepare_article(article)

                statement = (
                    insert(NewsArticle)
                    .values(**article_data)
                    .on_conflict_do_nothing()
                    .returning(NewsArticle.article_id)
                )

                result = session.execute(statement)

                inserted_id = result.scalar_one_or_none()

                if inserted_id:

                    inserted_count += 1

                else:

                    duplicate_count += 1

            session.commit()

        print("\nDatabase insertion completed!")

        print(f"Inserted articles: {inserted_count}")

        print(f"Duplicate articles skipped: {duplicate_count}")

    except Exception as error:

        print("Database insertion failed:", error)

        raise


# --------------------------------------------------
# 5. RETRIEVE ALL NEWS ARTICLES
# --------------------------------------------------

def get_all_news():

    with SessionLocal() as session:

        statement = select(NewsArticle)

        articles = session.scalars(
            statement
        ).all()

        return articles


# --------------------------------------------------
# 6. GET TOTAL ARTICLE COUNT
# --------------------------------------------------

def get_article_count():

    with SessionLocal() as session:

        count = session.scalar(
            select(func.count()).select_from(
                NewsArticle
            )
        )

        print(f"Total articles in database: {count}")

        return count


# --------------------------------------------------
# 7. DISPLAY LATEST NEWS
# --------------------------------------------------

def get_latest_news(limit=5):

    with SessionLocal() as session:

        statement = (

            select(NewsArticle)

            .order_by(
                NewsArticle.published_at.desc().nullslast()
            )

            .limit(limit)

        )

        articles = session.scalars(
            statement
        ).all()

        return articles


# --------------------------------------------------
# 8. MAIN DATABASE PIPELINE
# --------------------------------------------------

def store_news_in_database():

    print("\n========== DATABASE PIPELINE ==========\n")

    # Load cleaned JSON
    articles = load_cleaned_news()

    # Insert articles
    insert_news_articles(articles)

    # Display total records
    get_article_count()

    # Display latest articles
    latest_articles = get_latest_news(limit=5)

    print("\nLatest News Articles:\n")

    for article in latest_articles:

        print("Title:", article.title)

        print("Source:", article.source)

        print("Published:", article.published_at)

        print("--------------------------------")


if __name__ == "__main__":

    store_news_in_database()