"""Unit and integration tests for Phase 9 report generation (Markdown and PDF)."""

import json
from pathlib import Path
import pandas as pd
import pytest

from expense_tracker.config import (
    CHART_FILENAMES,
    DEFAULT_FINAL_REPORT_MD_PATH,
    DEFAULT_FINAL_REPORT_PDF_PATH,
)
from expense_tracker.report_generator import (
    ReportGenerationError,
    generate_reports,
    load_report_inputs,
)
from expense_tracker.visualization import generate_all_charts


def _create_synthetic_report_inputs(base: Path) -> dict[str, Path]:
    """Create minimal valid summary CSVs, JSONs, and 7 PNGs inside ``base``."""
    summaries = base / "summaries"
    charts = base / "charts"
    reports = base / "reports"
    summaries.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)

    cat_df = pd.DataFrame(
        [
            {
                "rank": 1,
                "category": "Investment",
                "transaction_count": 2,
                "total_amount": 300.0,
                "average_amount": 150.0,
                "min_amount": 100.0,
                "max_amount": 200.0,
                "percentage_share": 75.0,
            },
            {
                "rank": 2,
                "category": "Uncategorized",
                "transaction_count": 1,
                "total_amount": 100.0,
                "average_amount": 100.0,
                "min_amount": 100.0,
                "max_amount": 100.0,
                "percentage_share": 25.0,
            },
        ]
    )
    mon_df = pd.DataFrame(
        [
            {
                "year_month": "2022-01",
                "transaction_count": 2,
                "total_amount": 150.0,
                "average_amount": 75.0,
                "min_amount": 50.0,
                "max_amount": 100.0,
                "previous_month_total": float("nan"),
                "mom_change": float("nan"),
                "mom_pct_change": float("nan"),
            },
            {
                "year_month": "2022-02",
                "transaction_count": 1,
                "total_amount": 250.0,
                "average_amount": 250.0,
                "min_amount": 250.0,
                "max_amount": 250.0,
                "previous_month_total": 150.0,
                "mom_change": 100.0,
                "mom_pct_change": 66.6667,
            },
        ]
    )
    mc_df = pd.DataFrame(
        [
            {"year_month": "2022-01", "category": "Investment", "total_amount": 150.0},
            {"year_month": "2022-02", "category": "Investment", "total_amount": 150.0},
            {"year_month": "2022-02", "category": "Uncategorized", "total_amount": 100.0},
        ]
    )

    cat_csv = summaries / "category_expense_summary.csv"
    mon_csv = summaries / "monthly_expense_summary.csv"
    cat_df.to_csv(cat_csv, index=False)
    mon_df.to_csv(mon_csv, index=False)

    cat_json = summaries / "category_analysis_report.json"
    cat_json.write_text(
        json.dumps(
            {
                "metadata": {
                    "total_input_rows": 4,
                    "total_debit_transactions": 3,
                    "excluded_non_debit_transactions": 1,
                    "total_categories": 2,
                    "uncategorized_label": "Uncategorized",
                    "uncategorized_transactions": 1,
                    "overall_debit_total": 400.0,
                    "category_sum_total": 400.0,
                    "reconciliation_diff": 0.0,
                    "percentage_sum": 100.0,
                    "currency_note": "Currency unconfirmed",
                }
            }
        ),
        encoding="utf-8",
    )

    mon_json = summaries / "monthly_trend_report.json"
    mon_json.write_text(
        json.dumps(
            {
                "metadata": {
                    "first_month": "2022-01",
                    "last_month": "2022-02",
                    "months_analyzed": 2,
                    "average_monthly_outflow": 200.0,
                    "highest_outflow_month": "2022-02",
                    "highest_outflow_amount": 250.0,
                    "lowest_outflow_month": "2022-01",
                    "lowest_outflow_amount": 150.0,
                    "highest_volume_month": "2022-01",
                    "highest_volume_count": 2,
                    "reconciliation_diff": 0.0,
                    "category_reconciliation_diff": 0.0,
                }
            }
        ),
        encoding="utf-8",
    )

    audit_json = reports / "data_cleaning_audit.json"
    audit_json.write_text(
        json.dumps(
            {
                "input_rows": 4,
                "date_classifications": {
                    "valid_as_is": 3,
                    "corrected_with_evidence": 1,
                    "ambiguous_unresolved": 0,
                    "invalid_or_missing": 0,
                },
            }
        ),
        encoding="utf-8",
    )

    generate_all_charts(cat_df, mon_df, mc_df, output_dir=charts)

    return {
        "cat_csv": cat_csv,
        "cat_json": cat_json,
        "mon_csv": mon_csv,
        "mon_json": mon_json,
        "audit_json": audit_json,
        "charts_dir": charts,
        "md_out": reports / "EXPENSE_REPORT.md",
        "pdf_out": reports / "EXPENSE_REPORT.pdf",
    }


def test_generate_reports_synthetic_markdown_and_pdf(tmp_path: Path) -> None:
    """Verify Markdown sections, chart links, attribution, neutral currency, and PDF."""
    paths = _create_synthetic_report_inputs(tmp_path)
    out = generate_reports(
        category_csv_path=paths["cat_csv"],
        category_json_path=paths["cat_json"],
        monthly_csv_path=paths["mon_csv"],
        monthly_json_path=paths["mon_json"],
        cleaning_audit_json_path=paths["audit_json"],
        charts_dir=paths["charts_dir"],
        markdown_path=paths["md_out"],
        pdf_path=paths["pdf_out"],
    )

    md_text = out["markdown"].read_text(encoding="utf-8")
    assert "Akash Das" in md_text
    assert "10.17632/dnxtg6n4rv.1" in md_text
    assert "CC BY 4.0" in md_text
    assert "Robert Laramee" in md_text
    assert "Currency Unconfirmed" in md_text
    assert "GBP" not in md_text.replace("NON-GBP", "")
    assert "Uncategorized" in md_text
    for name in CHART_FILENAMES:
        assert f"../charts/{name}" in md_text

    pdf_bytes = out["pdf"].read_bytes()
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 10000


def test_missing_inputs_and_missing_chart_raise_report_error(tmp_path: Path) -> None:
    """Missing summary files or chart PNGs must raise ReportGenerationError."""
    paths = _create_synthetic_report_inputs(tmp_path)

    # Remove one chart PNG
    (paths["charts_dir"] / CHART_FILENAMES[0]).unlink()
    with pytest.raises(ReportGenerationError, match="chart image"):
        load_report_inputs(
            category_csv_path=paths["cat_csv"],
            category_json_path=paths["cat_json"],
            monthly_csv_path=paths["mon_csv"],
            monthly_json_path=paths["mon_json"],
            cleaning_audit_json_path=paths["audit_json"],
            charts_dir=paths["charts_dir"],
        )

    # Missing summary CSV
    paths["cat_csv"].unlink()
    with pytest.raises(ReportGenerationError, match="category summary CSV"):
        generate_reports(
            category_csv_path=paths["cat_csv"],
            category_json_path=paths["cat_json"],
            monthly_csv_path=paths["mon_csv"],
            monthly_json_path=paths["mon_json"],
            cleaning_audit_json_path=paths["audit_json"],
            charts_dir=paths["charts_dir"],
            markdown_path=paths["md_out"],
            pdf_path=paths["pdf_out"],
        )


def test_real_generated_reports_exist_and_valid() -> None:
    """Verify default EXPENSE_REPORT.md and EXPENSE_REPORT.pdf generated by main.py."""
    assert DEFAULT_FINAL_REPORT_MD_PATH.exists()
    assert DEFAULT_FINAL_REPORT_PDF_PATH.exists()

    md_text = DEFAULT_FINAL_REPORT_MD_PATH.read_text(encoding="utf-8")
    assert "511,178.92" in md_text
    assert "6,122" in md_text
    assert "2020-03" in md_text
    assert "106,341.03" in md_text
    for name in CHART_FILENAMES:
        assert f"../outputs/charts/{name}" in md_text

    pdf_bytes = DEFAULT_FINAL_REPORT_PDF_PATH.read_bytes()
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 50000
