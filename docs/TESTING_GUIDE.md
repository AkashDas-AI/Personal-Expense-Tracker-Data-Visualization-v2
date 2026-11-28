# Testing Guide

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

## 1. Test Organization

All automated tests live under the `tests/` directory and are executed using `pytest` (configured in `pyproject.toml`). Current test modules:
- `tests/test_processed_csv.py` — Validates the standardized processed CSV (`6,567 × 11`, unique `transaction_number`, debit/credit mutual exclusivity).
- `tests/test_data_loader.py` — Validates `load_transactions()` and `validate_transaction_schema()` (default/custom paths, value & null preservation, missing files, empty/header-only CSVs, missing columns, malformed/unreadable CSVs).
- `tests/test_data_cleaning.py` — Validates `clean_transactions()`, `clean_transaction_dates()`, and `save_cleaned_outputs()` (reproducibility, non-mutation, anchor-based date correction, unresolved/invalid date handling, chronology exceptions, whitespace/city casing standardization, financial integrity, and audit artifact output).
- `tests/test_analytics.py` — Validates `calculate_category_summary()`, `calculate_category_expenses()`, `calculate_category_percentages()`, `get_top_expense_categories()`, and `save_category_analysis_outputs()` (synthetic & real dataset reconciliation, `Uncategorized` grouping, credit exclusion, duplicate-ID protection, invalid input handling, and output persistence).
- `tests/test_monthly_analysis.py` — Validates `calculate_monthly_expenses()`, `calculate_monthly_category_expenses()`, `calculate_monthly_trend_summary()`, and `save_monthly_analysis_outputs()` (chronological `YYYY-MM` ordering, MoM absolute/percentage changes, first-month & zero previous-month `NaN` handling, missing/invalid date rejection, `Uncategorized` monthly reconciliation to `511,178.92`, and output persistence).
- `tests/test_visualization.py` — Validates all 7 chart functions and `generate_all_charts()` (valid PNG generation via `PIL`, nested directory creation, chronological sorting, undefined MoM `NaN` omission, deterministic monthly category selection, empty/missing-column validation, and default `outputs/charts/` PNG verification).
- `tests/test_report_generator.py` — Validates `load_report_inputs()` and `generate_reports()` (missing summary/chart rejection, Markdown sections, relative chart paths, neutral currency labeling, dataset attribution, `%PDF-` output verification, and real generated report checks).
- `tests/test_dashboard.py` — Validates `app/components/dashboard_data.py` (`load_cleaned_transactions`, `get_filter_bounds`, `filter_debit_transactions`, `compute_dashboard_views`, `load_report_artifacts`, `sanitize_markdown_preview`) and `app/streamlit_app.py` `main()` populated, empty-filter, missing-data, and invalid-date-range paths.
- `tests/test_insights.py` — Validates `src/expense_tracker/insights.py` (category concentration, percentage reconciliation, `Uncategorized` treatment, monthly variability & IQR, frequency correlation & large-transaction influence, category persistence, invalid input rejection, deterministic Markdown/JSON generation, neutral currency wording, and real-dataset integration).

Synthetic or minimal test fixtures are kept strictly separate from the primary public analytical dataset (using `pytest`'s `tmp_path`).

## 2. Activating the Virtual Environment

Always run tests inside the project-local `.venv`:

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

## 3. Running Pytest

From the repository root (with `.venv` activated):

```bash
pytest
```

To run with verbose output:

```bash
pytest -v
```
