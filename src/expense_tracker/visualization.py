"""Static data visualization module for categorized debit outflow analysis.

This module implements Phase 8 (Data Visualization) using Matplotlib and
Seaborn. All charts consume validated Phase 6 and Phase 7 summary tables,
use neutral monetary labels (currency remains unconfirmed), and render to
high-DPI PNG files without opening interactive GUI windows.

Author: Akash Das
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns

from expense_tracker.config import OUTPUTS_CHARTS_DIR

sns.set_theme(style="whitegrid", context="notebook")

_CURRENCY_NOTE = "Source: MoneyData (Categorized Debit Outflows; currency unconfirmed)"


class VisualizationError(ValueError):
    """Raised when chart input data is empty, missing columns, or invalid."""


def _validate_df(
    df: pd.DataFrame,
    required_columns: Sequence[str],
    label: str,
) -> pd.DataFrame:
    """Validate that a DataFrame is non-empty and contains required columns."""
    if df is None or df.empty:
        raise VisualizationError(f"{label} DataFrame is empty; cannot render chart.")
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise VisualizationError(
            f"{label} DataFrame is missing required column(s): {', '.join(missing)}"
        )
    return df.copy()


def _save_figure(fig: plt.Figure, output_path: Path) -> Path:
    """Save figure to ``output_path`` creating parent directories if needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def _apply_spaced_month_ticks(ax: plt.Axes, months: list[str], max_ticks: int = 15) -> None:
    """Set readable chronological x-ticks without label overlap."""
    n = len(months)
    step = max(1, (n + max_ticks - 1) // max_ticks)
    positions = list(range(0, n, step))
    if (n - 1) not in positions:
        positions.append(n - 1)
    ax.set_xticks(positions)
    ax.set_xticklabels([months[i] for i in positions], rotation=45, ha="right")


def plot_category_expense_bar(
    category_summary_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Render horizontal bar chart of total categorized debit outflows by category."""
    df = _validate_df(
        category_summary_df,
        ("category", "total_amount"),
        "Category summary",
    )
    df = df.sort_values(
        by=["total_amount", "category"],
        ascending=[True, False],
        kind="mergesort",
    )

    fig_height = max(6.0, 0.34 * len(df))
    fig, ax = plt.subplots(figsize=(12, fig_height))
    bars = ax.barh(df["category"], df["total_amount"], color="#2B6CB0")

    max_val = float(df["total_amount"].max()) if len(df) else 0.0
    offset = max_val * 0.01 if max_val > 0 else 1.0
    for bar, val in zip(bars, df["total_amount"]):
        ax.text(
            bar.get_width() + offset,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,.2f}",
            va="center",
            ha="left",
            fontsize=8.5,
        )

    ax.set_xlim(0, max_val * 1.15 if max_val > 0 else 1.0)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax.set_title("Categorized Debit Outflows by Category", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Total Outflow Amount (Currency Unconfirmed)", fontsize=11)
    ax.set_ylabel("Category", fontsize=11)
    fig.text(0.01, -0.01, _CURRENCY_NOTE, fontsize=8.5, color="#555555")
    fig.tight_layout()
    return _save_figure(fig, output_path)


def plot_category_distribution(
    category_summary_df: pd.DataFrame,
    output_path: Path,
    *,
    top_n_labels: int = 8,
) -> Path:
    """Render category percentage distribution grouping smaller categories cleanly."""
    df = _validate_df(
        category_summary_df,
        ("category", "total_amount", "percentage_share"),
        "Category summary",
    )
    df = df.sort_values(
        by=["total_amount", "category"],
        ascending=[False, True],
        kind="mergesort",
    ).reset_index(drop=True)

    if len(df) > top_n_labels:
        top_part = df.iloc[:top_n_labels][["category", "percentage_share"]].copy()
        other_pct = float(df.iloc[top_n_labels:]["percentage_share"].sum())
        other_count = len(df) - top_n_labels
        other_row = pd.DataFrame(
            [{"category": f"Other Categories ({other_count})", "percentage_share": other_pct}]
        )
        plot_df = pd.concat([top_part, other_row], ignore_index=True)
    else:
        plot_df = df[["category", "percentage_share"]].copy()

    fig, ax = plt.subplots(figsize=(10, 6.5))
    colors = sns.color_palette("tab10", n_colors=len(plot_df))
    wedges, _ = ax.pie(
        plot_df["percentage_share"],
        startangle=140,
        colors=colors,
        wedgeprops={"width": 0.45, "edgecolor": "white"},
    )

    legend_labels = [
        f"{row.category}: {row.percentage_share:.2f}%"
        for row in plot_df.itertuples(index=False)
    ]
    ax.legend(
        wedges,
        legend_labels,
        title="Category Share",
        loc="center left",
        bbox_to_anchor=(1.0, 0.5),
        frameon=False,
        fontsize=9.5,
    )
    ax.set_title(
        "Percentage Share of Categorized Debit Outflows",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    fig.text(
        0.01,
        0.01,
        f"{_CURRENCY_NOTE} | Total categories: {len(df)}",
        fontsize=8.5,
        color="#555555",
    )
    fig.tight_layout()
    return _save_figure(fig, output_path)


def plot_top_five_categories(
    category_summary_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Render horizontal bar chart of the top five categories by debit outflow."""
    df = _validate_df(
        category_summary_df,
        ("category", "total_amount", "percentage_share"),
        "Category summary",
    )
    top5 = (
        df.sort_values(
            by=["total_amount", "category"],
            ascending=[False, True],
            kind="mergesort",
        )
        .head(5)
        .iloc[::-1]
    )

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    bars = ax.barh(top5["category"], top5["total_amount"], color="#2C7A7B")
    max_val = float(top5["total_amount"].max()) if len(top5) else 0.0
    offset = max_val * 0.015 if max_val > 0 else 1.0

    for bar, row in zip(bars, top5.itertuples(index=False)):
        ax.text(
            bar.get_width() + offset,
            bar.get_y() + bar.get_height() / 2,
            f"{row.total_amount:,.2f} ({row.percentage_share:.1f}%)",
            va="center",
            ha="left",
            fontsize=9.5,
        )

    ax.set_xlim(0, max_val * 1.24 if max_val > 0 else 1.0)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax.set_title("Top 5 Categories by Categorized Debit Outflows", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Total Outflow Amount (Currency Unconfirmed)", fontsize=11)
    ax.set_ylabel("Category", fontsize=11)
    fig.text(0.01, -0.02, _CURRENCY_NOTE, fontsize=8.5, color="#555555")
    fig.tight_layout()
    return _save_figure(fig, output_path)


def plot_monthly_expense_trend(
    monthly_summary_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Render chronological line chart of monthly categorized debit outflows."""
    df = _validate_df(
        monthly_summary_df,
        ("year_month", "total_amount"),
        "Monthly summary",
    )
    df = df.sort_values(by="year_month", ascending=True, kind="mergesort").reset_index(drop=True)
    months = df["year_month"].astype(str).tolist()

    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.plot(range(len(df)), df["total_amount"], marker="o", markersize=3.5, linewidth=2.0, color="#2B6CB0")

    peak_idx = int(df["total_amount"].idxmax())
    peak_val = float(df.loc[peak_idx, "total_amount"])
    peak_month = str(df.loc[peak_idx, "year_month"])
    ax.annotate(
        f"Peak: {peak_month}\n({peak_val:,.2f})",
        xy=(peak_idx, peak_val),
        xytext=(max(0, peak_idx - 8), peak_val * 0.92),
        arrowprops={"arrowstyle": "->", "color": "#C53030", "lw": 1.2},
        fontsize=9,
        fontweight="bold",
        color="#C53030",
    )

    _apply_spaced_month_ticks(ax, months)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax.set_title("Monthly Categorized Debit Outflow Trend", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Calendar Month (YYYY-MM)", fontsize=11)
    ax.set_ylabel("Monthly Outflow Amount (Currency Unconfirmed)", fontsize=11)
    fig.text(0.01, -0.02, _CURRENCY_NOTE, fontsize=8.5, color="#555555")
    fig.tight_layout()
    return _save_figure(fig, output_path)


def plot_monthly_transaction_volume(
    monthly_summary_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Render bar chart of monthly debit transaction counts in chronological order."""
    df = _validate_df(
        monthly_summary_df,
        ("year_month", "transaction_count"),
        "Monthly summary",
    )
    df = df.sort_values(by="year_month", ascending=True, kind="mergesort").reset_index(drop=True)
    months = df["year_month"].astype(str).tolist()

    fig, ax = plt.subplots(figsize=(13, 5.2))
    ax.bar(range(len(df)), df["transaction_count"], color="#3182CE", width=0.75)

    _apply_spaced_month_ticks(ax, months)
    ax.set_title("Monthly Debit Transaction Volume", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Calendar Month (YYYY-MM)", fontsize=11)
    ax.set_ylabel("Debit Transaction Count", fontsize=11)
    fig.text(0.01, -0.02, _CURRENCY_NOTE, fontsize=8.5, color="#555555")
    fig.tight_layout()
    return _save_figure(fig, output_path)


def prepare_monthly_category_pivot(
    monthly_category_df: pd.DataFrame,
    *,
    top_n: int = 5,
    other_label: str = "Other Categories",
) -> tuple[pd.DataFrame, list[str]]:
    """Build a zero-filled monthly pivot table for top ``top_n`` categories + others."""
    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    df = _validate_df(
        monthly_category_df,
        ("year_month", "category", "total_amount"),
        "Monthly category summary",
    )

    cat_totals = (
        df.groupby("category", as_index=False)["total_amount"]
        .sum()
        .sort_values(
            by=["total_amount", "category"],
            ascending=[False, True],
            kind="mergesort",
        )
    )
    selected_cats = cat_totals["category"].head(top_n).tolist()

    df["plot_category"] = df["category"].where(
        df["category"].isin(selected_cats),
        other_label,
    )
    grouped = (
        df.groupby(["year_month", "plot_category"], as_index=False)["total_amount"]
        .sum()
        .sort_values(by="year_month", ascending=True, kind="mergesort")
    )

    months = sorted(grouped["year_month"].astype(str).unique().tolist())
    pivot = (
        grouped.pivot(index="year_month", columns="plot_category", values="total_amount")
        .reindex(months)
        .fillna(0.0)
    )

    ordered_cols = [c for c in selected_cats if c in pivot.columns]
    if other_label in pivot.columns:
        ordered_cols.append(other_label)
    return pivot[ordered_cols], selected_cats


def plot_monthly_category_trend(
    monthly_category_df: pd.DataFrame,
    output_path: Path,
    *,
    top_n: int = 5,
    other_label: str = "Other Categories",
) -> Path:
    """Render monthly outflow trend for top ``top_n`` categories plus aggregated others.

    Categories are selected deterministically by overall ``total_amount`` descending
    (tie-broken alphabetically by ``category``). Remaining categories are summed
    into ``other_label`` rather than silently discarded, and absent month/category
    pairs are zero-filled so single-month categories render visibly.
    """
    pivot, selected_cats = prepare_monthly_category_pivot(
        monthly_category_df,
        top_n=top_n,
        other_label=other_label,
    )
    months = pivot.index.astype(str).tolist()
    ordered_cols = list(pivot.columns)

    fig, ax = plt.subplots(figsize=(13.5, 6.0))
    palette = sns.color_palette("tab10", n_colors=len(ordered_cols))
    for col, color in zip(ordered_cols, palette):
        linestyle = "--" if col == other_label else "-"
        ax.plot(
            range(len(months)),
            pivot[col].values,
            label=col,
            linewidth=1.8,
            linestyle=linestyle,
            marker="o",
            markersize=3.2,
            color=color,
        )

    _apply_spaced_month_ticks(ax, months)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax.set_title(
        f"Monthly Debit Outflow Trends: Top {len(selected_cats)} Categories + {other_label}",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Calendar Month (YYYY-MM)", fontsize=11)
    ax.set_ylabel("Monthly Outflow Amount (Currency Unconfirmed)", fontsize=11)
    ax.legend(title="Category", loc="upper left", frameon=True, fontsize=9)
    fig.text(
        0.01,
        -0.02,
        f"{_CURRENCY_NOTE} | Top {top_n} selected by total outflow; remaining categories summed as '{other_label}'.",
        fontsize=8.5,
        color="#555555",
    )
    fig.tight_layout()
    return _save_figure(fig, output_path)


def plot_month_over_month_change(
    monthly_summary_df: pd.DataFrame,
    output_path: Path,
) -> Path:
    """Render bar chart of month-over-month absolute change, omitting undefined NaNs."""
    df = _validate_df(
        monthly_summary_df,
        ("year_month", "mom_change"),
        "Monthly summary",
    )
    df = df.sort_values(by="year_month", ascending=True, kind="mergesort").reset_index(drop=True)

    # Filter out undefined MoM rows (e.g., first month) rather than plotting 0
    valid = df[df["mom_change"].notna()].reset_index(drop=True)
    if valid.empty:
        raise VisualizationError(
            "No defined month-over-month change values available to plot."
        )

    months = valid["year_month"].astype(str).tolist()
    colors = ["#2F855A" if val >= 0 else "#C53030" for val in valid["mom_change"]]

    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.bar(range(len(valid)), valid["mom_change"], color=colors, width=0.75)
    ax.axhline(0.0, color="#333333", linewidth=1.0)

    _apply_spaced_month_ticks(ax, months)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax.set_title(
        "Month-over-Month Absolute Change in Categorized Debit Outflows",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Calendar Month (YYYY-MM)", fontsize=11)
    ax.set_ylabel("MoM Change (Currency Unconfirmed)", fontsize=11)
    fig.text(
        0.01,
        -0.02,
        f"{_CURRENCY_NOTE} | First month (undefined NaN MoM) excluded to avoid zero-bar artifacts.",
        fontsize=8.5,
        color="#555555",
    )
    fig.tight_layout()
    return _save_figure(fig, output_path)


def generate_all_charts(
    category_summary_df: pd.DataFrame,
    monthly_summary_df: pd.DataFrame,
    monthly_category_df: pd.DataFrame,
    *,
    output_dir: Path = OUTPUTS_CHARTS_DIR,
) -> dict[str, Path]:
    """Generate all seven Phase 8 static PNG charts and return their file paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    return {
        "CATEGORY_EXPENSE_BAR.png": plot_category_expense_bar(
            category_summary_df, output_dir / "CATEGORY_EXPENSE_BAR.png"
        ),
        "CATEGORY_DISTRIBUTION.png": plot_category_distribution(
            category_summary_df, output_dir / "CATEGORY_DISTRIBUTION.png"
        ),
        "TOP_FIVE_CATEGORIES.png": plot_top_five_categories(
            category_summary_df, output_dir / "TOP_FIVE_CATEGORIES.png"
        ),
        "MONTHLY_EXPENSE_TREND.png": plot_monthly_expense_trend(
            monthly_summary_df, output_dir / "MONTHLY_EXPENSE_TREND.png"
        ),
        "MONTHLY_TRANSACTION_VOLUME.png": plot_monthly_transaction_volume(
            monthly_summary_df, output_dir / "MONTHLY_TRANSACTION_VOLUME.png"
        ),
        "MONTHLY_CATEGORY_TREND.png": plot_monthly_category_trend(
            monthly_category_df, output_dir / "MONTHLY_CATEGORY_TREND.png"
        ),
        "MONTH_OVER_MONTH_CHANGE.png": plot_month_over_month_change(
            monthly_summary_df, output_dir / "MONTH_OVER_MONTH_CHANGE.png"
        ),
    }
