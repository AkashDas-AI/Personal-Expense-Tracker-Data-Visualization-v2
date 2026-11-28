"""Data loading utilities for standardized financial transaction datasets.

This module implements Phase 4 (Expense Data Loading). It loads the
standardized processed CSV into a Pandas DataFrame while validating file
existence, CSV readability, required columns, and non-empty records.

All source values, missing values, and date representations are preserved
faithfully without cleaning or transformation (deferred to Phase 5).

Author: Akash Das
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from expense_tracker.config import (
    DEFAULT_PROCESSED_CSV_PATH,
    EXPECTED_TRANSACTION_COLUMNS,
)


class DataLoadError(Exception):
    """Raised when a transaction dataset cannot be loaded or fails validation."""


class DataFileNotFoundError(DataLoadError, FileNotFoundError):
    """Raised when the requested transaction CSV file does not exist."""


def validate_transaction_schema(
    df: pd.DataFrame,
    expected_columns: Sequence[str] = EXPECTED_TRANSACTION_COLUMNS,
    source_label: str = "dataset",
) -> None:
    """Validate that a loaded DataFrame has required columns and at least one row.

    Args:
        df: Loaded Pandas DataFrame to validate.
        expected_columns: Required column names that must be present.
        source_label: Descriptive path or label used in error messages.

    Raises:
        DataLoadError: If required columns are missing or the DataFrame is empty.
    """
    missing_columns = [col for col in expected_columns if col not in df.columns]
    if missing_columns:
        raise DataLoadError(
            f"Missing required column(s) in {source_label}: {', '.join(missing_columns)}"
        )

    if df.empty:
        raise DataLoadError(
            f"Transaction dataset contains no records: {source_label}"
        )


def load_transactions(
    file_path: str | Path | None = None,
    *,
    expected_columns: Sequence[str] = EXPECTED_TRANSACTION_COLUMNS,
) -> pd.DataFrame:
    """Load standardized transaction records from a CSV file into a DataFrame.

    Args:
        file_path: Optional path to a transaction CSV file. Defaults to
            ``DEFAULT_PROCESSED_CSV_PATH``.
        expected_columns: Required columns that must exist in the loaded CSV.

    Returns:
        A Pandas DataFrame containing the raw loaded records with source values,
        missing values, and date strings preserved unmodified.

    Raises:
        DataFileNotFoundError: If ``file_path`` does not exist or is not a file.
        DataLoadError: If the CSV is unreadable, malformed, missing required
            columns, or contains zero transaction rows.
    """
    target_path = (
        Path(file_path) if file_path is not None else DEFAULT_PROCESSED_CSV_PATH
    )

    if not target_path.exists():
        raise DataFileNotFoundError(
            f"Transaction CSV file not found: {target_path}"
        )

    if not target_path.is_file():
        raise DataLoadError(
            f"Transaction path is not a file: {target_path}"
        )

    try:
        df = pd.read_csv(target_path)
    except pd.errors.EmptyDataError as exc:
        raise DataLoadError(
            f"Transaction CSV file is empty or has no header: {target_path}"
        ) from exc
    except pd.errors.ParserError as exc:
        raise DataLoadError(
            f"Malformed CSV format in {target_path}: {exc}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise DataLoadError(
            f"Unable to decode CSV file as UTF-8 ({target_path}): {exc}"
        ) from exc
    except OSError as exc:
        raise DataLoadError(
            f"Unable to read transaction CSV file {target_path}: {exc}"
        ) from exc

    validate_transaction_schema(
        df,
        expected_columns=expected_columns,
        source_label=str(target_path),
    )
    return df
