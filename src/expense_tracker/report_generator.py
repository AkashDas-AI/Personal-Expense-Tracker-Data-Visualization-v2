"""Financial report and summary generation module (Markdown and PDF).

This module implements Phase 9 (Report Generation). It consumes validated
outputs from Phases 5–8 without re-running or altering analytical
calculations, enforces neutral monetary labels (currency unconfirmed), and
produces portable Markdown and multi-page PDF reports.

Author: Akash Das
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import textwrap
from typing import Any

import matplotlib

matplotlib.use("Agg")

from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import pandas as pd

from expense_tracker.config import (
    CHART_FILENAMES,
    DEFAULT_CATEGORY_REPORT_JSON_PATH,
    DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
    DEFAULT_CLEANING_AUDIT_JSON_PATH,
    DEFAULT_FINAL_REPORT_MD_PATH,
    DEFAULT_FINAL_REPORT_PDF_PATH,
    DEFAULT_MONTHLY_REPORT_JSON_PATH,
    DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
    OUTPUTS_CHARTS_DIR,
)

DATASET_TITLE = "MoneyData – Bank Transactions Dataset"
DATASET_CONTRIBUTOR = "Robert Laramee"
DATASET_DOI = "10.17632/dnxtg6n4rv.1"
DATASET_URL = "https://data.mendeley.com/datasets/dnxtg6n4rv/1"
DATASET_LICENSE = "Creative Commons Attribution 4.0 International (CC BY 4.0)"
PROJECT_TITLE = "Personal Expense Tracker with Data Visualization"
PROJECT_AUTHOR = "Akash Das"


class ReportGenerationError(ValueError):
    """Raised when required report inputs or chart assets are missing or invalid."""


def _require_file(path: Path, label: str) -> Path:
    if not path.exists() or not path.is_file():
        raise ReportGenerationError(f"Required {label} not found: {path}")
    return path


def load_report_inputs(
    *,
    category_csv_path: Path = DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
    category_json_path: Path = DEFAULT_CATEGORY_REPORT_JSON_PATH,
    monthly_csv_path: Path = DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
    monthly_json_path: Path = DEFAULT_MONTHLY_REPORT_JSON_PATH,
    cleaning_audit_json_path: Path = DEFAULT_CLEANING_AUDIT_JSON_PATH,
    charts_dir: Path = OUTPUTS_CHARTS_DIR,
) -> dict[str, Any]:
    """Validate and load all Phase 5–8 outputs required for report generation."""
    _require_file(category_csv_path, "category summary CSV")
    _require_file(category_json_path, "category analysis JSON")
    _require_file(monthly_csv_path, "monthly summary CSV")
    _require_file(monthly_json_path, "monthly trend JSON")
    _require_file(cleaning_audit_json_path, "cleaning audit JSON")

    chart_paths: dict[str, Path] = {}
    for filename in CHART_FILENAMES:
        chart_path = charts_dir / filename
        _require_file(chart_path, f"chart image ({filename})")
        chart_paths[filename] = chart_path

    category_df = pd.read_csv(category_csv_path)
    monthly_df = pd.read_csv(monthly_csv_path)
    if category_df.empty or monthly_df.empty:
        raise ReportGenerationError("Summary CSV inputs must not be empty.")

    category_report = json.loads(category_json_path.read_text(encoding="utf-8"))
    monthly_report = json.loads(monthly_json_path.read_text(encoding="utf-8"))
    cleaning_audit = json.loads(cleaning_audit_json_path.read_text(encoding="utf-8"))

    return {
        "category_df": category_df,
        "monthly_df": monthly_df,
        "category_meta": category_report["metadata"],
        "monthly_meta": monthly_report["metadata"],
        "cleaning_audit": cleaning_audit,
        "chart_paths": chart_paths,
    }


def build_report_context(
    inputs: dict[str, Any],
    *,
    markdown_output_path: Path = DEFAULT_FINAL_REPORT_MD_PATH,
) -> dict[str, Any]:
    """Prepare structured, deterministic report context from loaded inputs."""
    cat_df: pd.DataFrame = inputs["category_df"]
    mon_df: pd.DataFrame = inputs["monthly_df"]
    cat_meta: dict[str, Any] = inputs["category_meta"]
    mon_meta: dict[str, Any] = inputs["monthly_meta"]
    cleaning: dict[str, Any] = inputs["cleaning_audit"]
    chart_paths: dict[str, Path] = inputs["chart_paths"]

    md_dir = markdown_output_path.parent.resolve()
    chart_rel_paths = {
        name: os.path.relpath(path.resolve(), start=md_dir).replace("\\", "/")
        for name, path in chart_paths.items()
    }

    uncat_rows = cat_df[cat_df["category"] == cat_meta["uncategorized_label"]]
    uncat_total = (
        round(float(uncat_rows["total_amount"].iloc[0]), 2)
        if not uncat_rows.empty
        else 0.0
    )

    transfer_cats = ["Investment", "Account transfer", "Savings"]
    transfer_df = cat_df[cat_df["category"].isin(transfer_cats)]
    transfer_total = round(float(transfer_df["total_amount"].sum()), 2)
    transfer_pct = round(float(transfer_df["percentage_share"].sum()), 2)

    return {
        "project_title": PROJECT_TITLE,
        "project_author": PROJECT_AUTHOR,
        "dataset": {
            "title": DATASET_TITLE,
            "contributor": DATASET_CONTRIBUTOR,
            "doi": DATASET_DOI,
            "url": DATASET_URL,
            "license": DATASET_LICENSE,
        },
        "cleaning": cleaning,
        "category_meta": cat_meta,
        "monthly_meta": mon_meta,
        "top_10_categories": cat_df.head(10).to_dict(orient="records"),
        "uncategorized_total": uncat_total,
        "transfer_total": transfer_total,
        "transfer_pct": transfer_pct,
        "top_5_months": mon_df.sort_values(
            by=["total_amount", "year_month"], ascending=[False, True]
        )
        .head(5)
        .to_dict(orient="records"),
        "chart_paths": chart_paths,
        "chart_rel_paths": chart_rel_paths,
    }


def render_markdown_report(context: dict[str, Any]) -> str:
    """Render the complete 12-section Markdown financial analysis report."""
    ds = context["dataset"]
    cl = context["cleaning"]
    cm = context["category_meta"]
    mm = context["monthly_meta"]
    dates = cl["date_classifications"]
    rels = context["chart_rel_paths"]

    lines = [
        f"# {context['project_title']} — Analytical Report",
        "",
        f"**Author:** {context['project_author']}  ",
        f"**Dataset:** {ds['title']} (`DOI: {ds['doi']}`)  ",
        "**Monetary Basis:** Categorized Debit Outflows (Currency Unconfirmed — Neutral Units)",
        "",
        "---",
        "",
        "## 1. Project Overview & Attribution",
        "",
        f"This report presents the end-to-end financial transaction analysis for **{context['project_title']}**, authored by **{context['project_author']}**. "
        "It synthesizes validated outputs from data cleaning (Phase 5), category-wise debit analysis (Phase 6), monthly trend analysis (Phase 7), and static visualizations (Phase 8).",
        "",
        "## 2. Dataset Source, Contributor & License",
        "",
        f"- **Dataset Name:** {ds['title']}",
        f"- **Contributor:** {ds['contributor']}",
        f"- **Source URL:** {ds['url']}",
        f"- **DOI:** `{ds['doi']}`",
        f"- **Dataset License:** {ds['license']}",
        "",
        "## 3. Dataset Overview & Transaction Coverage",
        "",
        f"- **Total Transaction Records:** `{cl['input_rows']:,}`",
        f"- **Categorized Debit Transactions Analyzed:** `{cm['total_debit_transactions']:,}`",
        f"- **Excluded Non-Debit Transactions (Credits):** `{cm['excluded_non_debit_transactions']:,}`",
        f"- **Calendar Period Covered:** `{mm['first_month']}` to `{mm['last_month']}` (`{mm['months_analyzed']}` consecutive months)",
        f"- **Distinct Debit Reporting Categories:** `{cm['total_categories']}` (including `{cm['uncategorized_label']}`)",
        f"- **Total Categorized Debit Outflows:** `{cm['overall_debit_total']:,.2f}` *(currency unconfirmed)*",
        "",
        "## 4. Data Cleaning Methodology & Date-Correction Findings",
        "",
        "- **Evidence-Based Date Normalization:** The raw workbook contained mixed `DD/MM/YYYY` strings and Excel-parsed timestamps. "
        "Using unambiguous `DD/MM/YYYY` anchor dates in the transaction sequence, each timestamp was evaluated against neighboring anchors rather than blindly swapped:",
        f"  - `valid_as_is`: **{dates['valid_as_is']:,}**",
        f"  - `corrected_with_evidence`: **{dates['corrected_with_evidence']:,}** (e.g., Transaction `44`: `2022-12-07 00:00:00` → `2022-07-12`)",
        f"  - `ambiguous_unresolved`: **{dates['ambiguous_unresolved']}** | `invalid_or_missing`: **{dates['invalid_or_missing']}**",
        "- **Missing Values & Text Standardization:** Optional missing fields (`transaction_type`: 61, `category`: 24, `location_city`: 672, `location_country`: 686) were retained as `NaN` without fabrication. "
        "Whitespace was trimmed (`category`: 30 → 29) and exact case-variant city names were standardized (`location_city`: 58 → 54).",
        "",
        "## 5. Category-wise Debit Outflow Analysis",
        "",
        f"Across `{cm['total_debit_transactions']:,}` debit transactions, categorized debit outflows total **`{cm['overall_debit_total']:,.2f}`** (`reconciliation_diff = {cm['reconciliation_diff']:.6f}`). "
        f"The `{cm['uncategorized_transactions']}` debit transactions with missing source categories are preserved under **`{cm['uncategorized_label']}`** (`{context['uncategorized_total']:,.2f}`).",
        "",
        "| Rank | Category | Count | Total Amount | Average | Share (%) |",
        "| ---: | :--- | ---: | ---: | ---: | ---: |",
    ]

    for row in context["top_10_categories"]:
        lines.append(
            f"| {int(row['rank'])} | {row['category']} | {int(row['transaction_count']):,} | "
            f"{row['total_amount']:,.2f} | {row['average_amount']:,.2f} | {row['percentage_share']:.2f}% |"
        )

    lines.extend(
        [
            "",
            "## 6. Monthly Debit Outflow Trends",
            "",
            f"- **Average Monthly Debit Outflow:** `{mm['average_monthly_outflow']:,.2f}`",
            f"- **Highest-Outflow Month:** `{mm['highest_outflow_month']}` (`{mm['highest_outflow_amount']:,.2f}`)",
            f"- **Lowest-Outflow Month:** `{mm['lowest_outflow_month']}` (`{mm['lowest_outflow_amount']:,.2f}`)",
            f"- **Highest Transaction-Volume Month:** `{mm['highest_volume_month']}` (`{mm['highest_volume_count']}` debit transactions)",
            f"- **Monthly & Category Reconciliation Diffs:** `{mm['reconciliation_diff']:.6f}` / `{mm['category_reconciliation_diff']:.6f}`",
            "",
            "| Month | Count | Total Amount | Average | MoM Change |",
            "| :--- | ---: | ---: | ---: | ---: |",
        ]
    )

    for row in context["top_5_months"]:
        mom = row.get("mom_change")
        mom_str = f"{mom:,.2f}" if pd.notna(mom) else "N/A"
        lines.append(
            f"| {row['year_month']} | {int(row['transaction_count'])} | "
            f"{row['total_amount']:,.2f} | {row['average_amount']:,.2f} | {mom_str} |"
        )

    lines.extend(["", "## 7. Visual Analysis (Phase 8 Charts)", ""])
    chart_titles = {
        "CATEGORY_EXPENSE_BAR.png": "Categorized Debit Outflows by Category",
        "CATEGORY_DISTRIBUTION.png": "Percentage Share of Categorized Debit Outflows",
        "TOP_FIVE_CATEGORIES.png": "Top 5 Categories by Categorized Debit Outflows",
        "MONTHLY_EXPENSE_TREND.png": "Monthly Categorized Debit Outflow Trend",
        "MONTHLY_TRANSACTION_VOLUME.png": "Monthly Debit Transaction Volume",
        "MONTHLY_CATEGORY_TREND.png": "Monthly Debit Outflow Trends (Top 5 + Other Categories)",
        "MONTH_OVER_MONTH_CHANGE.png": "Month-over-Month Absolute Change",
    }
    for filename in CHART_FILENAMES:
        title = chart_titles.get(filename, filename)
        lines.append(f"### {title}")
        lines.append(f"![{title}]({rels[filename]})")
        lines.append("")

    lines.extend(
        [
            "## 8. Key Findings & Interpretation",
            "",
            f"- **Capital & Savings Transfers Dominate Top Outflows:** Together, `Investment`, `Account transfer`, and `Savings` account for **`{context['transfer_total']:,.2f}`** (**{context['transfer_pct']:.2f}%**) of all categorized debit outflows. These reflect wealth/savings movements rather than ordinary consumption spending.",
            f"- **Single-Month Spike:** March `2020-03` (`{mm['highest_outflow_amount']:,.2f}`) is driven primarily by a single `Account transfer` debit of `84,000.00` alongside `Investment` outflows.",
            "- **Recurring Household & Consumption Categories:** `Mortgage`, `Bills`, `Cash`, `Services`, `Amazon`, `Travel`, and `Groceries` represent recurring financial commitments and everyday outflows.",
            "",
            "## 9. Data Limitations & Responsible Interpretation",
            "",
            "- **Unconfirmed Currency:** The source workbook contains no explicit currency column or cell currency format; all monetary values use neutral labels.",
            "- **Anonymized Retail Bank Scope:** This dataset represents anonymized bank account transactions and may not reflect an individual's complete financial picture across all accounts or cash holdings.",
            "- **Debit Outflows vs. Consumption:** Not every debit transaction is discretionary spending; transfers, investments, and savings sweeps are included as categorized debit outflows.",
            "- **Date-Cleaning Boundary:** Evidence-based date recovery relied on the verified source row order matching `transaction_number` `1–6567`.",
            "",
            "## 10. Reproducibility & Project Structure",
            "",
            "1. Activate the project-local virtual environment (`.venv`).",
            "2. Run `python main.py` from the repository root to regenerate cleaned CSVs, Phase 6–7 summaries (`outputs/summaries/`), Phase 8 PNGs (`outputs/charts/`), and Phase 9 reports (`reports/`).",
            "3. Run `pytest -v` to verify all automated tests.",
            "",
            "## 11. References & Attribution",
            "",
            f"- **Author:** {context['project_author']}",
            f"- **Dataset:** {ds['title']} ({ds['contributor']}, DOI: `{ds['doi']}`, {ds['license']})",
            "- **Publication:** Elif E. Firat, Dharmateja Vytia, Navya Vasudeva, Zhuoqun Jiang, Robert S. Laramee, *MoneyVis: Open Bank Transaction Data for Visualization and Beyond*, EuroVis Short Papers 2023, `https://doi.org/10.2312/evs.20231052`.",
        ]
    )
    return "\n".join(lines) + "\n"


def _draw_text_page(
    pdf: PdfPages,
    title: str,
    paragraphs: list[str],
    *,
    footer: str,
) -> None:
    """Render a clean US-Letter text page into an open ``PdfPages`` object."""
    fig = plt.figure(figsize=(8.5, 11.0))
    ax = fig.add_axes([0.07, 0.06, 0.86, 0.88])
    ax.axis("off")

    y = 0.98
    ax.text(0.0, y, title, fontsize=15, fontweight="bold", va="top", color="#1A202C")
    y -= 0.045

    for para in paragraphs:
        if para == "":
            y -= 0.015
            continue
        is_heading = para.startswith("## ")
        text = para[3:] if is_heading else para
        fontsize = 11.5 if is_heading else 9.5
        fontweight = "bold" if is_heading else "normal"
        color = "#2B6CB0" if is_heading else "#2D3748"
        wrapped = textwrap.wrap(text, width=92 if not is_heading else 75)
        for line in wrapped:
            ax.text(0.0, y, line, fontsize=fontsize, fontweight=fontweight, va="top", color=color)
            y -= 0.022 if not is_heading else 0.028
        if is_heading:
            y -= 0.005

    fig.text(0.07, 0.025, footer, fontsize=8, color="#718096")
    pdf.savefig(fig)
    plt.close(fig)


def generate_pdf_report(context: dict[str, Any], pdf_path: Path) -> Path:
    """Render a portable multi-page PDF report with embedded Phase 8 charts."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    ds = context["dataset"]
    cl = context["cleaning"]
    cm = context["category_meta"]
    mm = context["monthly_meta"]
    dates = cl["date_classifications"]

    footer_base = f"{PROJECT_TITLE} | Author: {PROJECT_AUTHOR} | Currency Unconfirmed (Neutral Units)"

    with PdfPages(pdf_path) as pdf:
        # Page 1: Title & Overview
        page1 = [
            f"Author: {PROJECT_AUTHOR}",
            f"Dataset: {ds['title']} (DOI: {ds['doi']}, {ds['license']})",
            f"Contributor: {ds['contributor']} | Source: {ds['url']}",
            "",
            "## 1. Executive & Dataset Overview",
            f"Total Records: {cl['input_rows']:,} | Debit Transactions: {cm['total_debit_transactions']:,} | Excluded Credits: {cm['excluded_non_debit_transactions']:,}",
            f"Coverage: {mm['first_month']} to {mm['last_month']} ({mm['months_analyzed']} consecutive months)",
            f"Total Categorized Debit Outflows: {cm['overall_debit_total']:,.2f} (currency unconfirmed)",
            f"Average Monthly Debit Outflow: {mm['average_monthly_outflow']:,.2f}",
            f"Highest-Outflow Month: {mm['highest_outflow_month']} ({mm['highest_outflow_amount']:,.2f}) | Lowest: {mm['lowest_outflow_month']} ({mm['lowest_outflow_amount']:,.2f})",
            f"Highest Volume Month: {mm['highest_volume_month']} ({mm['highest_volume_count']} transactions)",
            "",
            "## 2. Data Cleaning & Date-Correction Summary",
            f"Dates valid_as_is: {dates['valid_as_is']:,} | corrected_with_evidence: {dates['corrected_with_evidence']:,} | unresolved: {dates['ambiguous_unresolved']}",
            "Optional missing fields (transaction_type: 61, category: 24, location_city: 672, location_country: 686) were retained as NaN without fabrication. Whitespace was trimmed (category 30->29) and case-variant cities normalized (58->54).",
            "",
            "## 3. Top 10 Categorized Debit Outflows",
        ]
        for row in context["top_10_categories"]:
            page1.append(
                f"#{int(row['rank'])} {row['category']}: {row['total_amount']:,.2f} "
                f"({row['percentage_share']:.2f}%, {int(row['transaction_count']):,} tx, avg {row['average_amount']:,.2f})"
            )
        page1.append(
            f"Uncategorized group: {cm['uncategorized_transactions']} debit rows totaling {context['uncategorized_total']:,.2f}."
        )
        _draw_text_page(
            pdf,
            f"{PROJECT_TITLE} — Analytical Report",
            page1,
            footer=f"{footer_base} | Page 1",
        )

        # Page 2: Interpretation, Limitations & Reproducibility
        page2 = [
            "## 4. Key Findings & Responsible Interpretation",
            f"Capital and savings categories (Investment, Account transfer, Savings) represent {context['transfer_total']:,.2f} ({context['transfer_pct']:.2f}%) of total debit outflows. They reflect capital/savings movements rather than ordinary consumption spending.",
            f"March 2020 ({mm['highest_outflow_month']}) reached {mm['highest_outflow_amount']:,.2f}, driven primarily by a single Account transfer of 84,000.00.",
            "",
            "## 5. Data Limitations",
            "- Currency is not explicitly confirmed in source workbook metadata; neutral monetary labels are used.",
            "- Anonymized retail bank transactions may not represent an individual's complete financial picture.",
            "- Date-correction evidence relies on verified source row order matching transaction_number 1-6567.",
            "",
            "## 6. Reproducibility & Attribution",
            "Run 'python main.py' inside .venv to regenerate cleaned CSVs, Phase 6-7 summaries, Phase 8 PNG charts, and Phase 9 reports. Run 'pytest -v' to execute all automated tests.",
            "MoneyVis Citation: Firat et al., EuroVis Short Papers 2023, https://doi.org/10.2312/evs.20231052.",
        ]
        _draw_text_page(
            pdf,
            "Interpretation, Limitations & Reproducibility",
            page2,
            footer=f"{footer_base} | Page 2",
        )

        # Chart pages: embed all 7 Phase 8 PNGs cleanly (1 per page for full legibility)
        for idx, filename in enumerate(CHART_FILENAMES, start=3):
            img = mpimg.imread(context["chart_paths"][filename])
            fig = plt.figure(figsize=(8.5, 11.0))
            ax = fig.add_axes([0.05, 0.12, 0.90, 0.78])
            ax.imshow(img)
            ax.axis("off")
            fig.text(
                0.5,
                0.93,
                f"Appendix Chart: {filename}",
                ha="center",
                fontsize=12,
                fontweight="bold",
                color="#1A202C",
            )
            fig.text(0.05, 0.04, f"{footer_base} | Page {idx}", fontsize=8, color="#718096")
            pdf.savefig(fig)
            plt.close(fig)

    return pdf_path


def generate_reports(
    *,
    category_csv_path: Path = DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
    category_json_path: Path = DEFAULT_CATEGORY_REPORT_JSON_PATH,
    monthly_csv_path: Path = DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
    monthly_json_path: Path = DEFAULT_MONTHLY_REPORT_JSON_PATH,
    cleaning_audit_json_path: Path = DEFAULT_CLEANING_AUDIT_JSON_PATH,
    charts_dir: Path = OUTPUTS_CHARTS_DIR,
    markdown_path: Path = DEFAULT_FINAL_REPORT_MD_PATH,
    pdf_path: Path = DEFAULT_FINAL_REPORT_PDF_PATH,
) -> dict[str, Path]:
    """Validate inputs and generate portable Markdown and PDF analytical reports."""
    inputs = load_report_inputs(
        category_csv_path=category_csv_path,
        category_json_path=category_json_path,
        monthly_csv_path=monthly_csv_path,
        monthly_json_path=monthly_json_path,
        cleaning_audit_json_path=cleaning_audit_json_path,
        charts_dir=charts_dir,
    )
    context = build_report_context(inputs, markdown_output_path=markdown_path)

    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    md_text = render_markdown_report(context)
    markdown_path.write_text(md_text, encoding="utf-8")

    generate_pdf_report(context, pdf_path)

    if not markdown_path.exists() or markdown_path.stat().st_size == 0:
        raise ReportGenerationError(f"Generated Markdown report is empty: {markdown_path}")
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise ReportGenerationError(f"Generated PDF report is empty: {pdf_path}")

    return {"markdown": markdown_path, "pdf": pdf_path}
