"""Command-line entry point for the Personal Expense Tracker.

Author: Akash Das
"""

from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from expense_tracker.config import (  # noqa: E402
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_PROCESSED_CSV_PATH,
)
from expense_tracker.data_cleaning import (  # noqa: E402
    clean_transactions,
    save_cleaned_outputs,
)
from expense_tracker.data_loader import DataLoadError, load_transactions  # noqa: E402


def main() -> int:
    """Load and clean the standardized transaction dataset and save audit artifacts."""
    try:
        raw_df = load_transactions(DEFAULT_PROCESSED_CSV_PATH)
    except DataLoadError as exc:
        print(f"Error loading transactions: {exc}", file=sys.stderr)
        return 1

    cleaned_df, report = clean_transactions(
        raw_df,
        source_label=str(DEFAULT_PROCESSED_CSV_PATH),
    )
    save_cleaned_outputs(cleaned_df, report)

    print(
        f"Loaded {len(raw_df)} and cleaned {len(cleaned_df)} transactions "
        f"(dates corrected: {len(report.date_corrections)}, "
        f"unresolved: {len(report.unresolved_dates)}) -> {DEFAULT_CLEANED_CSV_PATH}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
