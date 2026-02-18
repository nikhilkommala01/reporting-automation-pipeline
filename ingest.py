"""
ingest.py
Handles loading raw data from various sources (CSV, Excel).
"""

import logging
import os

import pandas as pd

logger = logging.getLogger(__name__)

def load_csv(filepath: str) -> pd.DataFrame:
    """Load data from a CSV file."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Data file not found: {filepath}")
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} rows from {filepath}")
    return df

def load_excel(filepath: str, sheet_name: str = 0) -> pd.DataFrame:
    """Load data from an Excel file."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Excel file not found: {filepath}")
    df = pd.read_excel(filepath, sheet_name=sheet_name)
    logger.info(f"Loaded {len(df)} rows from {filepath} (sheet: {sheet_name})")
    return df

def load_data(filepath: str) -> pd.DataFrame:
    """Auto-detect file type and load accordingly."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".csv":
        return load_csv(filepath)
    elif ext in (".xlsx", ".xls"):
        return load_excel(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}")
