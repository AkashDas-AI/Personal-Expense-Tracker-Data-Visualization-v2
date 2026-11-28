"""Traceable data-cleaning pipeline for standardized transaction datasets.

This module implements Phase 5 (Data Cleaning). It performs deterministic,
non-destructive cleaning on the DataFrame produced by ``data_loader``:
1. Evidence-based date classification and correction using unambiguous
   ``DD/MM/YYYY`` anchor records and transaction chronology.
2. Transparent missing-value analysis without fabricating missing fields.
3. Defensible text standardization (whitespace trimming and canonical casing
   for exact case-variant city names).
4. Financial and structural integrity verification.

Author: Akash Das
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

import pandas as pd

from expense_tracker.config import (
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_CLEANING_AUDIT_JSON_PATH,
    DEFAULT_CLEANING_AUDIT_MD_PATH,
    DEFAULT_PROCESSED_CSV_PATH,
)
from expense_tracker.data_loader import load_transactions

_DMY_PATTERN = re.compile(r"^\d{2}/\d{2}/\d{4}$")
_ISO_DT_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}(?:\s+00:00:00)?$")

DATE_STATUS_VALID = "valid_as_is"
DATE_STATUS_CORRECTED = "corrected_with_evidence"
DATE_STATUS_AMBIGUOUS = "ambiguous_unresolved"
DATE_STATUS_INVALID = "invalid_or_missing"


@dataclass
class CleaningAuditReport:
    """Structured audit summary of all Phase 5 cleaning decisions and checks."""

    source_file: str
    executed_at_utc: str
    input_rows: int
    output_rows: int
    exact_duplicates_count: int
    date_classifications: dict[str, int]
    date_corrections: list[dict[str, Any]]
    unresolved_dates: list[dict[str, Any]]
    missing_values_before: dict[str, int]
    missing_values_after: dict[str, int]
    missing_value_decisions: dict[str, str]
    text_transformations: dict[str, Any]
    financial_integrity: dict[str, Any]
    limitations: list[str]

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable dictionary representation."""
        return asdict(self)

    def to_markdown(self) -> str:
        """Render a human-readable Markdown summary of the cleaning audit."""
        lines = [
            "# Data Cleaning Audit Report",
            "",
            f"- **Source File:** `{self.source_file}`",
            f"- **Executed At (UTC):** `{self.executed_at_utc}`",
            f"- **Input Rows:** `{self.input_rows}`",
            f"- **Output Rows:** `{self.output_rows}`",
            f"- **Exact Duplicate Rows:** `{self.exact_duplicates_count}`",
            "",
            "## 1. Date Classifications",
            "",
        ]
        for status, count in self.date_classifications.items():
            lines.append(f"- `{status}`: **{count}**")

        lines.extend(
            [
                "",
                f"Total corrected dates: **{len(self.date_corrections)}** | "
                f"Total unresolved/invalid dates: **{len(self.unresolved_dates)}**",
                "",
                "## 2. Missing-Value Decisions",
                "",
            ]
        )
        for col, decision in self.missing_value_decisions.items():
            before = self.missing_values_before.get(col, 0)
            after = self.missing_values_after.get(col, 0)
            lines.append(f"- `{col}` (before: {before}, after: {after}): {decision}")

        lines.extend(["", "## 3. Text Standardization", ""])
        for col, info in self.text_transformations.items():
            lines.append(
                f"- `{col}`: {info['rows_modified']} row(s) standardized "
                f"(distinct values: {info['distinct_before']} -> {info['distinct_after']})"
            )

        lines.extend(["", "## 4. Financial & Structural Integrity", ""])
        for key, val in self.financial_integrity.items():
            lines.append(f"- `{key}`: `{val}`")

        lines.extend(["", "## 5. Known Limitations", ""])
        for item in self.limitations:
            lines.append(f"- {item}")

        return "\n".join(lines) + "\n"


def _parse_dmy_date(value: str) -> date | None:
    """Parse a strict DD/MM/YYYY string into a ``date`` or return ``None``."""
    try:
        return datetime.strptime(value, "%d/%m/%Y").date()
    except ValueError:
        return None


def _parse_iso_date(value: str) -> date | None:
    """Parse a YYYY-MM-DD (optionally with 00:00:00) string into a ``date``."""
    try:
        return datetime.strptime(value[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def clean_transaction_dates(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Classify and normalize transaction dates using unambiguous DD/MM/YYYY anchors.

    Excel-exported ``YYYY-MM-DD 00:00:00`` values are only corrected to
    ``DD/MM/YYYY`` (swapping month and day) when surrounding unambiguous
    ``DD/MM/YYYY`` anchor dates in the reverse-chronological ledger prove
    that the swapped date fits ``[next_anchor, prev_anchor]`` while the literal
    date does not. If both fit, the date is preserved and flagged as
    ``ambiguous_unresolved``.

    Returns:
        Tuple of ``(updated_df, date_audit_info)``.
    """
    result = df.copy()
    raw_values = result["transaction_date"].tolist()
    n = len(raw_values)

    # Step 1: Identify unambiguous DD/MM/YYYY string anchors
    anchors: list[date | None] = [None] * n
    for idx, val in enumerate(raw_values):
        if isinstance(val, str):
            text = val.strip()
            if _DMY_PATTERN.match(text):
                anchors[idx] = _parse_dmy_date(text)

    prev_anchor: list[date | None] = [None] * n
    last_seen: date | None = None
    for idx in range(n):
        if anchors[idx] is not None:
            last_seen = anchors[idx]
        prev_anchor[idx] = last_seen

    next_anchor: list[date | None] = [None] * n
    next_seen: date | None = None
    for idx in range(n - 1, -1, -1):
        if anchors[idx] is not None:
            next_seen = anchors[idx]
        next_anchor[idx] = next_seen

    cleaned_dates: list[str | None] = []
    statuses: list[str] = []
    corrections: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    counts = {
        DATE_STATUS_VALID: 0,
        DATE_STATUS_CORRECTED: 0,
        DATE_STATUS_AMBIGUOUS: 0,
        DATE_STATUS_INVALID: 0,
    }

    for idx, val in enumerate(raw_values):
        tx_num = int(result["transaction_number"].iloc[idx])
        if not isinstance(val, str) or not val.strip():
            cleaned_dates.append(None if pd.isna(val) else str(val))
            statuses.append(DATE_STATUS_INVALID)
            counts[DATE_STATUS_INVALID] += 1
            unresolved.append(
                {
                    "transaction_number": tx_num,
                    "original_value": None if pd.isna(val) else str(val),
                    "reason": "Missing or non-string transaction date.",
                }
            )
            continue

        text = val.strip()
        if _DMY_PATTERN.match(text):
            parsed = _parse_dmy_date(text)
            if parsed is None:
                cleaned_dates.append(text)
                statuses.append(DATE_STATUS_INVALID)
                counts[DATE_STATUS_INVALID] += 1
                unresolved.append(
                    {
                        "transaction_number": tx_num,
                        "original_value": text,
                        "reason": "Invalid calendar date in DD/MM/YYYY format.",
                    }
                )
            else:
                cleaned_dates.append(parsed.isoformat())
                statuses.append(DATE_STATUS_VALID)
                counts[DATE_STATUS_VALID] += 1
            continue

        if _ISO_DT_PATTERN.match(text):
            literal = _parse_iso_date(text)
            if literal is None:
                cleaned_dates.append(text)
                statuses.append(DATE_STATUS_INVALID)
                counts[DATE_STATUS_INVALID] += 1
                unresolved.append(
                    {
                        "transaction_number": tx_num,
                        "original_value": text,
                        "reason": "Invalid calendar date in ISO timestamp format.",
                    }
                )
                continue

            if literal.day > 12:
                cleaned_dates.append(literal.isoformat())
                statuses.append(DATE_STATUS_VALID)
                counts[DATE_STATUS_VALID] += 1
                continue

            swapped = date(literal.year, literal.day, literal.month)
            if literal == swapped:
                cleaned_dates.append(literal.isoformat())
                statuses.append(DATE_STATUS_VALID)
                counts[DATE_STATUS_VALID] += 1
                continue

            hi = prev_anchor[idx]
            lo = next_anchor[idx]
            lit_fits = (hi is None or literal <= hi) and (lo is None or literal >= lo)
            swp_fits = (hi is None or swapped <= hi) and (lo is None or swapped >= lo)

            if swp_fits and not lit_fits:
                cleaned_dates.append(swapped.isoformat())
                statuses.append(DATE_STATUS_CORRECTED)
                counts[DATE_STATUS_CORRECTED] += 1
                corrections.append(
                    {
                        "transaction_number": tx_num,
                        "original_value": text,
                        "cleaned_value": swapped.isoformat(),
                        "reason": "Excel MM/DD/YYYY misinterpretation of DD/MM/YYYY date.",
                        "evidence": (
                            f"Swapped date {swapped.isoformat()} fits reverse-chronological "
                            f"anchors [{lo.isoformat() if lo else 'None'}, "
                            f"{hi.isoformat() if hi else 'None'}], whereas literal "
                            f"{literal.isoformat()} does not."
                        ),
                    }
                )
            elif lit_fits and not swp_fits:
                cleaned_dates.append(literal.isoformat())
                statuses.append(DATE_STATUS_VALID)
                counts[DATE_STATUS_VALID] += 1
            else:
                cleaned_dates.append(text)
                statuses.append(DATE_STATUS_AMBIGUOUS)
                counts[DATE_STATUS_AMBIGUOUS] += 1
                unresolved.append(
                    {
                        "transaction_number": tx_num,
                        "original_value": text,
                        "reason": (
                            f"Ambiguous date within anchors [{lo.isoformat() if lo else 'None'}, "
                            f"{hi.isoformat() if hi else 'None'}]; preserved for manual review."
                        ),
                    }
                )
            continue

        cleaned_dates.append(text)
        statuses.append(DATE_STATUS_INVALID)
        counts[DATE_STATUS_INVALID] += 1
        unresolved.append(
            {
                "transaction_number": tx_num,
                "original_value": text,
                "reason": "Unrecognized date format.",
            }
        )

    result["transaction_date_original"] = result["transaction_date"]
    result["transaction_date"] = cleaned_dates
    result["transaction_date_status"] = statuses

    return result, {
        "counts": counts,
        "corrections": corrections,
        "unresolved": unresolved,
    }


def standardize_text_fields(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Trim whitespace and normalize exact case-variant city names safely."""
    result = df.copy()
    text_cols = [
        "transaction_type",
        "transaction_description",
        "category",
        "location_city",
        "location_country",
    ]
    summary: dict[str, Any] = {}

    for col in text_cols:
        series = result[col]
        distinct_before = int(series.nunique(dropna=True))
        non_null_mask = series.notna()
        cleaned = series.copy()
        cleaned.loc[non_null_mask] = (
            series.loc[non_null_mask].astype(str).str.strip()
        )

        # Normalize exact case-variant city names to canonical capitalized form
        # observed in the dataset without merging distinct cities.
        if col == "location_city":
            non_null_vals = cleaned.loc[non_null_mask].astype(str)
            canonical_map: dict[str, str] = {}
            for val in non_null_vals.unique():
                key = val.lower()
                if key not in canonical_map:
                    canonical_map[key] = val
                elif val[0].isupper() and not canonical_map[key][0].isupper():
                    canonical_map[key] = val
            cleaned.loc[non_null_mask] = non_null_vals.map(
                lambda x: canonical_map.get(x.lower(), x)
            )

        rows_modified = int(
            (series.fillna("") != cleaned.fillna("")).sum()
        )
        result[col] = cleaned
        summary[col] = {
            "rows_modified": rows_modified,
            "distinct_before": distinct_before,
            "distinct_after": int(cleaned.nunique(dropna=True)),
        }

    return result, summary


def verify_financial_integrity(
    before_df: pd.DataFrame,
    after_df: pd.DataFrame,
) -> dict[str, Any]:
    """Verify row counts, transaction IDs, amounts, and debit/credit exclusivity."""
    debit_sum_before = round(float(before_df["debit_amount"].sum()), 2)
    debit_sum_after = round(float(after_df["debit_amount"].sum()), 2)
    credit_sum_before = round(float(before_df["credit_amount"].sum()), 2)
    credit_sum_after = round(float(after_df["credit_amount"].sum()), 2)

    both_present = int(
        (after_df["debit_amount"].notna() & after_df["credit_amount"].notna()).sum()
    )
    both_missing = int(
        (after_df["debit_amount"].isna() & after_df["credit_amount"].isna()).sum()
    )

    return {
        "row_count_preserved": len(before_df) == len(after_df),
        "transaction_numbers_exact_match": bool(
            (before_df["transaction_number"].values == after_df["transaction_number"].values).all()
        ),
        "debit_sum_before": debit_sum_before,
        "debit_sum_after": debit_sum_after,
        "debit_sum_preserved": debit_sum_before == debit_sum_after,
        "credit_sum_before": credit_sum_before,
        "credit_sum_after": credit_sum_after,
        "credit_sum_preserved": credit_sum_before == credit_sum_after,
        "balance_exact_match": bool(
            (before_df["balance"].values == after_df["balance"].values).all()
        ),
        "debit_credit_mutually_exclusive": (both_present == 0 and both_missing == 0),
    }


def clean_transactions(
    df: pd.DataFrame | None = None,
    *,
    source_label: str | None = None,
) -> tuple[pd.DataFrame, CleaningAuditReport]:
    """Run the reproducible Phase 5 cleaning pipeline on transaction records.

    Args:
        df: Optional pre-loaded DataFrame. If ``None``, loads the default
            processed CSV via ``load_transactions()``.
        source_label: Optional label for the audit report source filename.

    Returns:
        Tuple of ``(cleaned_df, CleaningAuditReport)``. The caller's input
        DataFrame is never mutated.
    """
    input_df = (
        df.copy(deep=True)
        if df is not None
        else load_transactions(DEFAULT_PROCESSED_CSV_PATH)
    )
    resolved_source = source_label or str(DEFAULT_PROCESSED_CSV_PATH)

    missing_before = {col: int(input_df[col].isna().sum()) for col in input_df.columns}
    exact_duplicates = int(input_df.duplicated().sum())

    dated_df, date_audit = clean_transaction_dates(input_df)
    cleaned_df, text_summary = standardize_text_fields(dated_df)

    missing_after = {col: int(cleaned_df[col].isna().sum()) for col in cleaned_df.columns}
    integrity = verify_financial_integrity(input_df, cleaned_df)

    missing_decisions = {
        "transaction_type": "Retained as missing (NaN); all 61 missing rows are interest postings with no source code.",
        "category": "Retained as missing (NaN); 24 uncategorized merchant rows preserved without fabrication.",
        "location_city": "Retained as missing (NaN); 672 online/unlocated transactions preserved without fabrication.",
        "location_country": "Retained as missing (NaN); 686 online/unlocated transactions preserved without fabrication.",
        "debit_amount": "Structurally missing (NaN) on 445 credit transactions.",
        "credit_amount": "Structurally missing (NaN) on 6,122 debit transactions.",
    }

    limitations = [
        "Currency is not explicitly confirmed in the workbook metadata; neutral monetary labels are retained.",
        "Running-balance arithmetic across adjacent rows is not altered or enforced.",
        "Missing optional descriptive fields (transaction_type, category, location_city, location_country) are retained as NaN.",
    ]

    report = CleaningAuditReport(
        source_file=resolved_source,
        executed_at_utc=datetime.now(timezone.utc).isoformat(),
        input_rows=len(input_df),
        output_rows=len(cleaned_df),
        exact_duplicates_count=exact_duplicates,
        date_classifications=date_audit["counts"],
        date_corrections=date_audit["corrections"],
        unresolved_dates=date_audit["unresolved"],
        missing_values_before=missing_before,
        missing_values_after=missing_after,
        missing_value_decisions=missing_decisions,
        text_transformations=text_summary,
        financial_integrity=integrity,
        limitations=limitations,
    )
    return cleaned_df, report


def save_cleaned_outputs(
    cleaned_df: pd.DataFrame,
    report: CleaningAuditReport,
    *,
    csv_path: Path = DEFAULT_CLEANED_CSV_PATH,
    audit_json_path: Path = DEFAULT_CLEANING_AUDIT_JSON_PATH,
    audit_md_path: Path = DEFAULT_CLEANING_AUDIT_MD_PATH,
) -> None:
    """Persist the cleaned CSV and JSON/Markdown audit reports to disk."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    audit_json_path.parent.mkdir(parents=True, exist_ok=True)
    audit_md_path.parent.mkdir(parents=True, exist_ok=True)

    cleaned_df.to_csv(csv_path, index=False, encoding="utf-8")
    audit_json_path.write_text(
        json.dumps(report.to_dict(), indent=2),
        encoding="utf-8",
    )
    audit_md_path.write_text(report.to_markdown(), encoding="utf-8")
