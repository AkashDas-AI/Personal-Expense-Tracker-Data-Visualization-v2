# User Guide (Preliminary)

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

> **Note:** This is a preliminary guide describing the intended application workflow. Core data processing, analytics, and the Streamlit dashboard are scheduled for implementation in Phases 3–10.

## 1. Intended Workflow

Once completed, the application will support the following end-to-end workflow:

1. **Dataset Preparation (Phase 3):** Place the unmodified public dataset (**MoneyData – Bank Transactions Dataset**) in `data/raw/` and generate the standardized CSV in `data/processed/`.
2. **CLI / Pipeline Execution (Phases 4–8 Implemented; Phase 9 Pending):** Run `python main.py` from the activated `.venv` to load, clean, run category/monthly analyses, and generate 7 static PNG charts into `outputs/charts/` and summaries into `outputs/summaries/`.
3. **Interactive Dashboard (Phase 10):** Launch the Streamlit interface from the repository root:
   ```bash
   streamlit run app/streamlit_app.py
   ```
   The dashboard will provide KPIs, category breakdowns, monthly spending trends, and interactive date/category filters.

## 2. Prerequisites

- Python 3.11+
- Project-local virtual environment (`.venv`) with dependencies installed from `requirements.txt`.
