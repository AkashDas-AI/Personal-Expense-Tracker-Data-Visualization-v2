# User Guide (Preliminary)

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

> **Note:** This is a preliminary guide describing the intended application workflow. Core data processing, analytics, and the Streamlit dashboard are scheduled for implementation in Phases 3–10.

## 1. Intended Workflow

Once completed, the application will support the following end-to-end workflow:

1. **Dataset Preparation (Phase 3):** Place the unmodified public dataset (**MoneyData – Bank Transactions Dataset**) in `data/raw/` and generate the standardized CSV in `data/processed/`.
2. **CLI / Pipeline Execution (Phases 4–9 Implemented):** Run `python main.py` from the activated `.venv` to load, clean, run category/monthly analyses, generate 7 static PNG charts into `outputs/charts/`, and produce `reports/EXPENSE_REPORT.md` and `reports/EXPENSE_REPORT.pdf`.
3. **Interactive Dashboard (Phase 10 Implemented):** Launch the Streamlit interface from the repository root (with `.venv` activated):
   ```bash
   streamlit run app/streamlit_app.py
   ```
   The dashboard provides KPI cards, interactive date-range and category filters, Plotly category/monthly/volume/multi-category charts, empty-state handling, and Markdown/PDF report downloads.

## 2. Prerequisites

- Python 3.11+
- Project-local virtual environment (`.venv`) with dependencies installed from `requirements.txt`.
