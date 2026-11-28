"""Command-line entry point for the Personal Expense Tracker.

Author: Akash Das
"""

from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from expense_tracker.analytics import (  # noqa: E402
    calculate_category_summary,
    calculate_monthly_trend_summary,
    save_category_analysis_outputs,
    save_monthly_analysis_outputs,
)
from expense_tracker.config import (  # noqa: E402
    DEFAULT_CATEGORY_SUMMARY_CSV_PATH,
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
    DEFAULT_PROCESSED_CSV_PATH,
    OUTPUTS_CHARTS_DIR,
)
from expense_tracker.data_cleaning import (  # noqa: E402
    clean_transactions,
    save_cleaned_outputs,
)
from expense_tracker.data_loader import DataLoadError, load_transactions  # noqa: E402
from expense_tracker.insights import (  # noqa: E402
    generate_insights_summary,
    save_insights_outputs,
)
from expense_tracker.report_generator import (  # noqa: E402
    ReportGenerationError,
    generate_reports,
)
from expense_tracker.visualization import (  # noqa: E402
    VisualizationError,
    generate_all_charts,
)


def main() -> int:
    """Load, clean, analyze, visualize, and generate analytical reports."""
    try:
        raw_df = load_transactions(DEFAULT_PROCESSED_CSV_PATH)
    except DataLoadError as exc:
        print(f"Error loading transactions: {exc}", file=sys.stderr)
        return 1

    cleaned_df, report = clean_transactions(
        raw_df,
        source_label=str(DEFAULT_PROCESSED_CSV_PATH),
    )
    save_cleaned_outputs(cleaned_df, report)

    category_summary, category_meta = calculate_category_summary(cleaned_df)
    save_category_analysis_outputs(category_summary, category_meta)

    monthly_summary, monthly_cat_summary, monthly_meta = calculate_monthly_trend_summary(
        cleaned_df
    )
    save_monthly_analysis_outputs(monthly_summary, monthly_cat_summary, monthly_meta)

    try:
        chart_paths = generate_all_charts(
            category_summary,
            monthly_summary,
            monthly_cat_summary,
            output_dir=OUTPUTS_CHARTS_DIR,
        )
    except VisualizationError as exc:
        print(f"Error generating charts: {exc}", file=sys.stderr)
        return 1

    try:
        report_paths = generate_reports()
    except ReportGenerationError as exc:
        print(f"Error generating reports: {exc}", file=sys.stderr)
        return 1

    insights = generate_insights_summary(
        cleaned_df,
        category_summary,
        monthly_summary,
        monthly_cat_summary,
    )
    insights_paths = save_insights_outputs(insights)

    print(
        f"Loaded {len(raw_df)} and cleaned {len(cleaned_df)} transactions "
        f"(dates corrected: {len(report.date_corrections)}, "
        f"unresolved: {len(report.unresolved_dates)}) -> {DEFAULT_CLEANED_CSV_PATH}."
    )
    print(
        f"Category analysis: {category_meta['total_debit_transactions']} debit "
        f"transactions across {category_meta['total_categories']} categories "
        f"(total: {category_meta['overall_debit_total']:.2f}, currency unconfirmed) "
        f"-> {DEFAULT_CATEGORY_SUMMARY_CSV_PATH}."
    )
    print(
        f"Monthly analysis: {monthly_meta['months_analyzed']} months "
        f"({monthly_meta['first_month']} to {monthly_meta['last_month']}, "
        f"total: {monthly_meta['overall_debit_total']:.2f}, currency unconfirmed) "
        f"-> {DEFAULT_MONTHLY_SUMMARY_CSV_PATH}."
    )
    print(
        f"Generated {len(chart_paths)} PNG charts -> {OUTPUTS_CHARTS_DIR}."
    )
    print(
        f"Generated reports -> {report_paths['markdown']} & {report_paths['pdf']}."
    )
    print(
        f"Generated insights -> {insights_paths['markdown']} & {insights_paths['json']}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
