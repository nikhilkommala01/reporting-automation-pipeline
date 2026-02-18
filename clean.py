"""
clean.py
Cleans and standardizes raw data using Pandas and NumPy.
"""

import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Full cleaning pipeline: dedup, nulls, types, derived columns."""
    original_count = len(df)
    df = df.copy()

    # 1. Standardize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    logger.info("Standardized column names.")

    # 2. Remove exact duplicate rows
    before_dedup = len(df)
    df.drop_duplicates(inplace=True)
    dupes_removed = before_dedup - len(df)
    logger.info(f"Removed {dupes_removed} duplicate rows.")

    # 3. Handle invalid values (e.g., negative unit prices)
    invalid_price_mask = df["unit_price"] < 0
    df.loc[invalid_price_mask, "unit_price"] = np.nan
    logger.info(f"Replaced {invalid_price_mask.sum()} invalid unit_price values with NaN.")

    # 4. Fill missing numerics with column median
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        missing = df[col].isna().sum()
        if missing > 0:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            logger.info(f"Filled {missing} missing values in '{col}' with median ({median_val:.2f}).")

    # 5. Parse dates
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["week"] = df["date"].dt.isocalendar().week.astype(int)
        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.strftime("%B")
        df["year"] = df["date"].dt.year
        logger.info("Parsed date column and extracted week, month, year.")

    # 6. Recalculate revenue after cleaning
    if all(c in df.columns for c in ["units_sold", "unit_price", "discount_pct"]):
        df["revenue"] = (
            df["units_sold"] * df["unit_price"] * (1 - df["discount_pct"] / 100)
        ).round(2)
        logger.info("Recalculated revenue after cleaning.")

    logger.info(f"Cleaning complete. {original_count} → {len(df)} rows.")
    return df
