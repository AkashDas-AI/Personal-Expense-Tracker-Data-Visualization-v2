# System Architecture

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das  
**Status:** Implemented (Phases 1–11 Complete)

## 1. Overview

The **Personal Expense Tracker with Data Visualization** uses a layered, modular Python architecture that separates configuration, data ingestion, traceable cleaning, analytical aggregation, static visualization, report generation, and interactive UI presentation.

## 2. Technology Stack

- **Language:** Python `3.11.0`
- **Data Manipulation & Ingestion:** Pandas `3.1.1`, NumPy `2.4.6`, OpenPyXL `3.1.5`
- **Static Visualization & PDF Generation:** Matplotlib `3.11.2` (`Agg` backend & `PdfPages`), Seaborn `0.13.2`, Pillow `13.0.0`
- **Interactive Dashboard & Charts:** Streamlit `1.67.0`, Plotly `7.2.0`
- **Testing:** Pytest `9.2.0`

## 3. High-Level Architecture Diagram

```mermaid
flowchart LR
    RAW["data/raw/laramee26openBankTransactionData.xlsx"] --> PROC["data/processed/moneydata_transactions.csv"]
    PROC --> LOAD["src/expense_tracker/data_loader.py"]
    LOAD --> CLEAN["src/expense_tracker/data_cleaning.py"]
    CLEAN --> CLNCSV["data/processed/moneydata_transactions_cleaned.csv"]
    CLNCSV --> ANALYTICS["src/expense_tracker/analytics.py"]
    ANALYTICS --> SUMM["outputs/summaries/*.csv & *.json"]
    SUMM --> VIZ["src/expense_tracker/visualization.py"]
    VIZ --> CHARTS["outputs/charts/*.png"]
    SUMM --> INS["src/expense_tracker/insights.py"]
    SUMM --> REP["src/expense_tracker/report_generator.py"]
    CHARTS --> REP
    REP --> RPTS["reports/EXPENSE_REPORT.{md,pdf}"]
    INS --> INSRPT["reports/INSIGHTS_REPORT.md"]
    CLNCSV --> DASH["app/streamlit_app.py + app/components/dashboard_data.py"]
    ANALYTICS --> DASH
    INS --> DASH
```

## 4. Key Architectural Design Decisions

| Decision | Rationale |
| :--- | :--- |
| **Separate `src/expense_tracker/` & `app/`** | Keeps business logic, cleaning, and analytics decoupled from Streamlit UI so core functions are reusable in CLI (`main.py`) and `pytest`. |
| **Centralized `config.py` with `pathlib.Path`** | Eliminates hardcoded paths and ensures CWD-independent execution. |
| **Non-mutating DataFrame pipelines** | Every cleaning and analytics function copies inputs and preserves raw/processed CSVs unmodified. |
| **Anchor-based date recovery (`data_cleaning.py`)** | Uses `3,751` unambiguous `DD/MM/YYYY` anchors to verify `2,621` Excel-swapped dates rather than blindly swapping all dates. |
| **Neutral monetary units** | Source workbook has `General` formatting and no currency column; avoids asserting GBP/USD/INR without explicit metadata. |
| **Categorized debit outflows vs. consumption** | Separates `Investment`, `Account transfer`, and `Savings` (`46.81%`) from consumer spending to prevent misleading financial claims. |
| **Zero-filled sparse category pivots** | `.pivot(...).reindex(months).fillna(0.0)` ensures single-month categories (e.g., `Account transfer` in `2020-03`) render visibly. |
| **Zero-dependency PDF via `PdfPages`** | Uses Matplotlib's built-in `PdfPages` to embed all 7 PNG charts cleanly without adding external PDF dependencies. |
