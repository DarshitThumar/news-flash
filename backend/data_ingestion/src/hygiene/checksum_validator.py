# File existence, size & hash validation

import hashlib
import logging

from pathlib import Path
from typing import Optional

import pandas as pd


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger("ChecksumValidator")


# --------------------------------------------------
# 1. CALCULATE SHA-256 CHECKSUM
# --------------------------------------------------

def calculate_sha256(
    file_path: Path,
    chunk_size: int = 8192
) -> str:

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(chunk_size),
            b""
        ):

            sha256.update(chunk)

    return sha256.hexdigest()


# --------------------------------------------------
# 2. VALIDATE FILE INTEGRITY
# --------------------------------------------------

def validate_file_integrity(
    file_path: Path,
    expected_checksum: Optional[str] = None
) -> bool:

    file_path = Path(file_path)

    # Check file existence
    if not file_path.exists():

        logger.error(
            f"File not found at path: {file_path}"
        )

        return False

    # Check whether path is a file
    if not file_path.is_file():

        logger.error(
            f"Invalid file path: {file_path}"
        )

        return False

    # Check file size
    file_size_bytes = file_path.stat().st_size

    logger.info(
        f"Inspecting file: {file_path.name} | "
        f"Size: {file_size_bytes} bytes"
    )

    # Zero-byte validation
    if file_size_bytes == 0:

        logger.critical(
            f"Zero-byte check FAILED: "
            f"{file_path.name} is empty."
        )

        return False

    logger.info(
        f"Zero-byte check PASSED for {file_path.name}"
    )

    # Calculate SHA-256
    actual_checksum = calculate_sha256(file_path)

    logger.info(
        f"Computed SHA-256: {actual_checksum}"
    )

    # Compare expected checksum if provided
    if expected_checksum is not None:

        logger.info(
            f"Expected SHA-256: {expected_checksum}"
        )

        if actual_checksum.lower() != expected_checksum.lower():

            logger.critical(
                "Checksum verification FAILED! "
                "File may be corrupted or modified."
            )

            return False

        logger.info(
            "Checksum verification PASSED."
        )

    return True


# --------------------------------------------------
# 3. VALIDATE PAYLOAD HEALTH
# --------------------------------------------------

def validate_payload_health(
    df: pd.DataFrame,
    source_name: str
) -> bool:

    logger.info(
        f"Running payload health check "
        f"for source: [{source_name}]..."
    )

    # Check DataFrame existence
    if df is None or df.empty:

        logger.critical(
            f"[HEALTH CHECK FAILED] "
            f"Source '{source_name}' returned 0 records."
        )

        return False

    # Minimum expected records
    min_expected_rows = 1

    if len(df) < min_expected_rows:

        logger.warning(
            f"Low volume warning from '{source_name}': "
            f"Only {len(df)} records received."
        )

    # Essential news article columns
    essential_cols = [
        "article_id",
        "title",
        "url"
    ]

    # Validate essential columns
    for col in essential_cols:

        if col not in df.columns:

            logger.critical(
                f"[HEALTH CHECK FAILED] "
                f"Essential column '{col}' "
                f"missing from '{source_name}'."
            )

            return False

    # Check missing article identifiers
    if df["article_id"].isnull().any():

        logger.critical(
            "[HEALTH CHECK FAILED] "
            "Missing article_id values detected."
        )

        return False

    logger.info(
        f"[HEALTH CHECK PASSED] "
        f"Source '{source_name}' is healthy "
        f"({len(df):,} records loaded)."
    )

    return True


# --------------------------------------------------
# 4. MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    print(
        "Current working directory:",
        Path.cwd()
    )

    # Actual extracted CSV location
    sample_dir = Path(
        "data_ingestion/data/raw"
    )

    test_file = sample_dir / "raw_cleaned.csv"

    print(
        "Target file:",
        test_file.resolve()
    )

    # ----------------------------------------------
    # FILE INTEGRITY VALIDATION
    # ----------------------------------------------

    logger.info(
        "========== FILE INTEGRITY VALIDATION =========="
    )

    is_valid = validate_file_integrity(
        file_path=test_file
    )

    if not is_valid:

        logger.critical(
            "File integrity validation FAILED. "
            "Ingestion stopped."
        )

        raise SystemExit(1)

    # ----------------------------------------------
    # LOAD CSV DATA
    # ----------------------------------------------

    logger.info(
        "========== LOADING EXTRACTED DATA =========="
    )

    try:

        df = pd.read_csv(test_file)

        logger.info(
            f"CSV loaded successfully: {len(df)} records"
        )

    except Exception as error:

        logger.exception(
            f"CSV loading failed: {error}"
        )

        raise SystemExit(1)

    # ----------------------------------------------
    # PAYLOAD HEALTH VALIDATION
    # ----------------------------------------------

    logger.info(
        "========== PAYLOAD HEALTH VALIDATION =========="
    )

    payload_valid = validate_payload_health(
        df=df,
        source_name="PostgreSQL News Database"
    )

    # ----------------------------------------------
    # FINAL VALIDATION RESULT
    # ----------------------------------------------

    if payload_valid:

        logger.info(
            "CHECKSUM AND PAYLOAD VALIDATION PASSED."
        )

        print(
            "\n[RESULT] PASSED - "
            "Ready for Schema Enforcement."
        )

    else:

        logger.critical(
            "PAYLOAD VALIDATION FAILED."
        )

        print(
            "\n[RESULT] REJECTED - "
            "Payload is not ready for ingestion."
        )

        raise SystemExit(1)