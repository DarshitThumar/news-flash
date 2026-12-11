import os
import logging

from pathlib import Path
from typing import Generator, Optional

import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from dotenv import load_dotenv


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger("DatabaseExtractor")


# --------------------------------------------------
# DATABASE EXTRACTOR
# --------------------------------------------------

class DatabaseExtractor:

    def __init__(self, connection_string: str):

        self.connection_string = connection_string

        self.engine: Engine = create_engine(
            self.connection_string,
            pool_pre_ping=True
        )

        logger.info(
            "DatabaseExtractor initialized successfully."
        )

    # --------------------------------------------------
    # 1. EXTRACT DATA IN BATCHES
    # --------------------------------------------------

    def extract_in_batches(
        self,
        batch_size: int = 10
    ) -> Generator[pd.DataFrame, None, None]:

        logger.info(
            "Starting database extraction..."
        )

        query = text("""
            SELECT
                article_id,
                title,
                description,
                content,
                url,
                image_url,
                published_at,
                source,
                source_url,
                keyword,
                collected_at,
                language,
                country

            FROM news_articles

            ORDER BY collected_at ASC
        """)

        try:

            with self.engine.connect() as connection:

                batches = pd.read_sql_query(
                    sql=query,
                    con=connection,
                    chunksize=batch_size
                )

                batch_number = 0

                for batch in batches:

                    batch_number += 1

                    logger.info(
                        f"Batch {batch_number}: "
                        f"{len(batch)} records extracted."
                    )

                    yield batch

                logger.info(
                    "Database extraction completed."
                )

        except Exception as error:

            logger.exception(
                f"Database extraction failed: {error}"
            )

            raise

    # --------------------------------------------------
    # 2. EXPORT DATA TO CSV
    # --------------------------------------------------

    def extract_to_csv(
        self,
        output_path: Path,
        batch_size: int = 1000
    ):

        output_path = Path(output_path)

        # Create directory if it doesn't exist
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        logger.info(
            f"Starting CSV export: {output_path}"
        )

        total_records = 0

        first_batch = True

        try:

            for batch in self.extract_in_batches(
                batch_size=batch_size
            ):

                batch.to_csv(
                    output_path,
                    mode="w" if first_batch else "a",
                    header=first_batch,
                    index=False,
                    encoding="utf-8"
                )

                total_records += len(batch)

                first_batch = False

            # Handle empty database
            if first_batch:

                columns = [
                    "article_id",
                    "title",
                    "description",
                    "content",
                    "url",
                    "image_url",
                    "published_at",
                    "source",
                    "source_url",
                    "keyword",
                    "collected_at",
                    "language",
                    "country"
                ]

                pd.DataFrame(
                    columns=columns
                ).to_csv(
                    output_path,
                    index=False,
                    encoding="utf-8"
                )

            logger.info(
                "CSV export completed successfully."
            )

            logger.info(
                f"Total records exported: {total_records}"
            )

            logger.info(
                f"CSV saved at: {output_path}"
            )

        except Exception as error:

            logger.exception(
                f"CSV export failed: {error}"
            )

            raise

    # --------------------------------------------------
    # 3. CLOSE DATABASE CONNECTION
    # --------------------------------------------------

    def close(self):

        self.engine.dispose()

        logger.info(
            "Database engine disposed successfully."
        )


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    # Load environment variables
    load_dotenv()

    DATABASE_URL = os.getenv("DATABASE_URL")

    if not DATABASE_URL:

        raise ValueError(
            "DATABASE_URL not found in .env file."
        )

    # Initialize extractor
    db_extractor = DatabaseExtractor(
        connection_string=DATABASE_URL
    )

    try:

        # CSV output location
        OUTPUT_FILE = Path(
            "data_ingestion/data/raw/raw_cleaned.csv"
        )

        # Extract and export
        db_extractor.extract_to_csv(
            output_path=OUTPUT_FILE,
            batch_size=1000
        )

    finally:

        db_extractor.close()