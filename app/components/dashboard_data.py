"""Data loading, filtering, and analytics helpers for the Streamlit dashboard.

This module reuses validated Phase 4–8 functions without duplicating
analytical calculations or modifying source data.

Author: Akash Das
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from pathlib import Path
import re
from typing import Any

import pandas as pd

from expense_tracker.analytics import (
    calculate_category_summary,
    calculate_monthly_trend_summary,
    prepare_debit_expenses,
)
from expense_tracker.config import (
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_FINAL_REPORT_MD_PATH,
    DEFAULT_FINAL_REPORT_PDF_PATH,
    EXPECTED_TRANSACTION_COLUMNS,
)
from expense_tracker.data_loader import load_transactions


def load_cleaned_transactions(
    csv_path: Path = DEFAULT_CLEANED_CSV_PATH,
) -> pd.DataFrame:
    """Load the cleaned transaction CSV using the Phase 4 data loader."""
    df = load_transactions(csv_path, expected_columns=EXPECTED_TRANSACTION_COLUMNS)
    parsed = pd.to_datetime(df["transaction_date"], format="%Y-%m-%d", errors="coerce")
    if parsed.isna().any():
        raise ValueError(
            "Cleaned transaction dataset contains unparseable transaction_date values."
        )
    return df


def get_filter_bounds(
    df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> dict[str, Any]:
    """Compute date bounds, available categories, and debit/credit counts."""
    debits = prepare_debit_expenses(df, uncategorized_label=uncategorized_label)
    parsed = pd.to_datetime(debits["transaction_date"], format="%Y-%m-%d")
    categories = sorted(debits["category"].astype(str).unique().tolist())

    return {
        "min_date": parsed.min().date(),
        "max_date": parsed.max().date(),
        "categories": categories,
        "total_debit_rows": int(len(debits)),
        "total_credit_rows": int((df["transaction_direction"] == "credit").sum()),
    }


def filter_debit_transactions(
    df: pd.DataFrame,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    selected_categories: Sequence[str] | None = None,
    uncategorized_label: str = "Uncategorized",
) -> pd.DataFrame:
    """Filter debit transactions by date range and category selection."""
    debits = prepare_debit_expenses(df, uncategorized_label=uncategorized_label)
    tx_dates = pd.to_datetime(debits["transaction_date"], format="%Y-%m-%d").dt.date

    mask = pd.Series(True, index=debits.index)
    if start_date is not None:
        mask &= tx_dates >= start_date
    if end_date is not None:
        mask &= tx_dates <= end_date
    if selected_categories is not None:
        mask &= debits["category"].isin(list(selected_categories))

    return debits.loc[mask].copy()


def compute_dashboard_views(
    filtered_debits: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> dict[str, Any]:
    """Compute KPIs, category summary, and monthly trends from filtered debits."""
    if filtered_debits is None or filtered_debits.empty:
        return {
            "is_empty": True,
            "total_outflow": 0.0,
            "transaction_count": 0,
            "average_outflow": 0.0,
            "active_categories": 0,
            "uncategorized_count": 0,
            "category_summary": pd.DataFrame(),
            "category_meta": {},
            "monthly_summary": pd.DataFrame(),
            "monthly_category_summary": pd.DataFrame(),
            "monthly_meta": {},
        }

    cat_summary, cat_meta = calculate_category_summary(
        filtered_debits, uncategorized_label=uncategorized_label
    )
    mon_summary, mon_cat_summary, mon_meta = calculate_monthly_trend_summary(
        filtered_debits, uncategorized_label=uncategorized_label
    )

    return {
        "is_empty": False,
        "total_outflow": cat_meta["overall_debit_total"],
        "transaction_count": cat_meta["total_debit_transactions"],
        "average_outflow": round(
            float(filtered_debits["debit_amount"].mean()), 2
        ),
        "active_categories": cat_meta["total_categories"],
        "uncategorized_count": cat_meta["uncategorized_transactions"],
        "category_summary": cat_summary,
        "category_meta": cat_meta,
        "monthly_summary": mon_summary,
        "monthly_category_summary": mon_cat_summary,
        "monthly_meta": mon_meta,
    }


def load_report_artifacts(
    *,
    markdown_path: Path = DEFAULT_FINAL_REPORT_MD_PATH,
    pdf_path: Path = DEFAULT_FINAL_REPORT_PDF_PATH,
) -> dict[str, Any]:
    """Load generated Markdown and PDF report contents if available."""
    md_text = (
        markdown_path.read_text(encoding="utf-8")
        if markdown_path.exists() and markdown_path.is_file()
        else None
    )
    pdf_bytes = (
        pdf_path.read_bytes()
        if pdf_path.exists() and pdf_path.is_file()
        else None
    )
    return {
        "markdown_path": markdown_path,
        "pdf_path": pdf_path,
        "markdown_text": md_text,
        "pdf_bytes": pdf_bytes,
    }


def sanitize_markdown_preview(markdown_text: str) -> str:
    """Replace relative chart image links with a safe note for Streamlit preview."""
    return re.sub(
        r"!\[([^\]]*)\]\(\.\./outputs/charts/[^)]+\)",
        r"*Chart (`\1`): view interactively in the dashboard tabs or download the full Markdown/PDF report.*",
        markdown_text,
    )
