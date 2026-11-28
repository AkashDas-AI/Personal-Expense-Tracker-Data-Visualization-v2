# User Guide

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

## 1. Prerequisites & Setup

- Python 3.11+
- Project-local virtual environment (`.venv`) with direct dependencies installed from `requirements.txt` (or use `requirements-lock.txt` for the full 49-package tested snapshot):
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  python -m pip install -r requirements.txt
  ```

## 2. End-to-End Workflow

1. **Dataset Preparation (Phase 3):** Ensure the unmodified public workbook (**MoneyData - Bank Transactions Dataset**, DOI: `10.17632/dnxtg6n4rv.1`) is placed in `data/raw/`. The standardized CSVs (`moneydata_transactions.csv` and `moneydata_transactions_cleaned.csv`) reside in `data/processed/`.
2. **CLI Pipeline Execution:** Run `python main.py` from the repository root with `.venv` activated to execute loading, cleaning, category/monthly analytics, 7 static PNG charts (`outputs/charts/`), summary CSVs/JSONs (`outputs/summaries/`), Markdown/PDF reports (`reports/EXPENSE_REPORT.{md,pdf}`), and insights (`reports/INSIGHTS_REPORT.md`).
3. **Interactive Dashboard:** Launch the Streamlit interface from the repository root:
   ```bash
   streamlit run app/streamlit_app.py
   ```
   The dashboard provides 4 KPI cards, sidebar date-range and category filters, 5 tabs (Category Analysis, Monthly Trends & Volume, Monthly Category Breakdown, Insights & Interpretation, and Reports & Attribution), empty-state warnings, and `EXPENSE_REPORT.{md,pdf}` downloads.

## 3. Interpretation Notes

- All monetary values use neutral labels because the source dataset currency is unconfirmed.
- Categories such as `Investment`, `Account transfer`, and `Savings` represent categorized debit outflows rather than ordinary consumer spending.
