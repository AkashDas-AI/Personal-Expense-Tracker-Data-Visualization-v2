# Data Flow

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das  
**Status:** Phase 8 Complete (Data Visualization implemented; Phases 9–10 pending).

## 1. End-to-End Pipeline

1. **Raw Dataset Storage (`data/raw/`):**
   - Original unmodified Excel workbook: `data/raw/laramee26openBankTransactionData.xlsx` (6,567 transactions across 10 columns in sheet `Anonymized Original with Catego`).
2. **Standardized CSV Creation (`data/processed/moneydata_transactions.csv`):**
   - Extracts the primary transaction sheet, standardizes column names to `snake_case`, and derives `transaction_direction` (`debit` / `credit`) from mutually exclusive `debit_amount` and `credit_amount` fields.
3. **Data Loading (Phase 4 – Implemented):**
   - `src/expense_tracker/data_loader.py` (`load_transactions()`) loads `data/processed/moneydata_transactions.csv` into a Pandas DataFrame, validates the 11 expected columns and non-empty records, and preserves all source values, nulls, and raw date strings for Phase 5 cleaning.
4. **Data Cleaning (Phase 5 – Implemented):**
   - `src/expense_tracker/data_cleaning.py` (`clean_transactions()`) classifies and normalizes dates against unambiguous `DD/MM/YYYY` anchors, trims whitespace, normalizes exact case-variant city names (`location_city`: 58 → 54, `category`: 30 → 29), retains unconfirmed missing fields as `NaN`, verifies financial totals, and writes `data/processed/moneydata_transactions_cleaned.csv` plus audit reports in `reports/`.
5. **Analytics & Insights (Phases 6–7 Implemented; Phase 11 Pending):**
   - `src/expense_tracker/analytics.py` (`calculate_category_summary()`, `calculate_monthly_trend_summary()`) filters strictly to `debit` transactions (`6,122` rows), excludes `445` `credit` rows, groups missing categories under `Uncategorized` for reporting (`24` rows, `1,851.20`), aggregates monthly outflows across `85` months (`2015-07` to `2022-07`) with safe MoM calculations, reconciles both to `511,178.92`, and writes summaries under `outputs/summaries/`.
6. **Visualization & Reporting (Phase 8 Implemented; Phases 9–10 Pending):**
   - `src/expense_tracker/visualization.py` (`generate_all_charts()`) consumes Phase 6/7 summary DataFrames to render 7 static PNG charts (`CATEGORY_EXPENSE_BAR.png`, `CATEGORY_DISTRIBUTION.png`, `TOP_FIVE_CATEGORIES.png`, `MONTHLY_EXPENSE_TREND.png`, `MONTHLY_TRANSACTION_VOLUME.png`, `MONTHLY_CATEGORY_TREND.png`, `MONTH_OVER_MONTH_CHANGE.png`) into `outputs/charts/`.
   - `report_generator.py` (Phase 9) and `app/streamlit_app.py` (Phase 10) remain pending.
