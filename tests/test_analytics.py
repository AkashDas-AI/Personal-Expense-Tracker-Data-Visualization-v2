"""Unit and integration tests for Phase 6 category-wise expense analysis."""

import json
from pathlib import Path
import pandas as pd
import pytest

from expense_tracker.analytics import (
    AnalyticsError,
    calculate_category_expenses,
    calculate_category_percentages,
    calculate_category_summary,
    get_top_expense_categories,
    prepare_debit_expenses,
    save_category_analysis_outputs,
)
from expense_tracker.config import (
    DEFAULT_CATEGORY_REPORT_JSON_PATH,
    DEFAULT_CATEGORY_REPORT_MD_PATH,
    DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
    DEFAULT_CLEANED_CSV_PATH,
)


def _sample_transactions() -> pd.DataFrame:
    """Create a small synthetic DataFrame with known debit/credit values."""
    return pd.DataFrame(
        [
            {
                "transaction_number": 1,
                "transaction_direction": "debit",
                "debit_amount": 50.0,
                "credit_amount": float("nan"),
                "category": "Groceries",
            },
            {
                "transaction_number": 2,
                "transaction_direction": "debit",
                "debit_amount": 30.0,
                "credit_amount": float("nan"),
                "category": "Groceries",
            },
            {
                "transaction_number": 3,
                "transaction_direction": "debit",
                "debit_amount": 20.0,
                "credit_amount": float("nan"),
                "category": None,
            },
            {
                "transaction_number": 4,
                "transaction_direction": "credit",
                "debit_amount": float("nan"),
                "credit_amount": 500.0,
                "category": "Salary",
            },
        ]
    )


def test_synthetic_category_totals_counts_stats_and_percentages() -> None:
    """Verify exact totals, counts, avg/min/max, ranking, and credit exclusion."""
    df = _sample_transactions()
    df_snapshot = df.copy(deep=True)

    summary, meta = calculate_category_summary(df)

    # Source DataFrame must not be mutated
    assert df.equals(df_snapshot)
    assert df["category"].isna().sum() == 1

    # Credit row excluded; 3 debit rows sum to 100.0
    assert meta["total_input_rows"] == 4
    assert meta["total_debit_transactions"] == 3
    assert meta["excluded_non_debit_transactions"] == 1
    assert meta["overall_debit_total"] == 100.0
    assert meta["category_sum_total"] == 100.0
    assert meta["reconciliation_diff"] == 0.0
    assert meta["percentage_sum"] == pytest.approx(100.0)

    # Ranking and stats
    assert summary["category"].tolist() == ["Groceries", "Uncategorized"]
    assert summary["rank"].tolist() == [1, 2]
    assert summary["transaction_count"].tolist() == [2, 1]
    assert summary["total_amount"].tolist() == [80.0, 20.0]
    assert summary["average_amount"].tolist() == [40.0, 20.0]
    assert summary["min_amount"].tolist() == [30.0, 20.0]
    assert summary["max_amount"].tolist() == [50.0, 20.0]
    assert summary["percentage_share"].tolist() == pytest.approx([80.0, 20.0])

    top1 = get_top_expense_categories(summary, n=1)
    assert len(top1) == 1
    assert top1["category"].iloc[0] == "Groceries"


def test_cleaned_dataset_category_reconciliation_and_reproducibility() -> None:
    """Run category analysis on the real cleaned CSV and verify reconciliation."""
    cleaned_df = pd.read_csv(DEFAULT_CLEANED_CSV_PATH)
    cleaned_snapshot = cleaned_df.copy(deep=True)

    summary_1, meta_1 = calculate_category_summary(cleaned_df)
    summary_2, meta_2 = calculate_category_summary(cleaned_df)

    assert cleaned_df.equals(cleaned_snapshot)
    assert summary_1.equals(summary_2)
    assert meta_1 == meta_2

    assert meta_1["total_input_rows"] == 6567
    assert meta_1["total_debit_transactions"] == 6122
    assert meta_1["excluded_non_debit_transactions"] == 445
    assert meta_1["total_categories"] == 27  # 26 named debit categories + Uncategorized
    assert meta_1["uncategorized_transactions"] == 24
    assert meta_1["overall_debit_total"] == 511178.92
    assert meta_1["category_sum_total"] == 511178.92
    assert meta_1["reconciliation_diff"] < 1e-6
    assert meta_1["percentage_sum"] == pytest.approx(100.0, rel=1e-6)

    uncat_row = summary_1[summary_1["category"] == "Uncategorized"]
    assert len(uncat_row) == 1
    assert int(uncat_row["transaction_count"].iloc[0]) == 24
    assert round(float(uncat_row["total_amount"].iloc[0]), 2) == 1851.20

    top5 = get_top_expense_categories(summary_1, n=5)
    assert len(top5) == 5
    assert top5["category"].iloc[0] == "Investment"


def test_invalid_inputs_and_duplicate_protection() -> None:
    """Reject empty, malformed, duplicate-ID, credit-only, and invalid debit inputs."""
    with pytest.raises(AnalyticsError, match="empty"):
        calculate_category_expenses(pd.DataFrame())

    with pytest.raises(AnalyticsError, match="Missing required column"):
        calculate_category_expenses(pd.DataFrame([{"transaction_number": 1}]))

    dup_df = _sample_transactions().iloc[[0, 0]].copy()
    with pytest.raises(AnalyticsError, match="Duplicate transaction_number"):
        prepare_debit_expenses(dup_df)

    credit_only = _sample_transactions().iloc[[3]].copy()
    with pytest.raises(AnalyticsError, match="No debit transactions"):
        prepare_debit_expenses(credit_only)

    missing_debit = _sample_transactions().iloc[[0]].copy()
    missing_debit["debit_amount"] = float("nan")
    with pytest.raises(AnalyticsError, match="missing debit_amount"):
        prepare_debit_expenses(missing_debit)

    negative_debit = _sample_transactions().iloc[[0]].copy()
    negative_debit["debit_amount"] = -5.0
    with pytest.raises(AnalyticsError, match="negative debit_amount"):
        prepare_debit_expenses(negative_debit)

    with pytest.raises(ValueError, match="at least 1"):
        get_top_expense_categories(pd.DataFrame([{"total_amount": 10.0}]), n=0)

    with pytest.raises(AnalyticsError, match="empty"):
        calculate_category_percentages(pd.DataFrame())


def test_save_category_analysis_outputs_and_default_artifacts(tmp_path: Path) -> None:
    """Verify output persistence to tmp_path and default generated artifacts."""
    df = _sample_transactions()
    summary, meta = calculate_category_summary(df)

    csv_out = tmp_path / "cat.csv"
    json_out = tmp_path / "cat.json"
    md_out = tmp_path / "cat.md"
    save_category_analysis_outputs(
        summary, meta, csv_path=csv_out, json_path=json_out, md_path=md_out
    )

    assert csv_out.exists() and json_out.exists() and md_out.exists()
    assert len(pd.read_csv(csv_out)) == 2
    payload = json.loads(json_out.read_text(encoding="utf-8"))
    assert payload["metadata"]["overall_debit_total"] == 100.0
    assert "currency unconfirmed" in md_out.read_text(encoding="utf-8").lower()

    # Verify default outputs generated by main.py
    assert DEFAULT_CATEGORY_SUMMARY_CSV_PATH.exists()
    assert DEFAULT_CATEGORY_REPORT_JSON_PATH.exists()
    assert DEFAULT_CATEGORY_REPORT_MD_PATH.exists()
    prod_csv = pd.read_csv(DEFAULT_CATEGORY_SUMMARY_CSV_PATH)
    assert len(prod_csv) == 27
