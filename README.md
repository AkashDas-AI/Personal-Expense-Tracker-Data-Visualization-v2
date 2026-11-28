# Personal Expense Tracker with Data Visualization

**Enhanced Edition v2 | Python-Based Financial Data Analytics and Interactive Dashboard | Status: Completed and Published**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit 1.67.0](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas 3.1.1](https://img.shields.io/badge/Pandas-3.1.1-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![NumPy 2.4.6](https://img.shields.io/badge/NumPy-2.4.6-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![Matplotlib 3.11.2](https://img.shields.io/badge/Matplotlib-3.11.2-11557C)](https://matplotlib.org/)
[![Seaborn 0.13.2](https://img.shields.io/badge/Seaborn-0.13.2-4C72B0)](https://seaborn.pydata.org/)
[![Plotly 7.2.0](https://img.shields.io/badge/Plotly-7.2.0-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/python/)
[![Pytest 49 Passing](https://img.shields.io/badge/Pytest-49%20Passing-0A9EDC?logo=pytest&logoColor=white)](docs/TESTING_GUIDE.md)
[![Dataset CC BY 4.0](https://img.shields.io/badge/Dataset-CC%20BY%204.0-lightgrey)](https://creativecommons.org/licenses/by/4.0/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Personal Expense Tracker with Data Visualization (Enhanced Edition)** is a modular Python financial data analytics pipeline and interactive Streamlit dashboard authored by **Akash Das**. It ingests raw anonymized bank transaction records, validates schemas, performs evidence-based date normalization, isolates debit outflows from credit inflows, computes category-wise and monthly statistical summaries, generates static charts and Markdown/PDF reports, and serves an interactive five-tab dashboard.

---

## Table of Contents

1. [Project Overview and Problem Statement](#1-project-overview-and-problem-statement)
2. [Project Evolution](#2-project-evolution)
3. [Key Features](#3-key-features)
4. [Technology Stack](#4-technology-stack)
5. [Architecture Overview](#5-architecture-overview)
6. [Project Structure](#6-project-structure)
7. [Dataset and Attribution](#7-dataset-and-attribution)
8. [Data Processing and Analytical Methodology](#8-data-processing-and-analytical-methodology)
9. [Key Analytical Findings](#9-key-analytical-findings)
10. [Visualization Gallery](#10-visualization-gallery)
11. [Dashboard Screenshot Gallery](#11-dashboard-screenshot-gallery)
12. [Installation and Setup](#12-installation-and-setup)
13. [Running the Project](#13-running-the-project)
14. [Testing](#14-testing)
15. [Reports and Outputs](#15-reports-and-outputs)
16. [Limitations and Assumptions](#16-limitations-and-assumptions)
17. [Future Improvements](#17-future-improvements)
18. [Documentation Index](#18-documentation-index)
19. [Licensing](#19-licensing)
20. [Author and Acknowledgments](#20-author-and-acknowledgments)

---

## 1. Project Overview and Problem Statement

Raw bank transaction exports are rarely ready for direct financial reporting. In real-world workbooks, date formats can mix locale strings with spreadsheet-parsed timestamps, optional metadata fields may be missing, and debit outflows often appear alongside credit inflows, account transfers, and investment movements.

This project addresses those challenges through a structured, reproducible workflow:

- **Schema Validation:** Rejects malformed, missing, or empty inputs before downstream aggregation begins.
- **Evidence-Based Cleaning:** Resolves mixed date representations using neighboring transaction anchors rather than arbitrary assumptions, while preserving original values for auditability.
- **Debit vs. Credit Separation:** Separates categorized debit outflows from credit inflows so outflow totals are not distorted by income or refunds.
- **Category and Monthly Aggregation:** Computes category shares, monthly trends, month-over-month absolute and percentage changes, and reconciliation checks (`0.000000` difference).
- **Automated Reporting and Interactive Exploration:** Produces reproducible charts, Markdown and PDF reports, statistical insights, and an interactive Streamlit dashboard.

---

## 2. Project Evolution

This Enhanced Edition evolves from the original prototype created by **Akash Das** last year:
[AkashDas-AI/Personal-Expense-Tracker-Data-Visualization](https://github.com/AkashDas-AI/Personal-Expense-Tracker-Data-Visualization).

| Area | Original Prototype | Enhanced Edition (Current) | Status |
| :--- | :--- | :--- | :--- |
| **Dataset** | Small synthetic transaction data | Public MoneyData Bank Transactions Dataset (`6,567` records, `85` months) | Replaced & Expanded |
| **Codebase Structure** | Flat script/module layout | Six-layer Python package (`src/expense_tracker/` + `app/`) | Re-architected |
| **Data Cleaning** | Basic preprocessing | Traceable pipeline with anchor-based date correction and JSON/Markdown audit reports | Improved |
| **Analytics** | Basic category/monthly summaries | Debit-only category analysis, monthly & MoM trends, and statistical insights engine | Improved & Expanded |
| **Visualizations** | Static charts | 7 Matplotlib/Seaborn PNG charts + interactive Plotly charts in Streamlit | Retained & Expanded |
| **Reporting** | Basic output summaries | Automated `EXPENSE_REPORT.md`, 9-page `EXPENSE_REPORT.pdf`, and `INSIGHTS_REPORT.md` | Newly Introduced |
| **Dashboard** | Basic interactive view | 5-tab Streamlit application with date/category filters, KPIs, and report downloads | Improved |
| **Testing & Docs** | Minimal / manual verification | 49 automated `pytest` tests and structured public technical documentation in `docs/` | Newly Introduced |

---

## 3. Key Features

- **Transaction CSV Loading and Schema Validation:** Enforces the 11-column standardized schema and surfaces explicit `DataLoadError` / `DataFileNotFoundError` exceptions.
- **Traceable Data Cleaning:** Preserves `transaction_date_original`, tracks `transaction_date_status` per row, standardizes text fields without fabricating missing values, and exports cleaning audit logs.
- **Date Correction Audit:** Verifies mixed Excel datetimes against neighboring `DD/MM/YYYY` string anchors with full reconciliation.
- **Category-Wise Debit Analysis:** Aggregates `6,122` debit transactions across `27` reporting categories (including `Uncategorized`) while excluding `445` credit rows.
- **Monthly Expense Trends and MoM Analysis:** Tracks monthly totals, transaction counts, averages, and month-over-month absolute and percentage changes across `85` consecutive months.
- **Statistical Insights Engine:** Computes top-category concentration, capital/savings allocation, monthly mean vs. median skewness, IQR outlier fences, Pearson correlation sensitivity, and category persistence.
- **Seven Static Charts:** Generates 300-DPI Matplotlib and Seaborn PNG charts for category totals, shares, top categories, monthly trends, transaction volume, category trends, and MoM changes.
- **Interactive Plotly Visualizations and 5-Tab Streamlit Dashboard:** Supports date-range and category filtering, dynamic KPIs, interactive Plotly charts, evidence-based insights, and in-app Markdown/PDF report downloads.
- **Markdown and PDF Report Generation:** Builds `EXPENSE_REPORT.md` and a 9-page `EXPENSE_REPORT.pdf` (via Matplotlib `PdfPages`) plus `INSIGHTS_REPORT.md`.
- **Automated Test Suite:** 49 passing `pytest` tests covering data loading, cleaning, analytics, monthly trends, visualizations, reporting, insights, and dashboard logic.

---

## 4. Technology Stack

Verified directly from [requirements.txt](requirements.txt) and [pyproject.toml](pyproject.toml):

| Category | Technology / Package | Version | Role in Project |
| :--- | :--- | :--- | :--- |
| **Language** | Python | `3.11+` (`3.11.0` in `.venv`) | Core runtime and package implementation |
| **Data Processing** | Pandas, NumPy, OpenPyXL | `3.1.1`, `2.4.6`, `3.1.5` | DataFrame pipelines, numerical aggregation, Excel ingestion |
| **Static Charts & PDF** | Matplotlib, Seaborn, Pillow | `3.11.2`, `0.13.2`, `13.0.0` | 7 static PNG charts (`Agg` backend) and 9-page PDF (`PdfPages`) |
| **Interactive UI & Charts** | Streamlit, Plotly | `1.67.0`, `7.2.0` | 5-tab interactive dashboard and hover-enabled charts |
| **Testing** | Pytest | `9.2.0` | Automated unit, pipeline, and UI smoke tests (`tests/`) |

---

## 5. Architecture Overview

The application follows a **six-layer modular architecture** separating configuration, ingestion, cleaning, analytics, visualization/reporting, and interactive presentation:

1. **Configuration Layer (`src/expense_tracker/config.py`):** Centralizes `pathlib.Path` constants and expected schema definitions for CWD-independent execution.
2. **Ingestion & Validation Layer (`src/expense_tracker/data_loader.py`):** Loads standardized CSV files and validates the 11-column schema without mutating raw values.
3. **Cleaning & Audit Layer (`src/expense_tracker/data_cleaning.py`):** Normalizes mixed dates using anchor evidence, standardizes text, preserves missing values, and produces JSON/Markdown audit reports.
4. **Analytics & Insights Layer (`src/expense_tracker/analytics.py`, `src/expense_tracker/insights.py`):** Computes debit-only category summaries, monthly/MoM metrics, and statistical insights.
5. **Visualization & Reporting Layer (`src/expense_tracker/visualization.py`, `src/expense_tracker/report_generator.py`):** Generates 7 static PNG charts and compiles Markdown and PDF analytical reports.
6. **Presentation & Orchestration Layer (`app/streamlit_app.py`, `app/components/dashboard_data.py`, `main.py`):** Provides the CLI pipeline runner and the 5-tab Streamlit dashboard.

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

For deeper technical details, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/DATA_FLOW.md](docs/DATA_FLOW.md).

---

## 6. Project Structure

```text
Personal Expense Tracker with Data Visualization/
├── app/
│   ├── components/
│   │   └── dashboard_data.py        # Dashboard data preparation, filtering, and report preview helpers
│   └── streamlit_app.py             # 5-tab interactive Streamlit dashboard
├── data/
│   ├── processed/                   # Standardized and cleaned transaction CSVs
│   ├── raw/                         # Local raw workbook directory (gitignored)
│   └── README.md                    # Dataset documentation and lineage
├── docs/
│   ├── ARCHITECTURE.md              # Six-layer system architecture and design decisions
│   ├── DATA_FLOW.md                 # End-to-end data pipeline documentation
│   ├── DATASET_AND_MODEL.md         # Dataset schema, cleaning audit, and analytical rules
│   ├── DEVELOPMENT_ROADMAP.md       # Phase-by-phase project roadmap
│   ├── EXECUTION_LOG.md             # Chronological engineering log
│   ├── LICENSING.md                 # Software (MIT) and dataset (CC BY 4.0) licensing
│   ├── MODULES.md                   # Module-by-module API reference
│   ├── PROJECT_OVERVIEW.md          # Project goals and evolution summary
│   ├── README.md                    # Documentation hub
│   ├── SCREENSHOT_GUIDE.md          # Screenshot capture standards
│   ├── TESTING_GUIDE.md             # Pytest suite and validation guide
│   └── USER_GUIDE.md                # Setup and usage instructions
├── images/                          # Tracked Streamlit dashboard screenshots (1920x1080)
├── outputs/
│   ├── charts/                      # Local 300-DPI Matplotlib/Seaborn PNGs (gitignored)
│   └── summaries/                   # Local CSV/JSON analytical summaries (gitignored)
├── reports/                         # Local Markdown/PDF analytical and audit reports (gitignored)
├── src/
│   └── expense_tracker/
│       ├── analytics.py             # Category and monthly debit outflow analytics
│       ├── config.py                # Centralized paths and schema constants
│       ├── data_cleaning.py         # Evidence-based date normalization and audit reporting
│       ├── data_loader.py           # CSV ingestion and schema validation
│       ├── expense_manager.py       # Placeholder for future transaction management helpers
│       ├── insights.py              # Statistical insights and Markdown/JSON rendering
│       ├── report_generator.py      # Markdown and 9-page PDF report generation
│       ├── utils.py                 # Placeholder for future shared utilities
│       └── visualization.py         # Static chart generation and sparse pivot helpers
├── tests/                           # 49 automated pytest tests across 9 test files
├── CONTRIBUTING.md                  # Contribution and style guidelines
├── LICENSE                          # MIT License (Copyright (c) 2026 Akash Das)
├── main.py                          # CLI entry point running Phases 4-11
├── pyproject.toml                   # Project metadata and pytest configuration
├── README.md                        # Root project documentation
├── requirements-lock.txt            # Full 49-package tested environment snapshot
└── requirements.txt                 # Curated direct project dependencies
```

---

## 7. Dataset and Attribution

- **Dataset Name:** MoneyData - Bank Transactions Dataset
- **Contributor:** Robert Laramee
- **Source URL:** https://data.mendeley.com/datasets/dnxtg6n4rv/1
- **DOI:** `10.17632/dnxtg6n4rv.1`
- **Dataset License:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Records:** `6,567` anonymized bank transaction records
- **Calendar Period:** July 2015 through July 2022 (`2015-07` to `2022-07`, `85` consecutive months)
- **Academic Reference:** Firat et al., *MoneyVis: Open Bank Transaction Data for Visualization and Beyond*, EuroVis Short Papers 2023, https://doi.org/10.2312/evs.20231052

This dataset consists of anonymized personal bank transactions from a single open research collection and does not represent all banking populations, account types, or financial behaviors.

---

## 8. Data Processing and Analytical Methodology

1. **Load Transaction Data:** Read `data/processed/moneydata_transactions.csv` (`6,567 x 11`).
2. **Validate Schema:** Verify all 11 required columns and reject empty or malformed inputs.
3. **Clean Transaction Dates and Text Fields:** Trim whitespace (`category`: 30 -> 29) and normalize exact case variants (`location_city`: 58 -> 54).
4. **Preserve Missing Values:** Retain missing optional fields (`transaction_type`: 61, `category`: 24, `location_city`: 672, `location_country`: 686) as `NaN` without fabrication.
5. **Separate Debit and Credit Transactions:** Isolate `6,122` debit transactions from `445` credit rows; group the `24` uncategorized debit rows as `Uncategorized` (`1,851.20`).
6. **Perform Category Analysis:** Compute count, total, average, min, max, and percentage share across `27` debit categories.
7. **Perform Monthly Analysis:** Aggregate all `85` months and compute month-over-month absolute and percentage changes.
8. **Generate Statistical Insights:** Evaluate category concentration, capital/savings allocation, monthly skewness/IQR outliers, correlation sensitivity, and category persistence.
9. **Produce Visualizations and Reports:** Render 7 static PNG charts, `EXPENSE_REPORT.md`, `EXPENSE_REPORT.pdf`, and `INSIGHTS_REPORT.md`.
10. **Present Results via Streamlit:** Serve interactive filtering, Plotly charts, insights, and downloadable reports.

### Evidence-Based Date Correction

The raw Excel workbook mixed unambiguous `DD/MM/YYYY` strings with Excel-parsed timestamps where day and month could be transposed. Rather than blindly swapping every timestamp, `data_cleaning.py` evaluates each Excel datetime against neighboring unambiguous `DD/MM/YYYY` anchors in the transaction sequence:

- **Unambiguous `DD/MM/YYYY` anchors:** `3,751`
- **Valid-as-is dates (`valid_as_is`):** `3,946`
- **Corrected using neighboring anchor evidence (`corrected_with_evidence`):** `2,621`
- **Ambiguous or unresolved dates:** `0`

---

## 9. Key Analytical Findings

All metrics below are computed over the `6,122` categorized debit transactions (`445` credit rows excluded) across `85` consecutive months (`2015-07` to `2022-07`):

- **Total Categorized Debit Outflows:** `511,178.92` (`reconciliation_diff = 0.000000`)
- **Debit Categories:** `27` (including `Uncategorized`)
- **Top 3 Category Concentration:** `52.62%` (`Investment`: `128,614.88` / `25.16%`, `Account transfer`: `84,000.00` / `16.43%`, `Mortgage`: `56,392.70` / `11.03%`)
- **Capital and Savings Allocation:** `Investment`, `Account transfer`, and `Savings` (`26,682.96`) together represent `239,297.84` (`46.81%` of total debit outflows)
- **Monthly Variability:** Mean monthly outflow is `6,013.87`, while median monthly outflow is `4,213.62` (sample std dev `11,261.03`), reflecting right-skewness driven by episodic large debits
- **Notable Outlier Month:** `2020-03` recorded `106,341.03` across `63` transactions, driven primarily by a single `Account transfer` debit of `84,000.00`
- **Transaction Volume vs. Outflow Correlation:** Highest transaction count occurred in `2019-08` (`122` debits); Pearson correlation between monthly count and outflow is `r = 0.0335` across all `85` months (`r = 0.3876` excluding `2020-03`). Correlation does not imply causation.

**Interpretation Rules:** The source dataset does not confirm a currency unit, so all values are presented in neutral monetary units without currency symbols. Debit outflows include investments, savings, and account transfers and should not be interpreted as ordinary personal consumption.

---

## 10. Visualization Gallery

Running `python main.py` generates seven 300-DPI Matplotlib and Seaborn charts locally in `outputs/charts/` (this directory is excluded from Git tracking via `.gitignore` to keep the repository lightweight):

| Chart Filename | Purpose |
| :--- | :--- |
| `CATEGORY_EXPENSE_BAR.png` | Horizontal bar chart of categorized debit outflows across all categories |
| `CATEGORY_DISTRIBUTION.png` | Percentage share distribution of categorized debit outflows |
| `TOP_FIVE_CATEGORIES.png` | Focused view of the top 5 debit categories by total outflow |
| `MONTHLY_EXPENSE_TREND.png` | Monthly categorized debit outflow time series (`2015-07` to `2022-07`) |
| `MONTHLY_TRANSACTION_VOLUME.png` | Monthly debit transaction count bar chart |
| `MONTHLY_CATEGORY_TREND.png` | Multi-series monthly outflow trend for top 5 categories plus Other Categories |
| `MONTH_OVER_MONTH_CHANGE.png` | Month-over-month absolute change in debit outflows |

---

## 11. Dashboard Screenshot Gallery

All screenshots below were captured directly from the live running Streamlit application (`app/streamlit_app.py`) at `1920 x 1080` (`16:9`) using headless Chrome DevTools Protocol against the project's real cleaned dataset. See [docs/SCREENSHOT_GUIDE.md](docs/SCREENSHOT_GUIDE.md) for screenshot standards.

**Dashboard Overview**

![Dashboard Overview](images/dashboard_overview.png)

**Category Analysis**

![Category Analysis](images/dashboard_category_analysis.png)

**Monthly Trends**

![Monthly Trends](images/dashboard_monthly_trends.png)

**Monthly Category Breakdown**

![Monthly Category Breakdown](images/dashboard_category_trends.png)

**Insights and Interpretation**

![Insights and Interpretation](images/dashboard_insights.png)

**Reports and Attribution**

![Reports and Attribution](images/dashboard_reports.png)

---

## 12. Installation and Setup

### Prerequisites

- Python `3.11` or higher
- Git

### Setup Steps

1. Clone the repository and navigate to the project root:

   ```bash
   git clone <repository-url>
   cd "Personal Expense Tracker with Data Visualization"
   ```

2. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

3. Activate the virtual environment:

   **Windows (PowerShell):**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   source .venv/bin/activate
   ```

4. Install direct dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   *(Optional: to reproduce the exact 49-package tested environment including transitive dependencies, use `pip install -r requirements-lock.txt`.)*

---

## 13. Running the Project

With `.venv` activated from the repository root:

- **Run the complete analytical pipeline (Phases 4-11: data loading, cleaning, category/monthly analytics, 7 static charts, Markdown/PDF reports, and insights):**

  ```bash
  python main.py
  ```

- **Launch the interactive Streamlit dashboard:**

  ```bash
  streamlit run app/streamlit_app.py
  ```

- **Run the automated test suite:**

  ```bash
  pytest
  ```

---

## 14. Testing

The automated test suite in `tests/` is configured via [pyproject.toml](pyproject.toml) and currently consists of **49 passing `pytest` tests** across 9 test files (`test_processed_csv.py`, `test_data_loader.py`, `test_data_cleaning.py`, `test_analytics.py`, `test_monthly_analysis.py`, `test_visualization.py`, `test_report_generator.py`, `test_dashboard.py`, and `test_insights.py`).

- Test fixtures use `pytest`'s `tmp_path` to keep synthetic test data isolated from the public MoneyData dataset.
- Dashboard tests in `tests/test_dashboard.py` validate `app/components/dashboard_data.py` and run `monkeypatch`-based UI smoke tests on `app/streamlit_app.py`. While live server startup (`/_stcore/health`) and screenshot rendering were verified during development, full automated browser-based end-to-end testing is not part of the `pytest` suite.
- No formal code-coverage percentage is claimed.

See [docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md) for test execution details.

---

## 15. Reports and Outputs

Running `python main.py` generates local outputs under `reports/` and `outputs/` (both excluded from Git tracking via `.gitignore`, except `.gitkeep` and `reports/README.md`):

- `reports/EXPENSE_REPORT.md`: Complete Markdown analytical report with embedded chart references.
- `reports/EXPENSE_REPORT.pdf`: 9-page PDF analytical report generated via Matplotlib `PdfPages`.
- `reports/INSIGHTS_REPORT.md`: Evidence-based statistical interpretation report.
- `reports/data_cleaning_audit.json` & `reports/data_cleaning_audit.md`: Date-correction and standardization audit trail.
- `outputs/summaries/`: Category, monthly, monthly-category CSVs and structured JSON summaries (`insights_summary.json`, etc.).
- `outputs/charts/`: Seven 300-DPI Matplotlib/Seaborn PNG visualizations.

---

## 16. Limitations and Assumptions

- **Unconfirmed Currency:** The MoneyData workbook uses `General` cell formatting and does not specify a currency unit; all amounts are reported in neutral units.
- **Debit Outflows vs. Consumption:** Categorized debit outflows include `Investment`, `Account transfer`, and `Savings` (`46.81%` combined) and must not be equated with ordinary consumption spending.
- **Anonymized Single-Source Dataset:** Records come from one anonymized public research dataset and do not generalize to all banking populations.
- **No Machine-Learning Classification:** Category labels rely on source categories and explicit `Uncategorized` grouping; no supervised ML classifier is implemented.
- **Sequential Anchor Assumption:** Date correction relies on neighboring unambiguous `DD/MM/YYYY` anchors in the transaction sequence; severely out-of-order inputs could reduce anchor reliability.
- **Dashboard E2E Testing:** Automated `pytest` coverage of the Streamlit UI uses `monkeypatch` smoke tests rather than browser-based end-to-end assertions.

---

## 17. Future Improvements

The following enhancements are proposed for future iterations and are **not currently implemented**:

- More robust handling of out-of-order transaction records during date normalization.
- Optional zero-filled calendar-month synthesis if datasets with missing months are introduced.
- Automated browser-based end-to-end testing (for example, Playwright) integrated into CI.
- Optional supervised or rule-assisted categorization for `Uncategorized` transactions.
- Expanded error-path test coverage across report generation and CLI orchestration.

---

## 18. Documentation Index

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Data Flow](docs/DATA_FLOW.md)
- [Dataset and Model](docs/DATASET_AND_MODEL.md)
- [Modules and Components](docs/MODULES.md)
- [Testing Guide](docs/TESTING_GUIDE.md)
- [User Guide](docs/USER_GUIDE.md)
- [Screenshot Guide](docs/SCREENSHOT_GUIDE.md)
- [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Execution Log](docs/EXECUTION_LOG.md)

---

## 19. Licensing

- **Software License:** The original software, tests, and documentation of this Enhanced Edition are licensed under the **MIT License** (`Copyright (c) 2026 Akash Das`). See [LICENSE](LICENSE) and [docs/LICENSING.md](docs/LICENSING.md).
- **Dataset License:** The underlying **MoneyData - Bank Transactions Dataset** (`DOI: 10.17632/dnxtg6n4rv.1`, contributed by Robert Laramee) is licensed separately under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. The MIT License applies only to the project software and does not relicense the dataset or other third-party materials.

---

## 20. Author and Acknowledgments

- **Author:** **Akash Das**
- **Dataset Acknowledgment:** Robert Laramee, *MoneyData - Bank Transactions Dataset*, Mendeley Data (`DOI: 10.17632/dnxtg6n4rv.1`, CC BY 4.0), and Firat et al., *MoneyVis: Open Bank Transaction Data for Visualization and Beyond*, EuroVis Short Papers 2023 (`https://doi.org/10.2312/evs.20231052`).
