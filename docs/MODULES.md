# Modules & Components

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

> **Status:** Planned modular structure created (Phase 2) - Implementations pending Phases 4–11.

## 1. Module Directory

| Module | File Path | Planned Responsibility | Status |
| :--- | :--- | :--- | :--- |
| `config` | `src/expense_tracker/config.py` | Configurable directory/file paths and expected schema constants | Implemented (Phase 4) |
| `data_loader` | `src/expense_tracker/data_loader.py` | Load standardized CSV into Pandas DataFrames with schema & error validation | Implemented (Phase 4) |
| `data_cleaning` | `src/expense_tracker/data_cleaning.py` | Evidence-based date normalization, missing-value retention, text standardization, and audit reporting | Implemented (Phase 5) |
| `expense_manager` | `src/expense_tracker/expense_manager.py` | Structured access and filtering over cleaned transactions | Placeholder |
| `analytics` | `src/expense_tracker/analytics.py` | Category-wise and monthly trend analysis of categorized debit outflows | Implemented (Phases 6–7) |
| `visualization` | `src/expense_tracker/visualization.py` | Static Matplotlib/Seaborn PNG charts for category & monthly outflow trends | Implemented (Phase 8) |
| `report_generator` | `src/expense_tracker/report_generator.py` | Markdown & 9-page PDF report generation from Phase 5–8 outputs | Implemented (Phase 9) |
| `utils` | `src/expense_tracker/utils.py` | Shared formatting, validation, and filesystem utilities | Placeholder |
| `streamlit_app` | `app/streamlit_app.py` | Interactive Streamlit dashboard (KPIs, date/category filters, Plotly charts, report downloads) | Implemented (Phase 10) |
| `main` | `main.py` | Command-line entry point for running the pipeline (loads, cleans, analyzes, visualizes, generates reports & insights) | Integrated (Phase 11) |

### `src/expense_tracker/insights.py`
- **Purpose:** Evidence-based Phase 11 insights & interpretation engine computing category concentration, capital/savings allocation, monthly variability/IQR fences, frequency-vs-outflow correlation, large-transaction influence, and category persistence.
- **Public Interface:** `compute_category_concentration`, `compute_monthly_variability`, `compute_frequency_and_large_transactions`, `compute_category_persistence`, `generate_insights_summary`, `render_insights_markdown`, `save_insights_outputs`, and `InsightsError`.

## 2. Module Details

### `src/expense_tracker/config.py`
- `PROJECT_ROOT`, `DATA_DIR`, `RAW_DATA_DIR`, `PROCESSED_DATA_DIR`, `EXTERNAL_DATA_DIR`: Centralized `pathlib.Path` constants.
- `DEFAULT_PROCESSED_CSV_PATH`: Points to `data/processed/moneydata_transactions.csv`.
- `EXPECTED_TRANSACTION_COLUMNS`: Tuple of the 11 required standardized columns.

### `src/expense_tracker/data_loader.py`
- **Purpose:** Reliable ingestion of the standardized CSV into a Pandas DataFrame without altering source values, missing values, or raw date strings (cleaning and date normalization belong to Phase 5).
- **Public Interface:**
  - `load_transactions(file_path=None, *, expected_columns=EXPECTED_TRANSACTION_COLUMNS) -> pd.DataFrame`
  - `validate_transaction_schema(df, expected_columns=EXPECTED_TRANSACTION_COLUMNS, source_label="dataset") -> None`
  - `DataLoadError(Exception)` - Base exception for loading/validation errors.
  - `DataFileNotFoundError(DataLoadError, FileNotFoundError)` - Raised when the target CSV file does not exist.
- **Validation & Error Handling:** Verifies file existence and file type, catches `EmptyDataError`, `ParserError`, `UnicodeDecodeError`, and `OSError`, checks required columns, and rejects empty DataFrames.

### `src/expense_tracker/data_cleaning.py`
- **Purpose:** Traceable, deterministic cleaning of loaded transactions without mutating the caller's DataFrame or overwriting Phase 3 outputs.
- **Public Interface:**
  - `clean_transactions(df=None, *, source_label=None) -> tuple[pd.DataFrame, CleaningAuditReport]`
  - `clean_transaction_dates(df) -> tuple[pd.DataFrame, dict]`
  - `standardize_text_fields(df) -> tuple[pd.DataFrame, dict]`
  - `verify_financial_integrity(before_df, after_df) -> dict`
  - `save_cleaned_outputs(cleaned_df, report, ...) -> None`
  - `CleaningAuditReport` dataclass (`to_dict()`, `to_markdown()`)
- **Audit Traceability:** Preserves `transaction_date_original` and records `transaction_date_status` (`valid_as_is`, `corrected_with_evidence`, `ambiguous_unresolved`, `invalid_or_missing`).

### `src/expense_tracker/analytics.py`
- **Purpose:** Category-wise expense aggregation strictly over debit transactions (`transaction_direction == "debit"`), excluding credit rows and preserving the source DataFrame unmodified.
- **Public Interface:**
  - `prepare_debit_expenses(df, *, uncategorized_label="Uncategorized") -> pd.DataFrame`
  - `calculate_category_expenses(df, *, uncategorized_label="Uncategorized") -> pd.DataFrame`
  - `calculate_category_percentages(summary_df) -> pd.DataFrame`
  - `calculate_category_summary(df, *, uncategorized_label="Uncategorized") -> tuple[pd.DataFrame, dict]`
  - `get_top_expense_categories(summary_df, n=5) -> pd.DataFrame`
  - `save_category_analysis_outputs(summary_df, metadata, ...) -> None`
  - `calculate_monthly_expenses(df, *, uncategorized_label="Uncategorized") -> pd.DataFrame`
  - `calculate_monthly_category_expenses(df, *, uncategorized_label="Uncategorized") -> pd.DataFrame`
  - `calculate_monthly_trend_summary(df, *, uncategorized_label="Uncategorized") -> tuple[pd.DataFrame, pd.DataFrame, dict]`
  - `save_monthly_analysis_outputs(monthly_df, monthly_cat_df, metadata, ...) -> None`
  - `AnalyticsError(ValueError)` - Raised on empty inputs, missing columns, duplicate `transaction_number`, missing/invalid `transaction_date`, missing/negative debit amounts, or zero debit rows.

### `src/expense_tracker/visualization.py`
- **Purpose:** Renders 7 static PNG charts into `outputs/charts/` using Matplotlib and Seaborn from validated Phase 6 and Phase 7 summary tables with neutral monetary labels (`currency unconfirmed`).
- **Public Interface:** `plot_category_expense_bar`, `plot_category_distribution`, `plot_top_five_categories`, `plot_monthly_expense_trend`, `plot_monthly_transaction_volume`, `plot_monthly_category_trend` (top 5 by total outflow + `"Other Categories"`), `plot_month_over_month_change` (omits undefined `NaN` first-month MoM), `generate_all_charts`, and `VisualizationError`.

### `src/expense_tracker/report_generator.py`
- **Purpose:** Generates portable Markdown (`reports/EXPENSE_REPORT.md`) and 9-page PDF (`reports/EXPENSE_REPORT.pdf` via `matplotlib.backends.backend_pdf.PdfPages`, zero extra dependencies) from validated Phase 5–8 outputs.
- **Public Interface:** `load_report_inputs`, `build_report_context`, `render_markdown_report`, `generate_pdf_report`, `generate_reports`, and `ReportGenerationError`.

### `app/streamlit_app.py` & `app/components/dashboard_data.py`
- **Purpose:** Interactive Streamlit dashboard reusing Phase 4–9 modules with neutral monetary labels (`currency unconfirmed`), debit-only filtering (`445` credits excluded), `Uncategorized` preservation, empty-state warnings, and Markdown/PDF report download buttons.
- **Public Data Helpers:** `load_cleaned_transactions`, `get_filter_bounds`, `filter_debit_transactions`, `compute_dashboard_views`, `load_report_artifacts`.

*(Details for remaining modules will be added as they are implemented in Phases 5–11.)*
