# Data Flow

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das  
**Status:** Phase 3 Complete (Raw → Standardized CSV established; Phases 4–10 pending).

## 1. End-to-End Pipeline

1. **Raw Dataset Storage (`data/raw/`):**
   - Original unmodified Excel workbook: `data/raw/laramee26openBankTransactionData.xlsx` (6,567 transactions across 10 columns in sheet `Anonymized Original with Catego`).
2. **Standardized CSV Creation (`data/processed/moneydata_transactions.csv`):**
   - Extracts the primary transaction sheet, standardizes column names to `snake_case`, and derives `transaction_direction` (`debit` / `credit`) from mutually exclusive `debit_amount` and `credit_amount` fields.
3. **Data Loading (Phase 4 – Pending):**
   - `src/expense_tracker/data_loader.py` will load `data/processed/moneydata_transactions.csv` into Pandas DataFrames with graceful error handling.
4. **Data Cleaning (Phase 5 – Pending):**
   - `src/expense_tracker/data_cleaning.py` will normalize mixed Excel date formats, handle missing values, and standardize text casing.
5. **Analytics & Insights (Phases 6–7, 11 – Pending):**
   - `src/expense_tracker/analytics.py` will compute category-wise totals, percentages, averages, and monthly spending trends.
6. **Visualization & Reporting (Phases 8–10 – Pending):**
   - `src/expense_tracker/visualization.py`, `report_generator.py`, and `app/streamlit_app.py` will render charts, summary reports, and the interactive dashboard.
