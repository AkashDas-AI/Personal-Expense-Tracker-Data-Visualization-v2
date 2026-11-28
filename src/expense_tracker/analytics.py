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
    DEFAULT_MONTHLY_CATEGORY_CSV_PATH,
    DEFAULT_MONTHLY_REPORT_JSON_PATH,
    DEFAULT_MONTHLY_REPORT_MD_PATH,
    DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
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


def _prepare_dated_debit_expenses(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> pd.DataFrame:
    """Extract debit rows and validate strict ISO ``YYYY-MM-DD`` dates."""
    debits = prepare_debit_expenses(df, uncategorized_label=uncategorized_label)
    if "transaction_date" not in debits.columns:
        raise AnalyticsError(
            "Missing required column(s) for monthly analysis: transaction_date"
        )

    parsed_dates = pd.to_datetime(
        debits["transaction_date"],
        format="%Y-%m-%d",
        errors="coerce",
    )
    invalid_count = int(parsed_dates.isna().sum())
    if invalid_count > 0:
        raise AnalyticsError(
            f"Found {invalid_count} debit transaction(s) with missing or invalid "
            "transaction_date (expected YYYY-MM-DD)."
        )

    debits["year_month"] = parsed_dates.dt.strftime("%Y-%m")
    return debits


def calculate_monthly_expenses(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> pd.DataFrame:
    """Aggregate debit outflows by calendar month (YYYY-MM) with MoM changes.

    First-month and zero previous-month percentage changes are returned as
    ``NaN`` rather than infinite values.
    """
    debits = _prepare_dated_debit_expenses(
        df, uncategorized_label=uncategorized_label
    )

    monthly = (
        debits.groupby("year_month", as_index=False)["debit_amount"]
        .agg(
            transaction_count="count",
            total_amount="sum",
            average_amount="mean",
            min_amount="min",
            max_amount="max",
        )
        .sort_values(by="year_month", ascending=True, kind="mergesort")
        .reset_index(drop=True)
    )

    monthly["previous_month_total"] = monthly["total_amount"].shift(1)
    monthly["mom_change"] = monthly["total_amount"] - monthly["previous_month_total"]

    valid_prev = monthly["previous_month_total"].notna() & (
        monthly["previous_month_total"] != 0.0
    )
    monthly["mom_pct_change"] = float("nan")
    monthly.loc[valid_prev, "mom_pct_change"] = (
        monthly.loc[valid_prev, "mom_change"]
        / monthly.loc[valid_prev, "previous_month_total"]
    ) * 100.0
    return monthly


def calculate_monthly_category_expenses(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> pd.DataFrame:
    """Aggregate categorized debit outflows by calendar month and category."""
    debits = _prepare_dated_debit_expenses(
        df, uncategorized_label=uncategorized_label
    )

    monthly_cat = (
        debits.groupby(["year_month", "category"], as_index=False)["debit_amount"]
        .agg(
            transaction_count="count",
            total_amount="sum",
            average_amount="mean",
            min_amount="min",
            max_amount="max",
        )
        .sort_values(
            by=["year_month", "total_amount", "category"],
            ascending=[True, False, True],
            kind="mergesort",
        )
        .reset_index(drop=True)
    )
    return monthly_cat


def calculate_monthly_trend_summary(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Compute monthly totals, monthly category breakdown, and trend summary."""
    debits = _prepare_dated_debit_expenses(
        df, uncategorized_label=uncategorized_label
    )
    expected_debit_total = float(debits["debit_amount"].sum())

    monthly_df = calculate_monthly_expenses(
        df, uncategorized_label=uncategorized_label
    )
    monthly_cat_df = calculate_monthly_category_expenses(
        df, uncategorized_label=uncategorized_label
    )

    monthly_sum = float(monthly_df["total_amount"].sum())
    monthly_cat_sum = float(monthly_cat_df["total_amount"].sum())

    highest_row = monthly_df.sort_values(
        by=["total_amount", "year_month"], ascending=[False, True], kind="mergesort"
    ).iloc[0]
    lowest_row = monthly_df.sort_values(
        by=["total_amount", "year_month"], ascending=[True, True], kind="mergesort"
    ).iloc[0]
    volume_row = monthly_df.sort_values(
        by=["transaction_count", "year_month"], ascending=[False, True], kind="mergesort"
    ).iloc[0]

    metadata: dict[str, Any] = {
        "total_debit_transactions": int(len(debits)),
        "months_analyzed": int(len(monthly_df)),
        "first_month": str(monthly_df["year_month"].iloc[0]),
        "last_month": str(monthly_df["year_month"].iloc[-1]),
        "highest_outflow_month": str(highest_row["year_month"]),
        "highest_outflow_amount": round(float(highest_row["total_amount"]), 2),
        "lowest_outflow_month": str(lowest_row["year_month"]),
        "lowest_outflow_amount": round(float(lowest_row["total_amount"]), 2),
        "highest_volume_month": str(volume_row["year_month"]),
        "highest_volume_count": int(volume_row["transaction_count"]),
        "overall_debit_total": round(expected_debit_total, 2),
        "monthly_sum_total": round(monthly_sum, 2),
        "monthly_category_sum_total": round(monthly_cat_sum, 2),
        "reconciliation_diff": abs(expected_debit_total - monthly_sum),
        "category_reconciliation_diff": abs(expected_debit_total - monthly_cat_sum),
        "average_monthly_outflow": round(float(monthly_df["total_amount"].mean()), 2),
        "tie_breaking_rule": "Ties in highest/lowest monthly metrics are broken by earliest calendar month (YYYY-MM ascending).",
        "currency_note": "Currency unconfirmed in source workbook; neutral monetary units used.",
    }
    return monthly_df, monthly_cat_df, metadata


def save_monthly_analysis_outputs(
    monthly_df: pd.DataFrame,
    monthly_cat_df: pd.DataFrame,
    metadata: dict[str, Any],
    *,
    monthly_csv_path: Path = DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
    monthly_cat_csv_path: Path = DEFAULT_MONTHLY_CATEGORY_CSV_PATH,
    json_path: Path = DEFAULT_MONTHLY_REPORT_JSON_PATH,
    md_path: Path = DEFAULT_MONTHLY_REPORT_MD_PATH,
) -> None:
    """Persist monthly summary CSVs and JSON/Markdown trend reports."""
    for path in (monthly_csv_path, monthly_cat_csv_path, json_path, md_path):
        path.parent.mkdir(parents=True, exist_ok=True)

    monthly_df.to_csv(monthly_csv_path, index=False, encoding="utf-8")
    monthly_cat_df.to_csv(monthly_cat_csv_path, index=False, encoding="utf-8")

    top_months = monthly_df.sort_values(
        by=["total_amount", "year_month"], ascending=[False, True], kind="mergesort"
    ).head(5)
    payload = {
        "metadata": metadata,
        "top_5_outflow_months": top_months.where(top_months.notna(), None).to_dict(
            orient="records"
        ),
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# Monthly Trend Analysis Report (Categorized Debit Outflows)",
        "",
        f"- **Period Covered:** `{metadata['first_month']}` to `{metadata['last_month']}` (`{metadata['months_analyzed']}` months)",
        f"- **Debit Transactions Analyzed:** `{metadata['total_debit_transactions']}`",
        f"- **Total Categorized Debit Outflows (currency unconfirmed):** `{metadata['overall_debit_total']:.2f}`",
        f"- **Average Monthly Debit Outflow:** `{metadata['average_monthly_outflow']:.2f}`",
        f"- **Highest-Outflow Month:** `{metadata['highest_outflow_month']}` (`{metadata['highest_outflow_amount']:.2f}`)",
        f"- **Lowest-Outflow Month:** `{metadata['lowest_outflow_month']}` (`{metadata['lowest_outflow_amount']:.2f}`)",
        f"- **Highest Transaction-Volume Month:** `{metadata['highest_volume_month']}` (`{metadata['highest_volume_count']}` transactions)",
        f"- **Monthly Reconciliation Diff:** `{metadata['reconciliation_diff']:.6f}`",
        f"- **Monthly Category Reconciliation Diff:** `{metadata['category_reconciliation_diff']:.6f}`",
        f"- **Tie-Breaking Rule:** {metadata['tie_breaking_rule']}",
        f"- **Note:** {metadata['currency_note']}",
        "",
        "## Top 5 Outflow Months",
        "",
        "| Month | Count | Total Amount | Average | Min | Max |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in top_months.itertuples(index=False):
        lines.append(
            f"| {row.year_month} | {row.transaction_count} | {row.total_amount:.2f} | "
            f"{row.average_amount:.2f} | {row.min_amount:.2f} | {row.max_amount:.2f} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
