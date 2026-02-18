"""
main.py
Entry point for the Python-Based Reporting Automation Pipeline.
Run this script manually or schedule it via cron/Task Scheduler for weekly automation.

Usage:
    python main.py
    python main.py --input data/raw_sales_data.csv --output reports/
"""

import argparse
import logging
import os
import sys
import time
from datetime import datetime

from ingest import load_data
from clean import clean_data
from quality_checks import run_quality_checks, detect_anomalies
from report import export_report

# ─── Logging Setup ────────────────────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
log_file = os.path.join(LOG_DIR, f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("main")


# ─── Pipeline ─────────────────────────────────────────────────────────────────
def run_pipeline(input_path: str, output_dir: str):
    """Execute the full reporting automation pipeline."""
    start_time = time.time()
    logger.info("=" * 60)
    logger.info("  REPORTING AUTOMATION PIPELINE STARTED")
    logger.info("=" * 60)

    # Step 1: Ingest
    logger.info(f"[1/4] Ingesting data from: {input_path}")
    df = load_data(input_path)
    logger.info(f"      Loaded {len(df)} rows, {len(df.columns)} columns.")

    # Step 2: Clean
    logger.info("[2/4] Cleaning and standardizing data...")
    df = clean_data(df)

    # Step 3: Quality Checks & Anomaly Detection
    logger.info("[3/4] Running data quality checks and anomaly detection...")
    df, qc_issues = run_quality_checks(df)
    df = detect_anomalies(df, columns=["units_sold", "revenue"])

    logger.info(f"      QC Summary: {qc_issues}")

    # Step 4: Generate Report
    logger.info("[4/4] Generating Excel report...")
    report_path = export_report(df, output_dir, qc_issues)

    elapsed = time.time() - start_time
    logger.info("=" * 60)
    logger.info(f"  PIPELINE COMPLETE in {elapsed:.2f}s")
    logger.info(f"  Report: {report_path}")
    logger.info(f"  Log:    {log_file}")
    logger.info("=" * 60)

    return report_path


# ─── Scheduler (optional weekly automation) ───────────────────────────────────
def schedule_weekly(input_path: str, output_dir: str):
    """
    Run the pipeline on a weekly schedule using the 'schedule' library.
    Install with: pip install schedule
    """
    try:
        import schedule
        import time as t

        logger.info("Scheduler activated. Pipeline will run every Monday at 08:00.")
        schedule.every().monday.at("08:00").do(run_pipeline, input_path, output_dir)

        while True:
            schedule.run_pending()
            t.sleep(60)

    except ImportError:
        logger.error("'schedule' library not installed. Run: pip install schedule")
        sys.exit(1)


# ─── CLI ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reporting Automation Pipeline")
    parser.add_argument(
        "--input",
        default=os.path.join(os.path.dirname(__file__), "data", "raw_sales_data.csv"),
        help="Path to input data file (CSV or Excel)",
    )
    parser.add_argument(
        "--output",
        default=os.path.join(os.path.dirname(__file__), "reports"),
        help="Directory to save the generated report",
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run on a weekly schedule instead of once",
    )
    args = parser.parse_args()

    if args.schedule:
        schedule_weekly(args.input, args.output)
    else:
        run_pipeline(args.input, args.output)
