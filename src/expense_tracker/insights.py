"""Evidence-based insights and interpretation engine (Phase 11).

Computes category concentration, financial allocation, monthly variability,
transaction frequency vs. outflow relationships, large-transaction influence,
and category persistence from validated Phase 5–7 outputs.

Currency remains unconfirmed; all outputs use neutral monetary labels and
explicitly separate observed data, calculated statistics, and interpretation.

Author: Akash Das
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from expense_tracker.analytics import prepare_debit_expenses
from expense_tracker.config import (
    DEFAULT_INSIGHTS_JSON_PATH,
    DEFAULT_INSIGHTS_MD_PATH,
)

CAPITAL_SAVINGS_CATEGORIES: tuple[str, ...] = (
    "Investment",
    "Account transfer",
    "Savings",
)


class InsightsError(ValueError):
    """Raised when input summaries or transaction data fail insights validation."""


def _validate_non_empty(
    df: pd.DataFrame,
    required_cols: tuple[str, ...],
    label: str,
) -> pd.DataFrame:
    if df is None or df.empty:
        raise InsightsError(f"{label} DataFrame is empty.")
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise InsightsError(
            f"{label} DataFrame is missing required column(s): {', '.join(missing)}"
        )
    return df.copy()


def compute_category_concentration(
    category_summary_df: pd.DataFrame,
    *,
    uncategorized_label: str = "Uncategorized",
) -> dict[str, Any]:
    """Compute top-N concentration, capital/savings allocation, and Uncategorized share."""
    df = _validate_non_empty(
        category_summary_df,
        ("category", "transaction_count", "total_amount", "percentage_share"),
        "Category summary",
    )
    ranked = df.sort_values(
        by=["total_amount", "category"],
        ascending=[False, True],
        kind="mergesort",
    ).reset_index(drop=True)

    total_outflow = round(float(ranked["total_amount"].sum()), 2)
    pct_sum = float(ranked["percentage_share"].sum())

    cap_df = ranked[ranked["category"].isin(CAPITAL_SAVINGS_CATEGORIES)]
    cap_total = round(float(cap_df["total_amount"].sum()), 2)
    cap_pct = round(float(cap_df["percentage_share"].sum()), 2)

    uncat_df = ranked[ranked["category"] == uncategorized_label]
    uncat_count = int(uncat_df["transaction_count"].sum()) if not uncat_df.empty else 0
    uncat_total = round(float(uncat_df["total_amount"].sum()), 2) if not uncat_df.empty else 0.0
    uncat_pct = round(float(uncat_df["percentage_share"].sum()), 2) if not uncat_df.empty else 0.0

    return {
        "total_categories": int(len(ranked)),
        "total_debit_outflows": total_outflow,
        "percentage_sum": round(pct_sum, 4),
        "top_1_category": str(ranked["category"].iloc[0]),
        "top_1_share_pct": round(float(ranked["percentage_share"].iloc[0]), 2),
        "top_3_share_pct": round(float(ranked.head(3)["percentage_share"].sum()), 2),
        "top_5_share_pct": round(float(ranked.head(5)["percentage_share"].sum()), 2),
        "top_10_share_pct": round(float(ranked.head(10)["percentage_share"].sum()), 2),
        "capital_savings_categories": list(CAPITAL_SAVINGS_CATEGORIES),
        "capital_savings_total": cap_total,
        "capital_savings_share_pct": cap_pct,
        "uncategorized_count": uncat_count,
        "uncategorized_total": uncat_total,
        "uncategorized_share_pct": uncat_pct,
    }


def compute_monthly_variability(
    monthly_summary_df: pd.DataFrame,
) -> dict[str, Any]:
    """Compute monthly central tendency, dispersion, and IQR-based high-outflow months."""
    df = _validate_non_empty(
        monthly_summary_df,
        ("year_month", "transaction_count", "total_amount"),
        "Monthly summary",
    ).sort_values("year_month", ascending=True, kind="mergesort").reset_index(drop=True)

    totals = df["total_amount"].astype(float)
    q1 = float(totals.quantile(0.25))
    q3 = float(totals.quantile(0.75))
    iqr = q3 - q1
    upper_fence = q3 + 1.5 * iqr
    std_val = float(totals.std(ddof=1)) if len(df) > 1 else 0.0

    high_months_df = df[totals > upper_fence].sort_values(
        by=["total_amount", "year_month"], ascending=[False, True], kind="mergesort"
    )
    high_months = [
        {"year_month": str(r.year_month), "total_amount": round(float(r.total_amount), 2)}
        for r in high_months_df.itertuples(index=False)
    ]

    highest_row = df.sort_values(
        by=["total_amount", "year_month"], ascending=[False, True], kind="mergesort"
    ).iloc[0]
    lowest_row = df.sort_values(
        by=["total_amount", "year_month"], ascending=[True, True], kind="mergesort"
    ).iloc[0]
    vol_row = df.sort_values(
        by=["transaction_count", "year_month"], ascending=[False, True], kind="mergesort"
    ).iloc[0]

    return {
        "months_analyzed": int(len(df)),
        "first_month": str(df["year_month"].iloc[0]),
        "last_month": str(df["year_month"].iloc[-1]),
        "mean_monthly_outflow": round(float(totals.mean()), 2),
        "median_monthly_outflow": round(float(totals.median()), 2),
        "std_monthly_outflow": round(std_val, 2),
        "q1_monthly_outflow": round(q1, 2),
        "q3_monthly_outflow": round(q3, 2),
        "iqr_monthly_outflow": round(iqr, 2),
        "upper_iqr_fence": round(upper_fence, 2),
        "high_outflow_months_above_fence": high_months,
        "highest_outflow_month": str(highest_row["year_month"]),
        "highest_outflow_amount": round(float(highest_row["total_amount"]), 2),
        "lowest_outflow_month": str(lowest_row["year_month"]),
        "lowest_outflow_amount": round(float(lowest_row["total_amount"]), 2),
        "highest_volume_month": str(vol_row["year_month"]),
        "highest_volume_count": int(vol_row["transaction_count"]),
    }


def compute_frequency_and_large_transactions(
    cleaned_df: pd.DataFrame,
    monthly_summary_df: pd.DataFrame,
    *,
    top_n: int = 5,
    uncategorized_label: str = "Uncategorized",
) -> dict[str, Any]:
    """Analyze monthly transaction-count vs. outflow correlation and top single debits."""
    debits = prepare_debit_expenses(
        cleaned_df, uncategorized_label=uncategorized_label
    )
    mon = _validate_non_empty(
        monthly_summary_df,
        ("year_month", "transaction_count", "total_amount"),
        "Monthly summary",
    )

    corr_all = (
        float(mon["transaction_count"].corr(mon["total_amount"]))
        if len(mon) >= 2 and mon["transaction_count"].std() > 0 and mon["total_amount"].std() > 0
        else None
    )

    peak_month = str(
        mon.sort_values(by=["total_amount", "year_month"], ascending=[False, True]).iloc[0]["year_month"]
    )
    mon_ex_peak = mon[mon["year_month"] != peak_month]
    corr_ex_peak = (
        float(mon_ex_peak["transaction_count"].corr(mon_ex_peak["total_amount"]))
        if len(mon_ex_peak) >= 2
        and mon_ex_peak["transaction_count"].std() > 0
        and mon_ex_peak["total_amount"].std() > 0
        else None
    )

    top_tx = debits.nlargest(top_n, "debit_amount")[
        ["transaction_number", "transaction_date", "category", "debit_amount"]
    ]
    largest_list = [
        {
            "transaction_number": int(r.transaction_number),
            "transaction_date": str(r.transaction_date),
            "category": str(r.category),
            "debit_amount": round(float(r.debit_amount), 2),
        }
        for r in top_tx.itertuples(index=False)
    ]

    return {
        "total_input_rows": int(len(cleaned_df)),
        "total_debit_transactions": int(len(debits)),
        "excluded_credit_transactions": int(len(cleaned_df) - len(debits)),
        "average_outflow_per_debit_tx": round(float(debits["debit_amount"].mean()), 2),
        "median_outflow_per_debit_tx": round(float(debits["debit_amount"].median()), 2),
        "pearson_corr_count_vs_total_all_months": round(corr_all, 4) if corr_all is not None else None,
        "peak_month_excluded_for_sensitivity": peak_month,
        "pearson_corr_count_vs_total_excl_peak": round(corr_ex_peak, 4) if corr_ex_peak is not None else None,
        "largest_debit_transactions": largest_list,
    }


def compute_category_persistence(
    monthly_category_df: pd.DataFrame,
    *,
    total_months: int,
) -> dict[str, Any]:
    """Compute how many months each category is active across the observed horizon."""
    if total_months < 1:
        raise InsightsError("total_months must be at least 1.")
    df = _validate_non_empty(
        monthly_category_df,
        ("year_month", "category", "total_amount"),
        "Monthly category summary",
    )

    grouped = (
        df.groupby("category", as_index=False)
        .agg(active_months=("year_month", "nunique"), total_amount=("total_amount", "sum"))
        .sort_values(
            by=["active_months", "total_amount", "category"],
            ascending=[False, False, True],
            kind="mergesort",
        )
        .reset_index(drop=True)
    )
    grouped["persistence_pct"] = (grouped["active_months"] / float(total_months)) * 100.0

    most_persistent = [
        {
            "category": str(r.category),
            "active_months": int(r.active_months),
            "persistence_pct": round(float(r.persistence_pct), 2),
        }
        for r in grouped.head(5).itertuples(index=False)
    ]
    single_month_cats = sorted(
        grouped.loc[grouped["active_months"] == 1, "category"].astype(str).tolist()
    )

    return {
        "total_months_observed": int(total_months),
        "most_persistent_categories": most_persistent,
        "single_month_categories": single_month_cats,
    }


def generate_insights_summary(
    cleaned_df: pd.DataFrame,
    category_summary_df: pd.DataFrame,
    monthly_summary_df: pd.DataFrame,
    monthly_category_df: pd.DataFrame,
) -> dict[str, Any]:
    """Produce structured, deterministic Phase 11 insights from validated inputs."""
    concentration = compute_category_concentration(category_summary_df)
    variability = compute_monthly_variability(monthly_summary_df)
    frequency = compute_frequency_and_large_transactions(
        cleaned_df, monthly_summary_df
    )
    persistence = compute_category_persistence(
        monthly_category_df, total_months=variability["months_analyzed"]
    )

    return {
        "currency_note": "Currency unconfirmed in source workbook; neutral monetary units used throughout.",
        "observed_and_calculated": {
            "category_concentration": concentration,
            "monthly_variability": variability,
            "frequency_and_large_transactions": frequency,
            "category_persistence": persistence,
        },
        "interpretations": [
            (
                f"High category concentration: the top 3 categories account for {concentration['top_3_share_pct']:.2f}% "
                f"and top 5 account for {concentration['top_5_share_pct']:.2f}% of total categorized debit outflows "
                f"({concentration['total_debit_outflows']:,.2f})."
            ),
            (
                f"Capital and savings outflows are distinct from consumption: Investment, Account transfer, and Savings "
                f"represent {concentration['capital_savings_total']:,.2f} ({concentration['capital_savings_share_pct']:.2f}%). "
                "Treating all debit outflows as discretionary spending would overstate consumption."
            ),
            (
                f"Monthly outflows are right-skewed: mean monthly outflow ({variability['mean_monthly_outflow']:,.2f}) "
                f"exceeds median ({variability['median_monthly_outflow']:,.2f}) with sample std dev "
                f"{variability['std_monthly_outflow']:,.2f}, influenced by episodic large debits such as "
                f"{variability['highest_outflow_month']} ({variability['highest_outflow_amount']:,.2f})."
            ),
            (
                "Transaction frequency does not linearly determine total monthly outflow: Pearson r is "
                f"{frequency['pearson_corr_count_vs_total_all_months']} across all months and "
                f"{frequency['pearson_corr_count_vs_total_excl_peak']} excluding {frequency['peak_month_excluded_for_sensitivity']}; "
                "correlation does not imply causation."
            ),
        ],
        "limitations": [
            "Currency is unconfirmed in source workbook metadata; no currency symbols or conversions are applied.",
            "Source data is anonymized retail bank transaction data and may not represent an individual's complete financial position.",
            "Optional fields (transaction_type: 61, category: 24, location_city: 672, location_country: 686) contain missing values retained as NaN.",
            "Phase 5 evidence-based date recovery relied on verified source row order matching transaction_number 1-6567.",
            "No causal claims or personal financial advice are made from these descriptive statistics.",
        ],
    }


def render_insights_markdown(insights: dict[str, Any]) -> str:
    """Render the complete 12-section Phase 11 Insights & Interpretation report."""
    obs = insights["observed_and_calculated"]
    conc = obs["category_concentration"]
    var = obs["monthly_variability"]
    freq = obs["frequency_and_large_transactions"]
    pers = obs["category_persistence"]

    lines = [
        "# Insights & Interpretation Report",
        "",
        "**Project:** Personal Expense Tracker with Data Visualization  ",
        "**Author:** Akash Das  ",
        "**Monetary Basis:** Categorized Debit Outflows (Currency Unconfirmed — Neutral Units)",
        "",
        "## 1. Executive Summary",
        "",
        f"Across `{freq['total_input_rows']:,}` cleaned bank transactions (`{freq['total_debit_transactions']:,}` debits analyzed; "
        f"`{freq['excluded_credit_transactions']:,}` credits excluded) spanning `{var['first_month']}` to `{var['last_month']}` (`{var['months_analyzed']}` months), "
        f"categorized debit outflows total **`{conc['total_debit_outflows']:,.2f}`**. Nearly half (**{conc['capital_savings_share_pct']:.2f}%**) reflects capital/savings movements rather than ordinary consumption.",
        "",
        "## 2. Dataset & Analysis Scope",
        "",
        f"- **Total Cleaned Records:** `{freq['total_input_rows']:,}` (`{freq['total_debit_transactions']:,}` debits, `{freq['excluded_credit_transactions']:,}` credits excluded)",
        f"- **Date Coverage:** `{var['first_month']}` to `{var['last_month']}` (`{var['months_analyzed']}` consecutive calendar months)",
        f"- **Categories:** `{conc['total_categories']}` debit reporting groups (including `{conc['uncategorized_count']}` `Uncategorized` rows totaling `{conc['uncategorized_total']:,.2f}`)",
        "",
        "## 3. Category Concentration Findings (Observed & Calculated)",
        "",
        f"- **Top Category:** `{conc['top_1_category']}` (`{conc['top_1_share_pct']:.2f}%`)",
        f"- **Top 3 Share:** `{conc['top_3_share_pct']:.2f}%` | **Top 5 Share:** `{conc['top_5_share_pct']:.2f}%` | **Top 10 Share:** `{conc['top_10_share_pct']:.2f}%`",
        f"- **Uncategorized Contribution:** `{conc['uncategorized_count']}` transactions, `{conc['uncategorized_total']:,.2f}` (`{conc['uncategorized_share_pct']:.2f}%`)",
        "- **Interpretation:** A small subset of categories dominates total debit volume, but high concentration reflects large financial transfers rather than everyday retail purchases.",
        "",
        "## 4. Financial Allocation Observations",
        "",
        f"- **Investment, Account transfer, and Savings Combined:** `{conc['capital_savings_total']:,.2f}` (**{conc['capital_savings_share_pct']:.2f}%**)",
        "- **Interpretation:** These outflows represent wealth allocation, account transfers, and automated savings sweeps (`SAVE THE CHANGE`, `TRADING212UK`, etc.) alongside recurring commitments (`Mortgage`, `Bills`) and everyday categories (`Cash`, `Amazon`, `Groceries`).",
        "",
        "## 5. Monthly Trend Findings",
        "",
        f"- **Mean Monthly Outflow:** `{var['mean_monthly_outflow']:,.2f}` | **Median:** `{var['median_monthly_outflow']:,.2f}` | **Std Dev:** `{var['std_monthly_outflow']:,.2f}`",
        f"- **IQR:** `{var['q1_monthly_outflow']:,.2f}` (Q1) to `{var['q3_monthly_outflow']:,.2f}` (Q3); upper IQR fence (`Q3 + 1.5*IQR`) = `{var['upper_iqr_fence']:,.2f}`",
        f"- **Highest-Outflow Month:** `{var['highest_outflow_month']}` (`{var['highest_outflow_amount']:,.2f}`) | **Lowest:** `{var['lowest_outflow_month']}` (`{var['lowest_outflow_amount']:,.2f}`)",
        f"- **Highest Transaction-Volume Month:** `{var['highest_volume_month']}` (`{var['highest_volume_count']}` debit transactions)",
        f"- **Months Above Upper IQR Fence:** `{len(var['high_outflow_months_above_fence'])}` month(s) — "
        + ", ".join(f"`{m['year_month']}` ({m['total_amount']:,.2f})" for m in var["high_outflow_months_above_fence"]),
        "",
        "## 6. Transaction Frequency & Amount Analysis",
        "",
        f"- **Average Outflow / Debit Transaction:** `{freq['average_outflow_per_debit_tx']:,.2f}` | **Median:** `{freq['median_outflow_per_debit_tx']:,.2f}`",
        f"- **Monthly Count vs. Total Outflow Correlation (Pearson r):** `{freq['pearson_corr_count_vs_total_all_months']}` (all months); `{freq['pearson_corr_count_vs_total_excl_peak']}` (excluding `{freq['peak_month_excluded_for_sensitivity']}`). Correlation does not imply causation.",
        "- **Largest Individual Debit Transactions:**",
    ]
    for tx in freq["largest_debit_transactions"]:
        lines.append(
            f"  - `Tx#{tx['transaction_number']}` ({tx['transaction_date']}, `{tx['category']}`): `{tx['debit_amount']:,.2f}`"
        )

    lines.extend(["", "## 7. Category-Level Monthly Patterns", "", "- **Most Persistent Categories (Active Months):**"])
    for p in pers["most_persistent_categories"]:
        lines.append(
            f"  - `{p['category']}`: `{p['active_months']}/{pers['total_months_observed']}` months (`{p['persistence_pct']:.1f}%`)"
        )
    lines.append(
        "- **Single-Month Categories:** "
        + (", ".join(f"`{c}`" for c in pers["single_month_categories"]) or "None")
    )

    lines.extend(
        [
            "",
            "## 8. Data-Quality Considerations",
            "",
            "- Missing `transaction_type` (`61` interest rows), `category` (`24`), `location_city` (`672`), and `location_country` (`686`) are retained as `NaN` without fabrication.",
            "- Phase 5 recovered `2,621` Excel-swapped dates using unambiguous `DD/MM/YYYY` anchors in the verified `transaction_number` `1–6567` sequence.",
            "",
            "## 9. Interpretation & Practical Implications",
            "",
        ]
    )
    for item in insights["interpretations"]:
        lines.append(f"- {item}")

    lines.extend(["", "## 10. Limitations", ""])
    for lim in insights["limitations"]:
        lines.append(f"- {lim}")

    lines.extend(
        [
            "",
            "## 11. Reproducibility Instructions",
            "",
            "1. Activate `.venv` and run `python main.py` from the repository root to regenerate `outputs/summaries/insights_summary.json` and `reports/INSIGHTS_REPORT.md`.",
            "2. Run `pytest -v` to verify all automated tests.",
            "",
            "## 12. References & Dataset Attribution",
            "",
            "- **Author:** Akash Das",
            "- **Dataset:** MoneyData – Bank Transactions Dataset (Robert Laramee, DOI: `10.17632/dnxtg6n4rv.1`, CC BY 4.0, https://data.mendeley.com/datasets/dnxtg6n4rv/1)",
            "- **Publication:** Firat et al., *MoneyVis: Open Bank Transaction Data for Visualization and Beyond*, EuroVis Short Papers 2023, `https://doi.org/10.2312/evs.20231052`.",
        ]
    )
    return "\n".join(lines) + "\n"


def save_insights_outputs(
    insights: dict[str, Any],
    *,
    json_path: Path = DEFAULT_INSIGHTS_JSON_PATH,
    md_path: Path = DEFAULT_INSIGHTS_MD_PATH,
) -> dict[str, Path]:
    """Persist Phase 11 insights JSON and Markdown report deterministically."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)

    json_path.write_text(json.dumps(insights, indent=2), encoding="utf-8")
    md_path.write_text(render_insights_markdown(insights), encoding="utf-8")
    return {"json": json_path, "markdown": md_path}
