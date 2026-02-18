"""
report.py
Generates automated weekly Excel reports with summaries, KPIs, and anomaly logs.
"""

import pandas as pd
import numpy as np
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def generate_weekly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate data by week for the weekly report."""
    summary = (
        df.groupby(["year", "week"])
        .agg(
            total_revenue=("revenue", "sum"),
            avg_revenue_per_order=("revenue", "mean"),
            total_units=("units_sold", "sum"),
            num_orders=("order_id", "count"),
            unique_reps=("sales_rep", "nunique"),
        )
        .reset_index()
    )
    summary["total_revenue"] = summary["total_revenue"].round(2)
    summary["avg_revenue_per_order"] = summary["avg_revenue_per_order"].round(2)
    return summary


def generate_region_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate data by region."""
    return (
        df.groupby("region")
        .agg(
            total_revenue=("revenue", "sum"),
            total_orders=("order_id", "count"),
            total_units=("units_sold", "sum"),
            avg_discount=("discount_pct", "mean"),
        )
        .reset_index()
        .round(2)
        .sort_values("total_revenue", ascending=False)
    )


def generate_product_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate data by product."""
    return (
        df.groupby("product")
        .agg(
            total_revenue=("revenue", "sum"),
            units_sold=("units_sold", "sum"),
            num_orders=("order_id", "count"),
        )
        .reset_index()
        .round(2)
        .sort_values("total_revenue", ascending=False)
    )


def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute top-level KPIs for the report header."""
    return {
        "Total Revenue": f"${df['revenue'].sum():,.2f}",
        "Total Orders": f"{len(df):,}",
        "Total Units Sold": f"{df['units_sold'].sum():,.0f}",
        "Avg Order Value": f"${df['revenue'].mean():,.2f}",
        "Avg Discount %": f"{df['discount_pct'].mean():.1f}%",
        "Anomalies Detected": f"{df['is_anomaly'].sum() if 'is_anomaly' in df.columns else 'N/A'}",
        "QC Failures": f"{(df['qc_flag'] != '').sum() if 'qc_flag' in df.columns else 'N/A'}",
    }


def export_report(df: pd.DataFrame, output_dir: str, qc_issues: dict = None) -> str:
    """Write the full automated report to an Excel file with multiple sheets."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Weekly_Sales_Report_{timestamp}.xlsx"
    filepath = os.path.join(output_dir, filename)

    kpis = compute_kpis(df)
    weekly = generate_weekly_summary(df)
    region = generate_region_summary(df)
    product = generate_product_summary(df)
    anomalies = df[df.get("is_anomaly", pd.Series(False, index=df.index))].copy() if "is_anomaly" in df.columns else pd.DataFrame()
    flagged = df[df.get("qc_flag", pd.Series("", index=df.index)) != ""].copy() if "qc_flag" in df.columns else pd.DataFrame()

    with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
        # Sheet 1: KPI Summary
        kpi_df = pd.DataFrame(list(kpis.items()), columns=["Metric", "Value"])
        kpi_df.to_excel(writer, sheet_name="KPI Summary", index=False)

        # Sheet 2: Weekly Summary
        weekly.to_excel(writer, sheet_name="Weekly Summary", index=False)

        # Sheet 3: Region Breakdown
        region.to_excel(writer, sheet_name="Region Breakdown", index=False)

        # Sheet 4: Product Breakdown
        product.to_excel(writer, sheet_name="Product Breakdown", index=False)

        # Sheet 5: Anomaly Log
        if not anomalies.empty:
            anomalies.to_excel(writer, sheet_name="Anomaly Log", index=False)
        else:
            pd.DataFrame({"message": ["No anomalies detected."]}).to_excel(
                writer, sheet_name="Anomaly Log", index=False
            )

        # Sheet 6: QC Failures
        if not flagged.empty:
            flagged.to_excel(writer, sheet_name="QC Failures", index=False)
        else:
            pd.DataFrame({"message": ["All rows passed QC checks."]}).to_excel(
                writer, sheet_name="QC Failures", index=False
            )

        # Sheet 7: Full Cleaned Data
        df.to_excel(writer, sheet_name="Cleaned Data", index=False)

    logger.info(f"Report saved: {filepath}")
    return filepath
