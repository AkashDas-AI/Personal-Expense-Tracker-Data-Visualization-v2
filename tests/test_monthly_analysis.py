"""Unit and integration tests for Phase 7 monthly trend analysis."""

import json
import math
from pathlib import Path
import pandas as pd
import pytest

from expense_tracker.analytics import (
    AnalyticsError,
    calculate_monthly_category_expenses,
    calculate_monthly_expenses,
    calculate_monthly_trend_summary,
    save_monthly_analysis_outputs,
)
from expense_tracker.config import (
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_MONTHLY_CATEGORY_CSV_PATH,
    DEFAULT_MONTHLY_REPORT_JSON_PATH,
    DEFAULT_MONTHLY_REPORT_MD_PATH,
    DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
)


def _synthetic_monthly_df() -> pd.DataFrame:
    """Deterministic multi-month dataset with known MoM, zero-month, and credit cases."""
    return pd.DataFrame(
        [
            # Deliberately out of chronological order to test sorting
            {
                "transaction_number": 4,
                "transaction_date": "2022-03-10",
                "transaction_direction": "debit",
                "debit_amount": 150.0,
                "credit_amount": float("nan"),
                "category": "Bills",
            },
            {
                "transaction_number": 1,
                "transaction_date": "2022-01-05",
                "transaction_direction": "debit",
                "debit_amount": 40.0,
                "credit_amount": float("nan"),
                "category": "Groceries",
            },
            {
                "transaction_number": 2,
                "transaction_date": "2022-01-20",
                "transaction_direction": "debit",
                "debit_amount": 60.0,
                "credit_amount": float("nan"),
                "category": None,
            },
            {
                "transaction_number": 3,
                "transaction_date": "2022-02-14",
                "transaction_direction": "debit",
                "debit_amount": 0.0,
                "credit_amount": float("nan"),
                "category": "Others",
            },
            {
                "transaction_number": 5,
                "transaction_date": "2022-03-15",
                "transaction_direction": "credit",
                "debit_amount": float("nan"),
                "credit_amount": 1000.0,
                "category": "Paycheck",
            },
        ]
    )


def test_synthetic_monthly_aggregation_mom_and_zero_prev_month() -> None:
    """Verify chronological sorting, counts, averages, MoM changes, and zero-prev handling."""
    df = _synthetic_monthly_df()
    snapshot = df.copy(deep=True)

    monthly_df, monthly_cat_df, meta = calculate_monthly_trend_summary(df)

    # Non-mutation & credit exclusion
    assert df.equals(snapshot)
    assert meta["total_debit_transactions"] == 4
    assert meta["months_analyzed"] == 3
    assert meta["first_month"] == "2022-01"
    assert meta["last_month"] == "2022-03"
    assert meta["overall_debit_total"] == 250.0
    assert meta["monthly_sum_total"] == 250.0
    assert meta["monthly_category_sum_total"] == 250.0
    assert meta["reconciliation_diff"] == 0.0
    assert meta["category_reconciliation_diff"] == 0.0

    # Chronological order
    assert monthly_df["year_month"].tolist() == ["2022-01", "2022-02", "2022-03"]
    assert monthly_df["transaction_count"].tolist() == [2, 1, 1]
    assert monthly_df["total_amount"].tolist() == [100.0, 0.0, 150.0]
    assert monthly_df["average_amount"].tolist() == [50.0, 0.0, 150.0]

    # First month MoM must be NaN
    assert math.isnan(monthly_df["previous_month_total"].iloc[0])
    assert math.isnan(monthly_df["mom_change"].iloc[0])
    assert math.isnan(monthly_df["mom_pct_change"].iloc[0])

    # Second month (100 -> 0): -100.0 change, -100.0%
    assert monthly_df["previous_month_total"].iloc[1] == 100.0
    assert monthly_df["mom_change"].iloc[1] == -100.0
    assert monthly_df["mom_pct_change"].iloc[1] == pytest.approx(-100.0)

    # Third month (0 -> 150): +150.0 change, NaN pct (no inf!)
    assert monthly_df["previous_month_total"].iloc[2] == 0.0
    assert monthly_df["mom_change"].iloc[2] == 150.0
    assert math.isnan(monthly_df["mom_pct_change"].iloc[2])

    # Monthly category breakdown & Uncategorized handling
    assert "Uncategorized" in monthly_cat_df["category"].tolist()
    assert float(monthly_cat_df["total_amount"].sum()) == 250.0
    assert meta["highest_outflow_month"] == "2022-03"
    assert meta["lowest_outflow_month"] == "2022-02"
    assert meta["highest_volume_month"] == "2022-01"


def test_real_cleaned_dataset_monthly_reconciliation() -> None:
    """Verify monthly totals and monthly category totals reconcile to 511,178.92."""
    cleaned_df = pd.read_csv(DEFAULT_CLEANED_CSV_PATH)
    monthly_df, monthly_cat_df, meta = calculate_monthly_trend_summary(cleaned_df)

    assert meta["total_debit_transactions"] == 6122
    assert meta["months_analyzed"] == 85
    assert meta["first_month"] == "2015-07"
    assert meta["last_month"] == "2022-07"
    assert meta["highest_outflow_month"] == "2020-03"
    assert meta["highest_outflow_amount"] == 106341.03
    assert meta["lowest_outflow_month"] == "2015-07"
    assert meta["lowest_outflow_amount"] == 1485.87
    assert meta["overall_debit_total"] == 511178.92
    assert meta["monthly_sum_total"] == 511178.92
    assert meta["monthly_category_sum_total"] == 511178.92
    assert meta["reconciliation_diff"] < 1e-6
    assert meta["category_reconciliation_diff"] < 1e-6
    assert len(monthly_df) == 85
    assert round(float(monthly_cat_df["total_amount"].sum()), 2) == 511178.92


def test_missing_or_invalid_dates_and_malformed_inputs() -> None:
    """Reject missing/invalid dates, missing date column, empty inputs, and duplicates."""
    with pytest.raises(AnalyticsError, match="empty"):
        calculate_monthly_expenses(pd.DataFrame())

    bad_date_df = _synthetic_monthly_df().iloc[[1]].copy()
    bad_date_df["transaction_date"] = "not-a-date"
    with pytest.raises(AnalyticsError, match="missing or invalid transaction_date"):
        calculate_monthly_expenses(bad_date_df)

    null_date_df = _synthetic_monthly_df().iloc[[1]].copy()
    null_date_df["transaction_date"] = None
    with pytest.raises(AnalyticsError, match="missing or invalid transaction_date"):
        calculate_monthly_category_expenses(null_date_df)

    no_date_col = _synthetic_monthly_df().drop(columns=["transaction_date"])
    with pytest.raises(AnalyticsError, match="transaction_date"):
        calculate_monthly_expenses(no_date_col)

    dup_df = _synthetic_monthly_df().iloc[[1, 1]].copy()
    with pytest.raises(AnalyticsError, match="Duplicate transaction_number"):
        calculate_monthly_expenses(dup_df)


def test_save_monthly_analysis_outputs_and_default_artifacts(tmp_path: Path) -> None:
    """Verify monthly CSV, JSON, and Markdown outputs in tmp_path and defaults."""
    df = _synthetic_monthly_df()
    monthly_df, monthly_cat_df, meta = calculate_monthly_trend_summary(df)

    m_csv = tmp_path / "monthly.csv"
    mc_csv = tmp_path / "monthly_cat.csv"
    m_json = tmp_path / "monthly.json"
    m_md = tmp_path / "monthly.md"
    save_monthly_analysis_outputs(
        monthly_df,
        monthly_cat_df,
        meta,
        monthly_csv_path=m_csv,
        monthly_cat_csv_path=mc_csv,
        json_path=m_json,
        md_path=m_md,
    )

    assert m_csv.exists() and mc_csv.exists() and m_json.exists() and m_md.exists()
    assert len(pd.read_csv(m_csv)) == 3
    payload = json.loads(m_json.read_text(encoding="utf-8"))
    assert payload["metadata"]["overall_debit_total"] == 250.0
    assert "categorized debit outflows" in m_md.read_text(encoding="utf-8").lower()

    # Verify default outputs generated by main.py
    assert DEFAULT_MONTHLY_SUMMARY_CSV_PATH.exists()
    assert DEFAULT_MONTHLY_CATEGORY_CSV_PATH.exists()
    assert DEFAULT_MONTHLY_REPORT_JSON_PATH.exists()
    assert DEFAULT_MONTHLY_REPORT_MD_PATH.exists()
    prod_monthly = pd.read_csv(DEFAULT_MONTHLY_SUMMARY_CSV_PATH)
    assert len(prod_monthly) == 85
