# Type downcasting & out-of-core processing

import logging

from pathlib import Path

import pandas as pd
import numpy as np


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

logger = logging.getLogger("MemoryOptimizer")


# --------------------------------------------------
# MEMORY OPTIMIZER
# --------------------------------------------------

class MemoryOptimizer:

    # --------------------------------------------------
    # 1. CALCULATE MEMORY USAGE
    # --------------------------------------------------

    @staticmethod
    def get_memory_usage_mb(
        df: pd.DataFrame
    ) -> float:

        memory_usage = (
            df.memory_usage(deep=True).sum()
        )

        return memory_usage / (1024 * 1024)

    # --------------------------------------------------
    # 2. DOWNCAST NUMERIC DATA TYPES
    # --------------------------------------------------

    @classmethod
    def downcast_numeric_types(
        cls,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        df = df.copy()

        start_mem = cls.get_memory_usage_mb(df)

        logger.info(
            f"Memory usage before downcasting: "
            f"{start_mem:.2f} MB"
        )

        for col in df.columns:

            col_type = df[col].dtype

            # ------------------------------------------
            # INTEGER DOWNCASTING
            # ------------------------------------------

            if pd.api.types.is_integer_dtype(col_type):

                if df[col].isnull().any():

                    df[col] = pd.to_numeric(
                        df[col],
                        downcast="integer"
                    )

                    continue

                c_min = df[col].min()

                c_max = df[col].max()

                if (
                    c_min >= np.iinfo(np.int8).min
                    and c_max <= np.iinfo(np.int8).max
                ):

                    df[col] = df[col].astype(
                        np.int8
                    )

                elif (
                    c_min >= np.iinfo(np.int16).min
                    and c_max <= np.iinfo(np.int16).max
                ):

                    df[col] = df[col].astype(
                        np.int16
                    )

                elif (
                    c_min >= np.iinfo(np.int32).min
                    and c_max <= np.iinfo(np.int32).max
                ):

                    df[col] = df[col].astype(
                        np.int32
                    )

                else:

                    df[col] = df[col].astype(
                        np.int64
                    )

            # ------------------------------------------
            # FLOAT DOWNCASTING
            # ------------------------------------------

            elif pd.api.types.is_float_dtype(col_type):

                df[col] = pd.to_numeric(
                    df[col],
                    downcast="float"
                )

        end_mem = cls.get_memory_usage_mb(df)

        reduction = (
            100 * (start_mem - end_mem) / start_mem
            if start_mem > 0 else 0
        )

        logger.info(
            f"Memory usage after downcasting: "
            f"{end_mem:.2f} MB "
            f"(Saved {reduction:.2f}% RAM)"
        )

        return df

    # --------------------------------------------------
    # 3. OPTIMIZE NEWS DATA TYPES
    # --------------------------------------------------

    @classmethod
    def optimize_news_dtypes(
        cls,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        logger.info(
            "Starting news dataset data type optimization..."
        )

        df = df.copy()

        # Downcast numeric columns
        df = cls.downcast_numeric_types(df)

        # Convert datetime columns
        datetime_columns = [
            "published_at",
            "collected_at"
        ]

        for col in datetime_columns:

            if col in df.columns:

                df[col] = pd.to_datetime(
                    df[col],
                    errors="coerce",
                    utc=True
                )

                logger.info(
                    f"Converted {col} to datetime64[ns, UTC]"
                )

        # Optimize low-cardinality text columns
        categorical_columns = [
            "source",
            "keyword",
            "language",
            "country"
        ]

        for col in categorical_columns:

            if col in df.columns:

                unique_ratio = (
                    df[col].nunique(dropna=False)
                    / max(len(df), 1)
                )

                if unique_ratio <= 0.5:

                    df[col] = df[col].astype(
                        "category"
                    )

                    logger.info(
                        f"Converted {col} to category dtype"
                    )

        logger.info(
            "News dataset optimization completed."
        )

        return df

    # --------------------------------------------------
    # 4. OUT-OF-CORE PROCESSING USING POLARS
    # --------------------------------------------------

    @staticmethod
    def process_out_of_core_polars(
        file_path: Path,
        batch_size: int = 10000
    ) -> pd.DataFrame:

        file_path = Path(file_path)

        logger.info(
            f"Scanning file lazily: {file_path.name}"
        )

        try:

            import polars as pl

            lazy_df = pl.scan_csv(
                str(file_path)
            )

            logger.info(
                "Polars lazy CSV scanning initialized."
            )

            # Streaming execution
            polars_df = lazy_df.collect(
                engine="streaming"
            )

            df = polars_df.to_pandas()

            logger.info(
                f"Polars processing completed: "
                f"{len(df):,} records loaded."
            )

            return df

        except ImportError:

            logger.warning(
                "Polars is unavailable. "
                "Falling back to Pandas."
            )

        except Exception as error:

            logger.warning(
                f"Polars processing failed: {error}. "
                "Falling back to Pandas."
            )

        # Pandas fallback
        try:

            batches = []

            for batch in pd.read_csv(
                file_path,
                chunksize=batch_size
            ):

                batches.append(batch)

            if batches:

                df = pd.concat(
                    batches,
                    ignore_index=True
                )

            else:

                df = pd.DataFrame()

            logger.info(
                f"Pandas fallback completed: "
                f"{len(df):,} records loaded."
            )

            return df

        except Exception as error:

            logger.exception(
                f"CSV processing failed: {error}"
            )

            raise


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    # ----------------------------------------------
    # INPUT CSV FILE
    # ----------------------------------------------

    raw_file = Path(
        "data_ingestion/data/raw/raw_cleaned.csv"
    )

    if not raw_file.exists():

        raise FileNotFoundError(
            f"Raw CSV not found: {raw_file}"
        )

    # ----------------------------------------------
    # LOAD DATA USING POLARS / PANDAS
    # ----------------------------------------------

    logger.info(
        "========== LOADING NEWS DATASET =========="
    )

    df = MemoryOptimizer.process_out_of_core_polars(
        file_path=raw_file,
        batch_size=10000
    )

    print("\nOriginal DataFrame:")
    print(df.info())

    # ----------------------------------------------
    # MEMORY OPTIMIZATION
    # ----------------------------------------------

    logger.info(
        "========== MEMORY OPTIMIZATION =========="
    )

    optimized_df = MemoryOptimizer.optimize_news_dtypes(
        df
    )

    # ----------------------------------------------
    # DISPLAY RESULTS
    # ----------------------------------------------

    print("\n========== MEMORY OPTIMIZATION RESULTS ==========")

    print("\nOriginal Data Types:")

    print(df.dtypes)

    print("\nOptimized Data Types:")

    print(optimized_df.dtypes)

    original_memory = (
        MemoryOptimizer.get_memory_usage_mb(df)
    )

    optimized_memory = (
        MemoryOptimizer.get_memory_usage_mb(
            optimized_df
        )
    )

    print(
        f"\nOriginal Memory Usage: "
        f"{original_memory:.2f} MB"
    )

    print(
        f"Optimized Memory Usage: "
        f"{optimized_memory:.2f} MB"
    )

    print(
        f"Memory Saved: "
        f"{original_memory - optimized_memory:.2f} MB"
    )

    print("\nMEMORY OPTIMIZATION COMPLETED!")