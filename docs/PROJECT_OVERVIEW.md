# Project Overview

**Project Title:** Personal Expense Tracker with Data Visualization  
**Edition:** Enhanced Edition v2  
**Project Author:** Akash Das  
**Project Status:** Completed and Published (12 of 12 Phases Complete)  
**Public Repository:** https://github.com/AkashDas-AI/Personal-Expense-Tracker-Data-Visualization-v2

## 1. Purpose & Evolution from Original Project

The **Personal Expense Tracker with Data Visualization (Enhanced Edition)** is a modular Python application designed to process bank transaction data, clean and standardize records, perform category-wise and monthly trend analyses, generate visual and statistical insights, and present results through an interactive Streamlit dashboard.

This edition evolves from Akash Das's original prototype ([Personal-Expense-Tracker-Data-Visualization](https://github.com/AkashDas-AI/Personal-Expense-Tracker-Data-Visualization)), which used 500 synthetic INR records, flat `src/*.py` modules, SQLite storage, and no automated tests. Both the original repository and this enhanced edition license their original software under the MIT License (`Copyright (c) 2026 Akash Das`, see [../LICENSE](../LICENSE)), while keeping the third-party MoneyData dataset separate under CC BY 4.0 (see [LICENSING.md](./LICENSING.md)).

Key enhancements in this edition include:
- **Public Real-World Dataset:** Replaced synthetic records with the 7-year **MoneyData - Bank Transactions Dataset** (6,567 anonymized transactions across 85 months).
- **Modular Package Architecture:** Reorganized into `src/expense_tracker/` (`pyproject.toml`), `app/components/`, and `tests/`.
- **Traceable Data Cleaning:** Added evidence-based Excel date recovery (`2,621` verified corrections), whitespace/city-casing normalization, and non-fabricated missing-value retention.
- **Debit-Only Financial Rigor:** Enforced strict debit-outflow reconciliation (`511,178.92`, `0.000000` diff), neutral unconfirmed currency labels, and separation of capital/savings transfers from consumption.
- **Reporting & Insights:** Added deterministic Markdown (`EXPENSE_REPORT.md`, `INSIGHTS_REPORT.md`), 9-page PDF (`EXPENSE_REPORT.pdf`), and statistical insights (concentration, IQR variability, Pearson correlation sensitivity, persistence).
- **Automated Testing:** Added `49` automated `pytest` tests across all pipeline stages.

## 2. Technology Stack

- **Language:** Python 3.11
- **Data Processing:** Pandas, NumPy, OpenPyXL
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Dashboard:** Streamlit
- **Testing:** Pytest
- **Version Control:** Git & GitHub
