"""Financial analytics engine for category-wise expense analysis.

This module implements Phase 6 (Category-wise Analysis). It computes
category-level expense totals, transaction counts, averages, min/max amounts,
percentage contributions, and rankings strictly from debit transactions while
excluding credits and preserving the caller's source DataFrame unmodified.

Currency remains unconfirmed in source metadata; all outputs use neutral
monetary labels without currency symbols.

Author: Akash Das
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from expense_tracker.config import (
    DEFAULT_CATEGORY_REPORT_JSON_PATH,
    DEFAULT_CATEGORY_REPORT_MD_PATH,
    DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
)

REQUIRED_CATEGORY_ANALYSIS_COLUMNS: tuple[str, ...] = (
    "transaction_number",
    "transaction_direction",
    "debit_amount",
    "category",
)


class AnalyticsError(ValueError):
    """Raised when input transaction data fails analytics validation."""


def prepare_debit_expenses(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> pd.DataFrame:
    """Validate input data and extract debit transactions for expense analysis.

    Args:
        df: Cleaned transaction DataFrame. Never mutated.
        uncategorized_label: Reporting label used when ``category`` is missing.

    Returns:
        A copy of debit-only rows with missing categories labeled for reporting.

    Raises:
        AnalyticsError: If required columns are missing, input is empty,
            ``transaction_number`` contains duplicates, no debit rows exist,
            or any debit row has a missing or negative ``debit_amount``.
    """
    if df is None or df.empty:
        raise AnalyticsError("Input transaction DataFrame is empty.")

    missing_cols = [
        col for col in REQUIRED_CATEGORY_ANALYSIS_COLUMNS if col not in df.columns
    ]
    if missing_cols:
        raise AnalyticsError(
            f"Missing required column(s) for category analysis: {', '.join(missing_cols)}"
        )

    if not df["transaction_number"].is_unique:
        raise AnalyticsError(
            "Duplicate transaction_number values detected; cannot guarantee "
            "double-counting protection."
        )

    debits = df[df["transaction_direction"] == "debit"].copy()
    if debits.empty:
        raise AnalyticsError("No debit transactions found for expense analysis.")

    if debits["debit_amount"].isna().any():
        raise AnalyticsError(
            "One or more debit transactions have a missing debit_amount."
        )

    if (debits["debit_amount"] < 0).any():
        raise AnalyticsError(
            "One or more debit transactions have a negative debit_amount."
        )

    debits["category"] = debits["category"].fillna(uncategorized_label)
    return debits


def calculate_category_expenses(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> pd.DataFrame:
    """Aggregate debit expense metrics by category, ranked descending by total."""
    debits = prepare_debit_expenses(df, uncategorized_label=uncategorized_label)

    grouped = (
        debits.groupby("category", as_index=False)["debit_amount"]
        .agg(
            transaction_count="count",
            total_amount="sum",
            average_amount="mean",
            min_amount="min",
            max_amount="max",
        )
        .sort_values(
            by=["total_amount", "category"],
            ascending=[False, True],
            kind="mergesort",
        )
        .reset_index(drop=True)
    )
    grouped.insert(0, "rank", range(1, len(grouped) + 1))
    return grouped


def calculate_category_percentages(summary_df: pd.DataFrame) -> pd.DataFrame:
    """Add ``percentage_share`` column representing each category's share of total."""
    if summary_df.empty or "total_amount" not in summary_df.columns:
        raise AnalyticsError(
            "Category summary DataFrame must be non-empty and include 'total_amount'."
        )

    result = summary_df.copy()
    overall_total = float(result["total_amount"].sum())
    if overall_total == 0.0:
        result["percentage_share"] = 0.0
    else:
        result["percentage_share"] = (result["total_amount"] / overall_total) * 100.0
    return result


def calculate_category_summary(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Compute full category-wise expense summary and reconciliation metadata."""
    debits = prepare_debit_expenses(df, uncategorized_label=uncategorized_label)
    expected_debit_total = float(debits["debit_amount"].sum())

    base_summary = calculate_category_expenses(
        df, uncategorized_label=uncategorized_label
    )
    full_summary = calculate_category_percentages(base_summary)

    category_sum_total = float(full_summary["total_amount"].sum())
    percentage_sum = float(full_summary["percentage_share"].sum())
    reconciliation_diff = abs(expected_debit_total - category_sum_total)

    metadata: dict[str, Any] = {
        "total_input_rows": int(len(df)),
        "total_debit_transactions": int(len(debits)),
        "excluded_non_debit_transactions": int(len(df) - len(debits)),
        "total_categories": int(len(full_summary)),
        "uncategorized_label": uncategorized_label,
        "uncategorized_transactions": int(
            (debits["category"] == uncategorized_label).sum()
        ),
        "overall_debit_total": round(expected_debit_total, 2),
        "category_sum_total": round(category_sum_total, 2),
        "reconciliation_diff": reconciliation_diff,
        "percentage_sum": percentage_sum,
        "currency_note": "Currency unconfirmed in source workbook; neutral monetary units used.",
    }
    return full_summary, metadata


def get_top_expense_categories(
    summary_df: pd.DataFrame,
    n: int = 5,
) -> pd.DataFrame:
    """Return the top ``n`` expense categories from a sorted category summary."""
    if n < 1:
        raise ValueError("n must be at least 1.")
    if summary_df.empty:
        raise AnalyticsError("Cannot select top categories from an empty summary.")
    return summary_df.head(n).reset_index(drop=True)


def save_category_analysis_outputs(
    summary_df: pd.DataFrame,
    metadata: dict[str, Any],
    *,
    csv_path: Path = DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
    json_path: Path = DEFAULT_CATEGORY_REPORT_JSON_PATH,
    md_path: Path = DEFAULT_CATEGORY_REPORT_MD_PATH,
) -> None:
    """Persist category summary CSV and JSON/Markdown analysis reports."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)

    summary_df.to_csv(csv_path, index=False, encoding="utf-8")

    payload = {
        "metadata": metadata,
        "top_5_categories": summary_df.head(5).to_dict(orient="records"),
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# Category-wise Expense Analysis Report",
        "",
        f"- **Total Input Transactions:** `{metadata['total_input_rows']}`",
        f"- **Debit Transactions Analyzed:** `{metadata['total_debit_transactions']}`",
        f"- **Excluded Non-Debit Transactions (Credits):** `{metadata['excluded_non_debit_transactions']}`",
        f"- **Distinct Categories (incl. `{metadata['uncategorized_label']}`):** `{metadata['total_categories']}`",
        f"- **Total Debit Expenses (currency unconfirmed):** `{metadata['overall_debit_total']:.2f}`",
        f"- **Category Sum Reconciliation Diff:** `{metadata['reconciliation_diff']:.6f}`",
        f"- **Percentage Sum:** `{metadata['percentage_sum']:.4f}%`",
        f"- **Note:** {metadata['currency_note']}",
        "",
        "## Category Breakdown (Ranked by Total Amount)",
        "",
        "| Rank | Category | Count | Total Amount | Average | Min | Max | Share (%) |",
        "| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in summary_df.itertuples(index=False):
        lines.append(
            f"| {row.rank} | {row.category} | {row.transaction_count} | "
            f"{row.total_amount:.2f} | {row.average_amount:.2f} | "
            f"{row.min_amount:.2f} | {row.max_amount:.2f} | {row.percentage_share:.2f}% |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
