# Project Overview

**Project Title:** Personal Expense Tracker with Data Visualization  
**Project Author:** Akash Das  
**Project Type:** Python Data Analysis and Visualization Project

## 1. Purpose & Objectives

The **Personal Expense Tracker with Data Visualization** is a modular Python application designed to process financial transaction data, clean and standardize records, perform category-wise and monthly trend analyses, generate visual insights, and present results through an interactive Streamlit dashboard.

This project is built for:
- Academic learning and practical Python software engineering.
- Portfolio presentation and technical demonstration.

## 2. Implemented Features (Phases 1–11)

- **Data Ingestion & Standardization:** Preserves the unmodified raw workbook (`data/raw/`) and provides a validated CSV loader (`data_loader.py`) over `6,567` transactions.
- **Traceable Data Cleaning:** Recovers `2,621` Excel-swapped dates using unambiguous `DD/MM/YYYY` anchors, trims whitespace, standardizes case-variant cities (`58 → 54`), retains missing optional fields without fabrication, and writes audit reports.
- **Category-wise & Monthly Trend Analysis:** Aggregates `6,122` debit transactions (`445` credits excluded) across `27` reporting categories and `85` consecutive months (`2015-07` to `2022-07`), reconciling to `511,178.92` (`0.000000` diff).
- **Static Data Visualization:** Generates 7 high-DPI Matplotlib/Seaborn PNG charts in `outputs/charts/`.
- **Automated Report Generation:** Produces deterministic Markdown (`EXPENSE_REPORT.md`) and 9-page PDF (`EXPENSE_REPORT.pdf`) reports.
- **Interactive Streamlit Dashboard:** Provides KPI metrics, date/category filters, 4 Plotly/KPI tabs + Insights tab, empty-state handling, and Markdown/PDF download buttons.
- **Evidence-Based Insights:** Quantifies category concentration, capital/savings allocation (`46.81%`), monthly IQR variability, frequency-vs-outflow correlation, and category persistence.

## 3. Technology Stack

- **Language:** Python 3.11
- **Data Processing:** Pandas, NumPy, OpenPyXL
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Dashboard:** Streamlit
- **Testing:** Pytest (`49` automated tests)
- **Version Control:** Git & GitHub
