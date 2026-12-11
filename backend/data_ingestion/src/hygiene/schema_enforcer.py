# Contract validation & quarantine routing

import logging

from pathlib import Path
from typing import Optional

import pandas as pd
import yaml


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger("SchemaEnforcer")


# --------------------------------------------------
# SCHEMA ENFORCER
# --------------------------------------------------

class SchemaEnforcer:

    def __init__(
        self,
        contract_path: Path,
        quarantine_dir: Path
    ):

        self.contract_path = Path(contract_path)

        self.quarantine_dir = Path(quarantine_dir)

        self.quarantine_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.contract = self.load_contract()

    # --------------------------------------------------
    # 1. LOAD YAML SCHEMA CONTRACT
    # --------------------------------------------------

    def load_contract(self) -> dict:

        if not self.contract_path.exists():

            raise FileNotFoundError(
                f"Schema contract not found: {self.contract_path}"
            )

        with open(
            self.contract_path,
            "r",
            encoding="utf-8"
        ) as file:

            contract_data = yaml.safe_load(file)

        if not isinstance(contract_data, dict):

            raise ValueError(
                "Invalid YAML schema contract."
            )

        logger.info(
            f"Loaded schema contract: "
            f"{contract_data['dataset_info']['name']} "
            f"(v{contract_data['dataset_info']['version']})"
        )

        return contract_data

    # --------------------------------------------------
    # 2. VALIDATE DATA TYPES
    # --------------------------------------------------

    def validate_data_type(
        self,
        value,
        expected_type: str
    ) -> bool:

        if pd.isna(value):
            return True

        expected_type = expected_type.lower()

        if expected_type == "string":

            return isinstance(value, str)

        elif expected_type == "datetime":

            return not pd.isna(
                pd.to_datetime(value, errors="coerce", utc=True)
            )

        elif expected_type in ("int", "int64", "integer"):

            try:

                numeric_value = float(value)

                return (
                    numeric_value.is_integer()
                    and not pd.isna(numeric_value)
                )

            except (ValueError, TypeError):

                return False

        elif expected_type in ("float", "float64"):

            try:

                return pd.notna(
                    pd.to_numeric(value, errors="coerce")
                )

            except (ValueError, TypeError):

                return False

        elif expected_type in ("boolean", "bool"):

            return isinstance(value, bool)

        return False

    # --------------------------------------------------
    # 3. VALIDATE AND QUARANTINE RECORDS
    # --------------------------------------------------

    def validate_and_quarantine(
        self,
        df: pd.DataFrame,
        batch_id: str = "batch_001"
    ) -> pd.DataFrame:

        if df is None:

            raise ValueError(
                "Input DataFrame cannot be None."
            )

        expected_cols = self.contract["expected_columns"]

        # ----------------------------------------------
        # CHECK MISSING COLUMNS
        # ----------------------------------------------

        missing_columns = [
            col
            for col in expected_cols
            if col not in df.columns
        ]

        if missing_columns:

            logger.error(
                f"[SCHEMA DRIFT] Missing columns: {missing_columns}"
            )

            quarantine_path = (
                self.quarantine_dir
                / f"quarantined_{batch_id}_schema_drift.csv"
            )

            df.to_csv(
                quarantine_path,
                index=False
            )

            raise ValueError(
                f"Schema drift detected! "
                f"Entire batch quarantined: {quarantine_path}"
            )

        logger.info(
            f"Validating {len(df):,} records against schema contract..."
        )

        valid_indices = []

        quarantine_rows = []

        # ----------------------------------------------
        # ROW-LEVEL VALIDATION
        # ----------------------------------------------

        for idx, row in df.iterrows():

            is_row_valid = True

            error_reason = []

            for col, rules in expected_cols.items():

                value = row[col]

                # NULL VALIDATION
                if (
                    str(rules.get("nullable", "true")).lower() == "false"
                    and pd.isna(value)
                ):

                    is_row_valid = False

                    error_reason.append(
                        f"Column '{col}' cannot be null."
                    )

                    continue

                if pd.isna(value):
                    continue

                # DATA TYPE VALIDATION
                expected_type = rules.get("type")

                if expected_type:

                    if not self.validate_data_type(
                        value,
                        expected_type
                    ):

                        is_row_valid = False

                        error_reason.append(
                            f"Column '{col}' has invalid data type. "
                            f"Expected {expected_type}."
                        )

                        continue

                # ALLOWED VALUES VALIDATION
                if "allowed_values" in rules:

                    if value not in rules["allowed_values"]:

                        is_row_valid = False

                        error_reason.append(
                            f"Column '{col}' value '{value}' "
                            f"not in allowed values."
                        )

                # MINIMUM VALUE VALIDATION
                if "min_value" in rules:

                    if value < rules["min_value"]:

                        is_row_valid = False

                        error_reason.append(
                            f"Column '{col}' value '{value}' "
                            f"below minimum {rules['min_value']}."
                        )

                # MAXIMUM VALUE VALIDATION
                if "max_value" in rules:

                    if value > rules["max_value"]:

                        is_row_valid = False

                        error_reason.append(
                            f"Column '{col}' value '{value}' "
                            f"above maximum {rules['max_value']}."
                        )

            # Store validation result
            if is_row_valid:

                valid_indices.append(idx)

            else:

                row_dict = row.to_dict()

                row_dict["quarantine_reason"] = " | ".join(
                    error_reason
                )

                quarantine_rows.append(row_dict)

        # ----------------------------------------------
        # UNIQUE VALUE VALIDATION
        # ----------------------------------------------

        # Enforce uniqueness for article_id and URL.
        # Duplicate records are quarantined.

        unique_columns = [
            col
            for col, rules in expected_cols.items()
            if rules.get("unique", False)
        ]

        if unique_columns and valid_indices:

            valid_df = df.loc[valid_indices]

            duplicate_mask = valid_df.duplicated(
                subset=unique_columns,
                keep="first"
            )

            duplicate_indices = valid_df.index[duplicate_mask]

            for idx in duplicate_indices:

                row_dict = df.loc[idx].to_dict()

                row_dict["quarantine_reason"] = (
                    f"Duplicate value detected in unique columns: "
                    f"{unique_columns}"
                )

                quarantine_rows.append(row_dict)

            valid_indices = [
                idx
                for idx in valid_indices
                if idx not in duplicate_indices
            ]

        # ----------------------------------------------
        # SAVE QUARANTINED RECORDS
        # ----------------------------------------------

        if quarantine_rows:

            quarantine_df = pd.DataFrame(
                quarantine_rows
            )

            quarantine_file = (
                self.quarantine_dir
                / f"quarantined_{batch_id}.csv"
            )

            quarantine_df.to_csv(
                quarantine_file,
                index=False,
                encoding="utf-8"
            )

            logger.warning(
                f"[QUARANTINE] "
                f"{len(quarantine_rows):,} records "
                f"routed to: {quarantine_file}"
            )

        # ----------------------------------------------
        # RETURN VALID RECORDS
        # ----------------------------------------------

        clean_df = df.loc[
            valid_indices
        ].reset_index(drop=True)

        logger.info(
            f"Schema validation completed. "
            f"Passed: {len(clean_df):,} | "
            f"Quarantined: {len(quarantine_rows):,}"
        )

        return clean_df


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    # File paths
    contract_file = Path(
        "data_ingestion/config/schema_contract.yaml"
    )

    raw_file = Path(
        "data_ingestion/data/raw/raw_cleaned.csv"
    )

    quarantine_folder = Path(
        "data_ingestion/data/quarantine"
    )

    # ----------------------------------------------
    # LOAD EXTRACTED CSV
    # ----------------------------------------------

    if not raw_file.exists():

        raise FileNotFoundError(
            f"Raw CSV not found: {raw_file}"
        )

    df = pd.read_csv(raw_file)

    logger.info(
        f"Loaded extracted news records: {len(df)}"
    )

    # ----------------------------------------------
    # INITIALIZE SCHEMA ENFORCER
    # ----------------------------------------------

    enforcer = SchemaEnforcer(
        contract_path=contract_file,
        quarantine_dir=quarantine_folder
    )

    # ----------------------------------------------
    # VALIDATE DATA
    # ----------------------------------------------

    clean_data = enforcer.validate_and_quarantine(
        df,
        batch_id="news_batch_001"
    )

    # ----------------------------------------------
    # DISPLAY RESULTS
    # ----------------------------------------------

    print("\n========== SCHEMA VALIDATION RESULT ==========")

    print("\nClean DataFrame:")

    print(clean_data.head())

    print("\nTotal Valid Records:", len(clean_data))

    print(
        "Total Quarantined Records:",
        len(df) - len(clean_data)
    )

    print("\nSCHEMA ENFORCEMENT COMPLETED!")