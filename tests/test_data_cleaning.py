"""Unit and integration tests for the Phase 5 data cleaning pipeline."""

import json
from pathlib import Path
import pandas as pd

from expense_tracker.config import (
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_CLEANING_AUDIT_JSON_PATH,
    DEFAULT_CLEANING_AUDIT_MD_PATH,
    EXPECTED_TRANSACTION_COLUMNS,
)
from expense_tracker.data_cleaning import (
    DATE_STATUS_AMBIGUOUS,
    DATE_STATUS_CORRECTED,
    DATE_STATUS_INVALID,
    DATE_STATUS_VALID,
    clean_transaction_dates,
    clean_transactions,
    save_cleaned_outputs,
)
from expense_tracker.data_loader import load_transactions


def _make_sample_df(rows: list[dict]) -> pd.DataFrame:
    """Build a minimal DataFrame matching the 11-column processed schema."""
    defaults = {
        "transaction_number": 1,
        "transaction_date": "25/07/2022",
        "transaction_type": "DEB",
        "transaction_description": "TEST MERCHANT",
        "debit_amount": 10.0,
        "credit_amount": float("nan"),
        "balance": 100.0,
        "category": "Groceries",
        "location_city": "Nottingham",
        "location_country": "UK",
        "transaction_direction": "debit",
    }
    records = [{**defaults, **r} for r in rows]
    return pd.DataFrame(records, columns=list(EXPECTED_TRANSACTION_COLUMNS))


def test_clean_transactions_reproducible_and_non_mutating() -> None:
    """Pipeline must be deterministic and never mutate the caller's DataFrame."""
    raw_df = load_transactions()
    raw_snapshot = raw_df.copy(deep=True)

    cleaned_1, report_1 = clean_transactions(raw_df)
    cleaned_2, report_2 = clean_transactions(raw_df)

    assert raw_df.equals(raw_snapshot)
    assert cleaned_1.equals(cleaned_2)
    assert report_1.date_classifications == report_2.date_classifications
    assert len(report_1.date_corrections) == len(report_2.date_corrections)


def test_known_source_dates_and_financial_integrity() -> None:
    """Verify known source examples, missing-value retention, and financial totals."""
    cleaned_df, report = clean_transactions()

    assert len(cleaned_df) == 6567
    assert report.input_rows == 6567
    assert report.output_rows == 6567
    assert report.exact_duplicates_count == 0

    # Row 0 (Tx#1): unambiguous DD/MM/YYYY
    assert cleaned_df["transaction_date"].iloc[0] == "2022-07-25"
    assert cleaned_df["transaction_date_original"].iloc[0] == "25/07/2022"
    assert cleaned_df["transaction_date_status"].iloc[0] == DATE_STATUS_VALID

    # Row 43 (Tx#44): Excel MM/DD/YYYY misinterpretation corrected via anchors
    assert cleaned_df["transaction_date"].iloc[43] == "2022-07-12"
    assert cleaned_df["transaction_date_original"].iloc[43] == "2022-12-07 00:00:00"
    assert cleaned_df["transaction_date_status"].iloc[43] == DATE_STATUS_CORRECTED

    # Date classification totals sum to 6,567
    assert sum(report.date_classifications.values()) == 6567
    assert report.date_classifications[DATE_STATUS_CORRECTED] == 2621
    assert report.date_classifications[DATE_STATUS_VALID] == 3946
    assert report.date_classifications[DATE_STATUS_AMBIGUOUS] == 0
    assert report.date_classifications[DATE_STATUS_INVALID] == 0

    # Missing values retained without fabrication
    assert report.missing_values_after["transaction_type"] == 61
    assert report.missing_values_after["category"] == 24
    assert report.missing_values_after["location_city"] == 672
    assert report.missing_values_after["location_country"] == 686

    # Text standardization reduced whitespace/case collisions without merging cities
    assert report.text_transformations["category"]["distinct_before"] == 30
    assert report.text_transformations["category"]["distinct_after"] == 29
    assert report.text_transformations["location_city"]["distinct_before"] == 58
    assert report.text_transformations["location_city"]["distinct_after"] == 54

    # Financial integrity preserved
    assert report.financial_integrity["row_count_preserved"] is True
    assert report.financial_integrity["transaction_numbers_exact_match"] is True
    assert report.financial_integrity["debit_sum_preserved"] is True
    assert report.financial_integrity["credit_sum_preserved"] is True
    assert report.financial_integrity["balance_exact_match"] is True
    assert report.financial_integrity["debit_credit_mutually_exclusive"] is True


def test_date_valid_as_is_and_same_day_month_unchanged() -> None:
    """Dates that are valid literally or have day == month must not be swapped."""
    df = _make_sample_df(
        [
            {"transaction_number": 1, "transaction_date": "15/12/2022"},
            {"transaction_number": 2, "transaction_date": "2022-12-05 00:00:00"},
            {"transaction_number": 3, "transaction_date": "2022-07-07 00:00:00"},
            {"transaction_number": 4, "transaction_date": "13/06/2022"},
        ]
    )
    dated_df, audit = clean_transaction_dates(df)
    assert dated_df["transaction_date"].tolist() == [
        "2022-12-15",
        "2022-12-05",  # literal Dec 5 fits [2022-06-13, 2022-12-15], swapped May 12 also fits? Wait: 2022-05-12 < 2022-06-13!
        "2022-07-07",
        "2022-06-13",
    ]
    assert dated_df["transaction_date_status"].tolist() == [
        DATE_STATUS_VALID,
        DATE_STATUS_VALID,
        DATE_STATUS_VALID,
        DATE_STATUS_VALID,
    ]
    assert audit["corrections"] == []


def test_ambiguous_date_preserved_as_unresolved() -> None:
    """When both literal and swapped fit anchors, preserve original and flag."""
    df = _make_sample_df(
        [
            {"transaction_number": 1, "transaction_date": "20/12/2022"},
            {"transaction_number": 2, "transaction_date": "2022-10-05 00:00:00"},
            {"transaction_number": 3, "transaction_date": "13/01/2022"},
        ]
    )
    dated_df, audit = clean_transaction_dates(df)
    assert dated_df["transaction_date"].iloc[1] == "2022-10-05 00:00:00"
    assert dated_df["transaction_date_status"].iloc[1] == DATE_STATUS_AMBIGUOUS
    assert len(audit["unresolved"]) == 1
    assert audit["unresolved"][0]["transaction_number"] == 2


def test_chronology_exception_neither_fits_preserved() -> None:
    """If neither literal nor swapped fits anchors, do not force monotonicity."""
    df = _make_sample_df(
        [
            {"transaction_number": 1, "transaction_date": "20/07/2022"},
            {"transaction_number": 2, "transaction_date": "2022-02-01 00:00:00"},
            {"transaction_number": 3, "transaction_date": "15/07/2022"},
        ]
    )
    dated_df, audit = clean_transaction_dates(df)
    assert dated_df["transaction_date"].iloc[1] == "2022-02-01 00:00:00"
    assert dated_df["transaction_date_status"].iloc[1] == DATE_STATUS_AMBIGUOUS
    assert len(audit["unresolved"]) == 1


def test_invalid_and_missing_dates_preserved_and_flagged() -> None:
    """Invalid or missing dates must not drop rows and must be flagged."""
    df = _make_sample_df(
        [
            {"transaction_number": 1, "transaction_date": "31/02/2022"},
            {"transaction_number": 2, "transaction_date": None},
            {"transaction_number": 3, "transaction_date": "bad-date"},
        ]
    )
    dated_df, audit = clean_transaction_dates(df)
    assert len(dated_df) == 3
    assert dated_df["transaction_date_status"].tolist() == [
        DATE_STATUS_INVALID,
        DATE_STATUS_INVALID,
        DATE_STATUS_INVALID,
    ]
    assert len(audit["unresolved"]) == 3


def test_text_standardization_whitespace_and_city_casing() -> None:
    """Whitespace trimming and exact case-variant city normalization."""
    df = _make_sample_df(
        [
            {"transaction_number": 1, "category": "Groceries ", "location_city": "nottingham"},
            {"transaction_number": 2, "category": "Groceries", "location_city": "Nottingham "},
            {"transaction_number": 3, "category": "Bills", "location_city": "Swansea"},
        ]
    )
    cleaned_df, _ = clean_transactions(df, source_label="synthetic")
    assert cleaned_df["category"].tolist() == ["Groceries", "Groceries", "Bills"]
    assert cleaned_df["location_city"].tolist() == ["Nottingham", "Nottingham", "Swansea"]


def test_save_cleaned_outputs_tmp_and_default_artifacts(tmp_path: Path) -> None:
    """Verify save_cleaned_outputs writes readable CSV, JSON, and Markdown files."""
    df = _make_sample_df([{"transaction_number": 1}])
    cleaned_df, report = clean_transactions(df, source_label="tmp_test")

    csv_out = tmp_path / "cleaned.csv"
    json_out = tmp_path / "audit.json"
    md_out = tmp_path / "audit.md"
    save_cleaned_outputs(
        cleaned_df,
        report,
        csv_path=csv_out,
        audit_json_path=json_out,
        audit_md_path=md_out,
    )

    assert csv_out.exists()
    assert json_out.exists()
    assert md_out.exists()
    loaded = pd.read_csv(csv_out)
    assert len(loaded) == 1
    parsed_json = json.loads(json_out.read_text(encoding="utf-8"))
    assert parsed_json["output_rows"] == 1

    # Also verify default Phase 5 artifacts generated by main.py exist and are readable
    assert DEFAULT_CLEANED_CSV_PATH.exists()
    assert DEFAULT_CLEANING_AUDIT_JSON_PATH.exists()
    assert DEFAULT_CLEANING_AUDIT_MD_PATH.exists()
    prod_cleaned = pd.read_csv(DEFAULT_CLEANED_CSV_PATH)
    assert len(prod_cleaned) == 6567
