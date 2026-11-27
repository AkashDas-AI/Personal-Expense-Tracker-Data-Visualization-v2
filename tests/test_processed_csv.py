"""Validation tests for the standardized MoneyData processed CSV (Phase 3)."""

from pathlib import Path
import pandas as pd


PROCESSED_CSV = Path("data/processed/moneydata_transactions.csv")
EXPECTED_COLUMNS = [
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
]


def test_processed_csv_exists_and_readable() -> None:
    """Processed CSV should exist and load cleanly into Pandas."""
    assert PROCESSED_CSV.exists(), f"Missing processed CSV: {PROCESSED_CSV}"
    df = pd.read_csv(PROCESSED_CSV)
    assert df.shape == (6567, 11)
    assert list(df.columns) == EXPECTED_COLUMNS


def test_transaction_ids_and_balance_integrity() -> None:
    """Transaction numbers should be unique and balances non-null."""
    df = pd.read_csv(PROCESSED_CSV)
    assert df["transaction_number"].notna().all()
    assert df["transaction_number"].is_unique
    assert df["balance"].notna().all()


def test_debit_credit_mutual_exclusivity() -> None:
    """Each row must be either a debit or a credit, never both or neither."""
    df = pd.read_csv(PROCESSED_CSV)
    both_present = df["debit_amount"].notna() & df["credit_amount"].notna()
    both_missing = df["debit_amount"].isna() & df["credit_amount"].isna()
    assert int(both_present.sum()) == 0
    assert int(both_missing.sum()) == 0

    counts = df["transaction_direction"].value_counts().to_dict()
    assert counts == {"debit": 6122, "credit": 445}
