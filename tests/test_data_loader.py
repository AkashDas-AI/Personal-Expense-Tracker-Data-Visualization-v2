"""Unit and integration tests for the transaction data loader (Phase 4)."""

from pathlib import Path
import pandas as pd
import pytest

from expense_tracker.config import EXPECTED_TRANSACTION_COLUMNS
from expense_tracker.data_loader import (
    DataFileNotFoundError,
    DataLoadError,
    load_transactions,
    validate_transaction_schema,
)


def test_load_default_processed_csv_shape_and_columns() -> None:
    """Default loader should return all 6,567 rows and 11 expected columns."""
    df = load_transactions()
    assert df.shape == (6567, 11)
    assert tuple(df.columns) == EXPECTED_TRANSACTION_COLUMNS


def test_load_preserves_values_missing_values_and_raw_dates() -> None:
    """Loader must preserve transaction numbers, amounts, nulls, and raw dates."""
    df = load_transactions()

    # Transaction numbers & financial values preserved
    assert int(df["transaction_number"].iloc[0]) == 1
    assert float(df["debit_amount"].iloc[0]) == 3.11
    assert pd.isna(df["credit_amount"].iloc[0])
    assert float(df["balance"].iloc[0]) == 541.43

    # Missing values preserved (not filled)
    assert int(df["debit_amount"].isna().sum()) == 445
    assert int(df["credit_amount"].isna().sum()) == 6122
    assert int(df["transaction_type"].isna().sum()) == 61
    assert int(df["category"].isna().sum()) == 24
    assert int(df["location_city"].isna().sum()) == 672
    assert int(df["location_country"].isna().sum()) == 686

    # Raw date strings preserved without Phase 5 normalization
    assert df["transaction_date"].iloc[0] == "25/07/2022"
    assert df["transaction_date"].iloc[43] == "2022-12-07 00:00:00"


def test_load_custom_csv_path(tmp_path: Path) -> None:
    """Loader should accept a custom file path for testing and reuse."""
    sample_csv = tmp_path / "sample.csv"
    header = ",".join(EXPECTED_TRANSACTION_COLUMNS)
    row = "1,25/07/2022,DEB,TEST ITEM,10.50,,100.00,Groceries,Nottingham,UK,debit"
    sample_csv.write_text(f"{header}\n{row}\n", encoding="utf-8")

    df = load_transactions(sample_csv)
    assert df.shape == (1, 11)
    assert df["transaction_description"].iloc[0] == "TEST ITEM"


def test_missing_file_raises_data_file_not_found(tmp_path: Path) -> None:
    """Non-existent file path should raise DataFileNotFoundError (and FileNotFoundError)."""
    missing_path = tmp_path / "does_not_exist.csv"
    with pytest.raises(DataFileNotFoundError) as exc_info:
        load_transactions(missing_path)
    assert isinstance(exc_info.value, FileNotFoundError)
    assert "not found" in str(exc_info.value).lower()


def test_directory_path_raises_data_load_error(tmp_path: Path) -> None:
    """Passing a directory instead of a file should raise DataLoadError."""
    with pytest.raises(DataLoadError, match="not a file"):
        load_transactions(tmp_path)


def test_empty_file_raises_data_load_error(tmp_path: Path) -> None:
    """A 0-byte CSV file should raise DataLoadError."""
    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("", encoding="utf-8")

    with pytest.raises(DataLoadError, match="empty"):
        load_transactions(empty_file)


def test_header_only_csv_raises_data_load_error(tmp_path: Path) -> None:
    """A CSV with headers but zero rows should raise DataLoadError."""
    header_only = tmp_path / "header_only.csv"
    header_only.write_text(",".join(EXPECTED_TRANSACTION_COLUMNS) + "\n", encoding="utf-8")

    with pytest.raises(DataLoadError, match="no records"):
        load_transactions(header_only)


def test_missing_required_columns_raises_data_load_error(tmp_path: Path) -> None:
    """A CSV missing required columns should raise DataLoadError naming them."""
    bad_schema = tmp_path / "missing_cols.csv"
    bad_schema.write_text("transaction_number,transaction_date\n1,25/07/2022\n", encoding="utf-8")

    with pytest.raises(DataLoadError, match="Missing required column"):
        load_transactions(bad_schema)


def test_malformed_csv_raises_data_load_error(tmp_path: Path) -> None:
    """Unreadable or malformed CSV files should raise DataLoadError."""
    malformed = tmp_path / "malformed.csv"
    malformed.write_bytes(b"\xff\xfe\x00\x00invalid_utf8_bytes")

    with pytest.raises(DataLoadError):
        load_transactions(malformed)


def test_parser_error_csv_raises_data_load_error(tmp_path: Path) -> None:
    """A CSV with broken quoting/field structure should raise DataLoadError."""
    broken_csv = tmp_path / "broken_quotes.csv"
    header = ",".join(EXPECTED_TRANSACTION_COLUMNS)
    # Unclosed quote across lines / mismatched fields triggers ParserError
    broken_csv.write_text(
        f'{header}\n1,"unclosed quote,DEB,DESC,10,,100,Cat,City,UK,debit\n'
        '2,25/07/2022,DEB,DESC,10,,100,Cat,City,UK,debit,EXTRA_COL\n',
        encoding="utf-8",
    )

    with pytest.raises(DataLoadError):
        load_transactions(broken_csv)


def test_validate_transaction_schema_direct() -> None:
    """validate_transaction_schema should accept valid DataFrames and reject empty ones."""
    valid_df = pd.DataFrame(
        [{col: "x" for col in EXPECTED_TRANSACTION_COLUMNS}]
    )
    validate_transaction_schema(valid_df)

    empty_df = pd.DataFrame(columns=EXPECTED_TRANSACTION_COLUMNS)
    with pytest.raises(DataLoadError, match="no records"):
        validate_transaction_schema(empty_df)
