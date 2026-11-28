"""Configuration settings and path definitions for the expense tracker.

Author: Akash Das
"""

from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
DATA_DIR: Path = PROJECT_ROOT / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
EXTERNAL_DATA_DIR: Path = DATA_DIR / "external"

DEFAULT_PROCESSED_CSV_PATH: Path = PROCESSED_DATA_DIR / "moneydata_transactions.csv"
DEFAULT_CLEANED_CSV_PATH: Path = PROCESSED_DATA_DIR / "moneydata_transactions_cleaned.csv"

REPORTS_DIR: Path = PROJECT_ROOT / "reports"
DEFAULT_CLEANING_AUDIT_JSON_PATH: Path = REPORTS_DIR / "data_cleaning_audit.json"
DEFAULT_CLEANING_AUDIT_MD_PATH: Path = REPORTS_DIR / "data_cleaning_audit.md"
DEFAULT_FINAL_REPORT_MD_PATH: Path = REPORTS_DIR / "EXPENSE_REPORT.md"
DEFAULT_FINAL_REPORT_PDF_PATH: Path = REPORTS_DIR / "EXPENSE_REPORT.pdf"

OUTPUTS_DIR: Path = PROJECT_ROOT / "outputs"
OUTPUTS_SUMMARIES_DIR: Path = OUTPUTS_DIR / "summaries"
DEFAULT_CATEGORY_SUMMARY_CSV_PATH: Path = OUTPUTS_SUMMARIES_DIR / "category_expense_summary.csv"
DEFAULT_CATEGORY_REPORT_JSON_PATH: Path = OUTPUTS_SUMMARIES_DIR / "category_analysis_report.json"
DEFAULT_CATEGORY_REPORT_MD_PATH: Path = OUTPUTS_SUMMARIES_DIR / "category_analysis_report.md"

DEFAULT_MONTHLY_SUMMARY_CSV_PATH: Path = OUTPUTS_SUMMARIES_DIR / "monthly_expense_summary.csv"
DEFAULT_MONTHLY_CATEGORY_CSV_PATH: Path = OUTPUTS_SUMMARIES_DIR / "monthly_category_summary.csv"
DEFAULT_MONTHLY_REPORT_JSON_PATH: Path = OUTPUTS_SUMMARIES_DIR / "monthly_trend_report.json"
DEFAULT_MONTHLY_REPORT_MD_PATH: Path = OUTPUTS_SUMMARIES_DIR / "monthly_trend_report.md"
DEFAULT_INSIGHTS_JSON_PATH: Path = OUTPUTS_SUMMARIES_DIR / "insights_summary.json"
DEFAULT_INSIGHTS_MD_PATH: Path = REPORTS_DIR / "INSIGHTS_REPORT.md"

OUTPUTS_CHARTS_DIR: Path = OUTPUTS_DIR / "charts"
CHART_FILENAMES: tuple[str, ...] = (
    "CATEGORY_EXPENSE_BAR.png",
    "CATEGORY_DISTRIBUTION.png",
    "TOP_FIVE_CATEGORIES.png",
    "MONTHLY_EXPENSE_TREND.png",
    "MONTHLY_TRANSACTION_VOLUME.png",
    "MONTHLY_CATEGORY_TREND.png",
    "MONTH_OVER_MONTH_CHANGE.png",
)

EXPECTED_TRANSACTION_COLUMNS: tuple[str, ...] = (
    "transaction_number",
    "transaction_date",
    "transaction_type",
    "transaction_description",
    "debit_amount",
    "credit_amount",
    "balance",
    "category",
    "location_city",
    "location_country",
    "transaction_direction",
)
