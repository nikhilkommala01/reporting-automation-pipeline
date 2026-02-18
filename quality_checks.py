"""
quality_checks.py
Data quality validation and anomaly detection using NumPy z-scores and rule-based checks.
"""

import pandas as pd
import numpy as np
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


def run_quality_checks(df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
    """
    Run rule-based data quality checks.
    Returns the dataframe with a 'qc_flag' column and a summary dict.
    """
    df = df.copy()
    df["qc_flag"] = ""
    issues = {}

    # Check 1: Missing values
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        issues["missing_values"] = missing.to_dict()
        logger.warning(f"Missing values detected: {missing.to_dict()}")

    # Check 2: Negative revenue
    neg_rev = df["revenue"] < 0
    if neg_rev.any():
        df.loc[neg_rev, "qc_flag"] += "negative_revenue;"
        issues["negative_revenue"] = int(neg_rev.sum())
        logger.warning(f"{neg_rev.sum()} rows have negative revenue.")

    # Check 3: Units sold must be > 0
    invalid_units = df["units_sold"] <= 0
    if invalid_units.any():
        df.loc[invalid_units, "qc_flag"] += "invalid_units;"
        issues["invalid_units_sold"] = int(invalid_units.sum())
        logger.warning(f"{invalid_units.sum()} rows have zero or negative units_sold.")

    # Check 4: Discount percentage out of range
    bad_discount = ~df["discount_pct"].between(0, 100)
    if bad_discount.any():
        df.loc[bad_discount, "qc_flag"] += "bad_discount;"
        issues["invalid_discount_pct"] = int(bad_discount.sum())
        logger.warning(f"{bad_discount.sum()} rows have discount_pct outside [0, 100].")

    passed = df["qc_flag"] == ""
    issues["rows_passed"] = int(passed.sum())
    issues["rows_failed"] = int((~passed).sum())
    logger.info(
        f"QC complete: {issues['rows_passed']} passed, {issues['rows_failed']} flagged."
    )
    return df, issues


def detect_anomalies(df: pd.DataFrame, columns: list = None, threshold: float = 3.0) -> pd.DataFrame:
    """
    Z-score based anomaly detection on numeric columns.
    Adds 'is_anomaly' boolean column and 'anomaly_reason' column.
    """
    if columns is None:
        columns = ["units_sold", "revenue"]

    df = df.copy()
    df["is_anomaly"] = False
    df["anomaly_reason"] = ""

    for col in columns:
        if col not in df.columns:
            continue
        col_data = df[col].dropna()
        if len(col_data) < 3:
            continue

        mean = col_data.mean()
        std = col_data.std()

        if std == 0:
            continue

        z_scores = np.abs((df[col] - mean) / std)
        anomaly_mask = z_scores > threshold

        df.loc[anomaly_mask, "is_anomaly"] = True
        df.loc[anomaly_mask, "anomaly_reason"] += f"{col} z-score={z_scores[anomaly_mask].round(2).astype(str)};"

        count = anomaly_mask.sum()
        logger.info(
            f"Anomaly detection on '{col}': {count} outliers (z > {threshold}), "
            f"mean={mean:.2f}, std={std:.2f}"
        )

    total_anomalies = df["is_anomaly"].sum()
    logger.info(f"Total anomalous rows flagged: {total_anomalies}")
    return df
