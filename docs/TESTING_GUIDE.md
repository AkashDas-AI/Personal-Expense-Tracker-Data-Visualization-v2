# Testing Guide

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das

## 1. Test Organization

All automated tests live under the `tests/` directory and are executed using `pytest` (configured in `pyproject.toml`). As modules are implemented in `src/expense_tracker/` (Phases 4–11), corresponding unit and integration tests will be added under `tests/` (e.g., `test_data_loader.py`, `test_data_cleaning.py`, `test_analytics.py`).

Synthetic or minimal test fixtures will be kept strictly separate from the primary public analytical dataset.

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
