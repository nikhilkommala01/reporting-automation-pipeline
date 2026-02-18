# Python-Based Reporting Automation Pipeline

## Project Overview

This project automates weekly sales reporting using Python (Pandas, NumPy), achieving a **30%+ reduction in manual effort** by replacing spreadsheet-based workflows with a fully scripted, end-to-end pipeline.

---

## Project Structure

```
reporting_automation/
│
├── data/
│   └── raw_sales_data.csv          # Input data (CSV or Excel)
│
├── reports/
│   └── Weekly_Sales_Report_*.xlsx  # Auto-generated reports (timestamped)
│
├── logs/
│   └── pipeline_*.log              # Execution logs (timestamped)
│
├── src/
│   ├── generate_sample_data.py     # Sample data generator (for testing)
│   ├── ingest.py                   # Data loading (CSV / Excel)
│   ├── clean.py                    # Data cleaning & standardization
│   ├── quality_checks.py           # QC checks + anomaly detection
│   └── report.py                   # Excel report generation
│
├── main.py                         # Pipeline entry point
├── requirements.txt
└── README.md
```

---

## Setup

```bash
# 1. Clone or download the project
# 2. Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Run the pipeline once
```bash
python main.py
```

### Run with custom paths
```bash
python main.py --input path/to/data.csv --output path/to/reports/
```

### Run on a weekly schedule (every Monday 08:00)
```bash
python main.py --schedule
```

### Generate sample test data
```bash
python src/generate_sample_data.py
```

---

## Pipeline Steps

| Step | Module | Description |
|------|--------|-------------|
| 1 | `ingest.py` | Load raw CSV or Excel data |
| 2 | `clean.py` | Remove duplicates, handle nulls, parse dates, recalculate revenue |
| 3 | `quality_checks.py` | Rule-based QC + z-score anomaly detection |
| 4 | `report.py` | Export multi-sheet Excel report |

---

## Output Report Sheets

| Sheet | Contents |
|-------|----------|
| KPI Summary | Total revenue, orders, units, avg order value |
| Weekly Summary | Revenue/units aggregated by week |
| Region Breakdown | Performance by sales region |
| Product Breakdown | Revenue by product |
| Anomaly Log | Rows flagged as statistical outliers |
| QC Failures | Rows that failed rule-based checks |
| Cleaned Data | Full cleaned dataset |

---

## Scheduling Options

**Option A – Python `schedule` library** (built-in, simple):
```bash
python main.py --schedule
```

**Option B – Linux cron job** (recommended for production):
```bash
# Run every Monday at 8:00 AM
0 8 * * 1 /usr/bin/python3 /path/to/reporting_automation/main.py >> /path/to/logs/cron.log 2>&1
```

**Option C – Windows Task Scheduler**:
- Action: `python main.py`
- Trigger: Weekly, Monday, 08:00

---

## Technologies Used

- **Python 3.8+**
- **Pandas** – Data cleaning, aggregation, transformation
- **NumPy** – Statistical anomaly detection (z-scores)
- **openpyxl** – Excel report generation
- **scipy** – Z-score calculations
- **schedule** – Python-native job scheduling
- **logging** – Full execution audit trail

---

## Key Features

- Automated duplicate removal, null imputation, and type standardization
- Rule-based data quality checks (negative values, out-of-range discounts, etc.)
- Z-score outlier detection across configurable columns
- Multi-sheet Excel reports with KPIs, breakdowns, and anomaly logs
- Timestamped reports and logs for full audit trail
- CLI support with `--input`, `--output`, `--schedule` flags
- Modular architecture — easy to swap data sources or add new checks
