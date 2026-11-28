"""Command-line entry point for the Personal Expense Tracker.

Author: Akash Das
"""

from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from expense_tracker.config import DEFAULT_PROCESSED_CSV_PATH  # noqa: E402
from expense_tracker.data_loader import DataLoadError, load_transactions  # noqa: E402


def main() -> int:
    """Load the standardized transaction dataset and print a brief status summary."""
    try:
        df = load_transactions(DEFAULT_PROCESSED_CSV_PATH)
    except DataLoadError as exc:
        print(f"Error loading transactions: {exc}", file=sys.stderr)
        return 1

    print(
        f"Loaded {len(df)} transactions across {len(df.columns)} columns "
        f"from {DEFAULT_PROCESSED_CSV_PATH}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
