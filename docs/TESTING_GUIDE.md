# Testing Guide

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

## 1. Test Organization

All automated tests live under the `tests/` directory and are executed using `pytest` (configured in `pyproject.toml`). Current baseline: **49 passing automated tests** across 7 test modules:
- `tests/test_processed_csv.py`: Validates the standardized processed CSV (`6,567 x 11`, unique `transaction_number`, debit/credit mutual exclusivity).
- `tests/test_data_loader.py`: Validates `load_transactions()` and `validate_transaction_schema()`.
- `tests/test_data_cleaning.py`: Validates `clean_transactions()`, `clean_transaction_dates()`, and `save_cleaned_outputs()`.
- `tests/test_analytics.py`: Validates category-wise debit aggregation, `Uncategorized` grouping, credit exclusion, and reconciliation.
- `tests/test_monthly_analysis.py`: Validates monthly aggregation, MoM calculations, and `511,178.92` reconciliation.
- `tests/test_visualization.py`: Validates all 7 Matplotlib/Seaborn PNG charts and zero-filled sparse category pivots.
- `tests/test_report_generator.py`: Validates Markdown and 9-page PDF report generation and attribution/currency safeguards.
- `tests/test_dashboard.py`: Validates `app/components/dashboard_data.py` against real/synthetic data and runs `monkeypatch` UI smoke tests on `app/streamlit_app.py` (distinguished from live browser rendering, which was verified via server `/_stcore/health` startup checks).
- `tests/test_insights.py`: Validates concentration, variability/IQR, Pearson correlation sensitivity, persistence, and `INSIGHTS_REPORT.md` generation.

Synthetic test fixtures are kept strictly separate from the primary public analytical dataset (using `pytest`'s `tmp_path`). No formal code-coverage percentage is claimed.

## 2. Activating the Virtual Environment

Always run tests inside the project-local `.venv`:

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

## 3. Running Pytest

From the repository root (with `.venv` activated):

```bash
pytest
```

To run with verbose output:

```bash
pytest -v
```
