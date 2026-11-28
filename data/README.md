# Data Directory

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

This directory organizes all project datasets across three stages:

- `raw/` - Unmodified original source dataset: `laramee26openBankTransactionData.xlsx` (**MoneyData – Bank Transactions Dataset**, DOI: `10.17632/dnxtg6n4rv.1`, CC BY 4.0). Excluded from Git via `.gitignore`.
- `processed/` - Standardized CSVs: `moneydata_transactions.csv` (6,567 rows × 11 columns, Phase 3) and `moneydata_transactions_cleaned.csv` (6,567 rows × 13 columns with normalized dates and standardized text, Phase 5).
- `external/` - Supplementary reference or external lookup files, if required.

Note: **CC BY 4.0** applies to the MoneyData dataset; the repository's original software is licensed separately under the **MIT License** (`../LICENSE`).
