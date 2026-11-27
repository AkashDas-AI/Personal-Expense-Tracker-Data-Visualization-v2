# Personal Expense Tracker with Data Visualization

**Author:** Akash Das  
**Project Type:** Python Data Analysis & Visualization Project  
**Status:** In Development (Phase 2 – Project Folder Creation)

---

## 1. Project Overview

**Personal Expense Tracker with Data Visualization** is a modular Python data analysis and visualization project designed to process bank transaction data, clean and standardize financial records, compute category-wise and monthly spending analytics, generate reports, and present insights through an interactive Streamlit dashboard.

## 2. Objectives

- Build a clean, modular, PEP 8–compliant Python codebase separating data loading, cleaning, analytics, visualization, reporting, and UI layers.
- Process real-world public transaction data while preserving raw source integrity and original currency.
- Deliver clear static and interactive financial visualizations and an accessible Streamlit dashboard.
- Maintain comprehensive technical documentation and automated `pytest` coverage.

## 3. Planned Features

*(Features below are scheduled across Phases 3–11 and are not yet implemented.)*

- **Standardized Data Pipeline:** Preserve unmodified raw datasets and generate a standardized processed CSV.
- **Data Cleaning & Validation:** Handle missing values, duplicate records, invalid dates, type conversions, and debit/credit separation.
- **Category-wise Analysis:** Compute spending totals, percentages, averages, and highest/lowest categories.
- **Monthly Trend Analysis:** Analyze monthly totals, averages, and temporal spending patterns with year/month filters.
- **Data Visualization:** Create labeled charts using Matplotlib, Seaborn, and Plotly.
- **Report Generation:** Export structured financial summaries grounded in the processed dataset.
- **Interactive Dashboard:** Streamlit application with KPIs, interactive filters, and charts.

## 4. Technology Stack

- **Core Language:** Python 3.11
- **Data Manipulation:** Pandas, NumPy, OpenPyXL
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Dashboard:** Streamlit
- **Testing:** Pytest
- **Version Control:** Git & GitHub

## 5. Dataset Attribution

This project uses the following public dataset as its primary analytical data source:

- **Dataset:** MoneyData – Bank Transactions Dataset
- **Source:** [Mendeley Data](https://data.mendeley.com/datasets/dnxtg6n4rv/1)
- **DOI:** `10.17632/dnxtg6n4rv.1`
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)

*Note: Raw dataset inspection and processing are scheduled for Phase 3. See [docs/LICENSE_SELECTION_PENDING.md](./docs/LICENSE_SELECTION_PENDING.md) regarding the project code license.*

## 6. Project Folder Structure

```text
Personal Expense Tracker with Data Visualization/
├── .github/workflows/
├── .vscode/
├── app/
│   ├── components/
│   └── streamlit_app.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
├── docs/
├── images/
├── notebooks/
├── outputs/
│   ├── charts/
│   ├── exports/
│   └── summaries/
├── reports/
├── src/
│   └── expense_tracker/
├── tests/
├── CONTRIBUTING.md
├── main.py
├── pyproject.toml
├── README.md
└── requirements.txt
```

## 7. Installation (Using `.venv`)

1. Clone the repository and navigate to the project root.
2. Create and activate the project-local virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```

## 8. Planned Execution & Testing

- **CLI Entry Point (Placeholder):**
  ```bash
  python main.py
  ```
- **Streamlit Dashboard (Planned – Phase 10):**
  ```bash
  streamlit run app/streamlit_app.py
  ```
- **Run Automated Tests (with `.venv` activated):**
  ```bash
  pytest
  ```

## 9. Documentation

All technical documentation is maintained inside [docs/](./docs/README.md):

- [Project Overview](./docs/PROJECT_OVERVIEW.md)
- [Development Roadmap](./docs/DEVELOPMENT_ROADMAP.md)
- [Architecture](./docs/ARCHITECTURE.md)
- [Data Flow](./docs/DATA_FLOW.md)
- [Modules](./docs/MODULES.md)
- [Dataset & Model](./docs/DATASET_AND_MODEL.md)
- [Testing Guide](./docs/TESTING_GUIDE.md)
- [User Guide (Preliminary)](./docs/USER_GUIDE.md)
- [Screenshot Guide](./docs/SCREENSHOT_GUIDE.md)
- [Execution Log](./docs/EXECUTION_LOG.md)

## 10. Development Roadmap

1. **Phase 1** – Environment Setup *(Completed)*
2. **Phase 2** – Project Folder Creation *(In Progress)*
3. **Phase 3** – Expense CSV Creation
4. **Phase 4** – Expense Data Loading
5. **Phase 5** – Data Cleaning
6. **Phase 6** – Category-wise Analysis
7. **Phase 7** – Monthly Trend Analysis
8. **Phase 8** – Data Visualization
9. **Phase 9** – Report Generation
10. **Phase 10** – Streamlit Dashboard
11. **Phase 11** – Insights and Interpretation
12. **Phase 12** – GitHub Upload and Documentation
