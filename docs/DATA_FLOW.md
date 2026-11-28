# Data Flow

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das  
**Status:** Phase 5 Complete (Data Cleaning implemented; Phases 6–10 pending).

## 1. End-to-End Pipeline

1. **Raw Dataset Storage (`data/raw/`):**
   - Original unmodified Excel workbook: `data/raw/laramee26openBankTransactionData.xlsx` (6,567 transactions across 10 columns in sheet `Anonymized Original with Catego`).
2. **Standardized CSV Creation (`data/processed/moneydata_transactions.csv`):**
   - Extracts the primary transaction sheet, standardizes column names to `snake_case`, and derives `transaction_direction` (`debit` / `credit`) from mutually exclusive `debit_amount` and `credit_amount` fields.
3. **Data Loading (Phase 4 – Implemented):**
   - `src/expense_tracker/data_loader.py` (`load_transactions()`) loads `data/processed/moneydata_transactions.csv` into a Pandas DataFrame, validates the 11 expected columns and non-empty records, and preserves all source values, nulls, and raw date strings for Phase 5 cleaning.
4. **Data Cleaning (Phase 5 – Implemented):**
   - `src/expense_tracker/data_cleaning.py` (`clean_transactions()`) classifies and normalizes dates against unambiguous `DD/MM/YYYY` anchors, trims whitespace, normalizes exact case-variant city names (`location_city`: 58 → 54, `category`: 30 → 29), retains unconfirmed missing fields as `NaN`, verifies financial totals, and writes `data/processed/moneydata_transactions_cleaned.csv` plus audit reports in `reports/`.
5. **Analytics & Insights (Phases 6–7, 11 – Pending):**
   - `src/expense_tracker/analytics.py` will compute category-wise totals, percentages, averages, and monthly spending trends.
6. **Visualization & Reporting (Phases 8–10 – Pending):**
   - `src/expense_tracker/visualization.py`, `report_generator.py`, and `app/streamlit_app.py` will render charts, summary reports, and the interactive dashboard.
