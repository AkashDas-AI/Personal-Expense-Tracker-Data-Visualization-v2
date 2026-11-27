# Contributing Guidelines

**Project:** Personal Expense Tracker with Data Visualization  
**Project Author & Owner:** Akash Das

Thank you for contributing to **Personal Expense Tracker with Data Visualization**. Please follow the conventions below to keep the codebase, documentation, and Git history clean and consistent.

## 1. Development Environment Setup

1. Use Python 3.11+ with the project-local `.venv` virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
2. Never install project dependencies globally or commit `.venv/` to Git.

## 2. Branch & Commit Conventions

- Work on the authorized branch (`main` or feature branches when approved).
- Use Conventional Commits with optional phase scopes:
  - `feat(phase-X): ...` — New functionality
  - `fix(phase-X): ...` — Bug fixes
  - `docs(phase-X): ...` — Documentation updates
  - `test(phase-X): ...` — Test additions or updates
  - `refactor(phase-X): ...` — Code restructuring
  - `build(phase-X): ...` — Dependency or build configuration changes
  - `chore(phase-X): ...` — General maintenance
- Keep commits focused on logical, validated changes and ensure `git status` is clean after each task.

## 3. Code Formatting & Quality Standards

- Follow **PEP 8** naming and formatting conventions.
- Keep modules focused by responsibility (`data_loader`, `data_cleaning`, `analytics`, `visualization`, `report_generator`, etc.).
- Include concise module, class, and function docstrings.
- Avoid hardcoded local paths; centralize configurable paths in `src/expense_tracker/config.py`.
- Handle errors and edge cases explicitly without silently swallowing exceptions.

## 4. Testing Expectations

- Write unit and integration tests under `tests/` using `pytest`.
- Run `pytest` inside `.venv` before committing code changes.
- Keep any synthetic test fixtures strictly separate from the primary public dataset.

## 5. Documentation Conventions

- Formal documentation files in `docs/` must use `UPPERCASE_WITH_UNDERSCORES.md` filenames (except `README.md`).
- Do not number documentation filenames.
- Python module filenames must follow standard lowercase `snake_case.py` naming.
- Update relevant files in `docs/` (including `docs/EXECUTION_LOG.md`) whenever architecture, modules, datasets, or workflows change.
