# Modules & Components

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

> **Status:** Planned modular structure created (Phase 2) — Implementations pending Phases 4–11.

## 1. Module Directory

| Module | File Path | Planned Responsibility | Status |
| :--- | :--- | :--- | :--- |
| `config` | `src/expense_tracker/config.py` | Configurable directory/file paths and expected schema constants | Implemented (Phase 4) |
| `data_loader` | `src/expense_tracker/data_loader.py` | Load standardized CSV into Pandas DataFrames with schema & error validation | Implemented (Phase 4) |
| `data_cleaning` | `src/expense_tracker/data_cleaning.py` | Standardize columns/types; handle nulls, duplicates, invalid dates, and debit/credit checks | Placeholder |
| `expense_manager` | `src/expense_tracker/expense_manager.py` | Structured access and filtering over cleaned transactions | Placeholder |
| `analytics` | `src/expense_tracker/analytics.py` | Category-wise summaries, monthly trend metrics, and evidence-based insights | Placeholder |
| `visualization` | `src/expense_tracker/visualization.py` | Matplotlib, Seaborn, and Plotly charts with clear labels and units | Placeholder |
| `report_generator` | `src/expense_tracker/report_generator.py` | Exportable financial summaries and reports | Placeholder |
| `utils` | `src/expense_tracker/utils.py` | Shared formatting, validation, and filesystem utilities | Placeholder |
| `streamlit_app` | `app/streamlit_app.py` | Interactive Streamlit dashboard (KPIs, filters, charts) | Placeholder |
| `main` | `main.py` | Command-line entry point for running the pipeline (currently loads & summarizes dataset) | Integrated (Phase 4) |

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
  - `DataLoadError(Exception)` — Base exception for loading/validation errors.
  - `DataFileNotFoundError(DataLoadError, FileNotFoundError)` — Raised when the target CSV file does not exist.
- **Validation & Error Handling:** Verifies file existence and file type, catches `EmptyDataError`, `ParserError`, `UnicodeDecodeError`, and `OSError`, checks required columns, and rejects empty DataFrames.

*(Details for remaining modules will be added as they are implemented in Phases 5–11.)*
