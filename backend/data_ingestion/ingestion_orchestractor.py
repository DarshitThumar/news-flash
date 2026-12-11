# Main end-to-end pipeline execution runner

import os
import logging

from pathlib import Path
from dotenv import load_dotenv

import pandas as pd

# Database Extractor
from data_ingestion.src.extractors.db_extractor import DatabaseExtractor

# Hygiene
from data_ingestion.src.hygiene.checksum_validator import (
    validate_file_integrity
)

from data_ingestion.src.hygiene.schema_enforcer import SchemaEnforcer

# Optimization
from data_ingestion.src.optimization.memory_optimizer import MemoryOptimizer


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s]: %(message)s"
)

logger = logging.getLogger("NewsIngestionOrchestrator")


# --------------------------------------------------
# MAIN INGESTION PIPELINE
# --------------------------------------------------

def run_ingestion_pipeline():

    logger.info("==================================================")
    logger.info(" STARTING NEWS DATA INGESTION & HYGIENE PIPELINE")
    logger.info("==================================================")

    # --------------------------------------------------
    # RESOLVE PROJECT PATHS
    # --------------------------------------------------

    current_dir = Path(__file__).resolve().parent

    project_root = current_dir.parent.parent

    raw_dir = project_root / "data_ingestion" / "data" / "raw"

    quarantine_dir = (
        project_root / "data_ingestion" / "data" / "quarantine"
    )

    contract_path = (
        project_root
        / "data_ingestion"
        / "config"
        / "schema_contract.yaml"
    )

    target_file = raw_dir / "raw_cleaned.csv"

    raw_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    quarantine_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------
    # STEP A: DATABASE EXTRACTION
    # --------------------------------------------------

    logger.info("\n--- STEP A: PostgreSQL Database Extraction ---")

    load_dotenv(
        project_root / ".env"
    )

    database_url = os.getenv("DATABASE_URL")

    if not database_url:

        logger.error(
            "DATABASE_URL not found in environment variables."
        )

        return

    extractor = DatabaseExtractor(
        connection_string=database_url
    )

    try:

        extractor.extract_to_csv(
            output_path=target_file,
            batch_size=1000
        )

    except Exception:

        logger.exception(
            "Database extraction failed. Pipeline stopped."
        )

        return

    finally:

        extractor.close()

    # --------------------------------------------------
    # STEP B: FILE EXISTENCE CHECK
    # --------------------------------------------------

    logger.info("\n--- STEP B: Raw CSV File Existence Check ---")

    if not target_file.exists():

        logger.error(
            f"Raw CSV file is not present: {target_file}"
        )

        logger.error(
            "Pipeline halted because extracted file is missing."
        )

        return

    logger.info(
        f"Raw CSV file found: {target_file}"
    )

    # --------------------------------------------------
    # STEP C: CHECKSUM & INTEGRITY VALIDATION
    # --------------------------------------------------

    logger.info("\n--- STEP C: File Integrity Validation ---")

    is_valid_file = validate_file_integrity(
        file_path=target_file
    )

    if not is_valid_file:

        logger.critical(
            "Pipeline halted: File failed integrity validation."
        )

        return

    # --------------------------------------------------
    # STEP D: LOAD RAW DATA
    # --------------------------------------------------

    logger.info("\n--- STEP D: Loading Extracted News Data ---")

    try:

        raw_df = pd.read_csv(
            target_file
        )

        logger.info(
            f"Successfully loaded {len(raw_df):,} news articles."
        )

    except Exception:

        logger.exception(
            "Failed to load raw CSV. Pipeline stopped."
        )

        return

    # --------------------------------------------------
    # STEP E: PAYLOAD HEALTH VALIDATION
    # --------------------------------------------------

    logger.info("\n--- STEP E: Payload Health Validation ---")

    from data_ingestion.src.hygiene.checksum_validator import (
        validate_payload_health
    )

    is_healthy = validate_payload_health(
        df=raw_df,
        source_name="PostgreSQL News Database"
    )

    if not is_healthy:

        logger.critical(
            "Pipeline halted: Payload health validation failed."
        )

        return

    # --------------------------------------------------
    # STEP F: SCHEMA ENFORCEMENT & QUARANTINE
    # --------------------------------------------------

    logger.info("\n--- STEP F: Schema Enforcement & Quarantine ---")

    enforcer = SchemaEnforcer(
        contract_path=contract_path,
        quarantine_dir=quarantine_dir
    )

    try:

        clean_df = enforcer.validate_and_quarantine(
            raw_df,
            batch_id="news_batch_001"
        )

    except Exception:

        logger.exception(
            "Schema enforcement failed. Pipeline stopped."
        )

        return

    # --------------------------------------------------
    # STEP G: MEMORY OPTIMIZATION
    # --------------------------------------------------

    logger.info("\n--- STEP G: Memory Optimization & Type Downcasting ---")

    optimized_df = MemoryOptimizer.optimize_news_dtypes(
        clean_df
    )

    # --------------------------------------------------
    # FINAL PIPELINE SUMMARY
    # --------------------------------------------------

    logger.info("\n==================================================")

    logger.info(
        " NEWS DATA INGESTION PIPELINE COMPLETED SUCCESSFULLY"
    )

    logger.info(
        f"Total Extracted Records: {len(raw_df):,}"
    )

    logger.info(
        f"Valid Records: {len(clean_df):,}"
    )

    logger.info(
        f"Quarantined Records: {len(raw_df) - len(clean_df):,}"
    )

    logger.info(
        f"Optimized Records: {len(optimized_df):,}"
    )

    logger.info(
        "=================================================="
    )

    print("\n[FINAL CLEAN & OPTIMIZED NEWS DATAFRAME]")

    print(optimized_df.head())

    print("\nOptimized Data Types:")

    print(optimized_df.dtypes)


# --------------------------------------------------
# EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    run_ingestion_pipeline()