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
