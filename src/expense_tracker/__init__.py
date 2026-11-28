"""Personal Expense Tracker core package.

Author: Akash Das
"""

from expense_tracker.analytics import (
    AnalyticsError,
    calculate_category_expenses,
    calculate_category_percentages,
    calculate_category_summary,
    calculate_monthly_category_expenses,
    calculate_monthly_expenses,
    calculate_monthly_trend_summary,
    get_top_expense_categories,
    prepare_debit_expenses,
    save_category_analysis_outputs,
    save_monthly_analysis_outputs,
)
from expense_tracker.data_cleaning import (
    CleaningAuditReport,
    clean_transaction_dates,
    clean_transactions,
    save_cleaned_outputs,
    standardize_text_fields,
    verify_financial_integrity,
)
from expense_tracker.data_loader import (
    DataFileNotFoundError,
    DataLoadError,
    load_transactions,
    validate_transaction_schema,
)
from expense_tracker.report_generator import (
    ReportGenerationError,
    build_report_context,
    generate_pdf_report,
    generate_reports,
    load_report_inputs,
    render_markdown_report,
)
from expense_tracker.visualization import (
    VisualizationError,
    generate_all_charts,
    plot_category_distribution,
    plot_category_expense_bar,
    plot_month_over_month_change,
    plot_monthly_category_trend,
    plot_monthly_expense_trend,
    plot_monthly_transaction_volume,
    plot_top_five_categories,
    prepare_monthly_category_pivot,
)

__all__ = [
    "AnalyticsError",
    "CleaningAuditReport",
    "DataFileNotFoundError",
    "DataLoadError",
    "ReportGenerationError",
    "VisualizationError",
    "build_report_context",
    "calculate_category_expenses",
    "calculate_category_percentages",
    "calculate_category_summary",
    "calculate_monthly_category_expenses",
    "calculate_monthly_expenses",
    "calculate_monthly_trend_summary",
    "clean_transaction_dates",
    "clean_transactions",
    "generate_all_charts",
    "generate_pdf_report",
    "generate_reports",
    "get_top_expense_categories",
    "load_report_inputs",
    "load_transactions",
    "plot_category_distribution",
    "plot_category_expense_bar",
    "plot_month_over_month_change",
    "plot_monthly_category_trend",
    "plot_monthly_expense_trend",
    "plot_monthly_transaction_volume",
    "plot_top_five_categories",
    "prepare_debit_expenses",
    "prepare_monthly_category_pivot",
    "render_markdown_report",
    "save_category_analysis_outputs",
    "save_cleaned_outputs",
    "save_monthly_analysis_outputs",
    "standardize_text_fields",
    "validate_transaction_schema",
    "verify_financial_integrity",
]
