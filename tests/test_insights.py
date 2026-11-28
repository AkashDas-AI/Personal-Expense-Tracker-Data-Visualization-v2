"""Unit and integration tests for Phase 11 insights and interpretation."""

import json
from pathlib import Path
import pandas as pd
import pytest

from expense_tracker.analytics import (
    calculate_category_summary,
    calculate_monthly_trend_summary,
)
from expense_tracker.config import (
    DEFAULT_CLEANED_CSV_PATH,
    DEFAULT_INSIGHTS_JSON_PATH,
    DEFAULT_INSIGHTS_MD_PATH,
)
from expense_tracker.insights import (
    InsightsError,
    compute_category_concentration,
    compute_category_persistence,
    compute_frequency_and_large_transactions,
    compute_monthly_variability,
    generate_insights_summary,
    render_insights_markdown,
    save_insights_outputs,
)


def _synthetic_insights_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "transaction_number": 1,
                "transaction_date": "2022-01-10",
                "transaction_direction": "debit",
                "debit_amount": 100.0,
                "credit_amount": float("nan"),
                "category": "Investment",
            },
            {
                "transaction_number": 2,
                "transaction_date": "2022-01-20",
                "transaction_direction": "debit",
                "debit_amount": 50.0,
                "credit_amount": float("nan"),
                "category": None,
            },
            {
                "transaction_number": 3,
                "transaction_date": "2022-02-05",
                "transaction_direction": "debit",
                "debit_amount": 250.0,
                "credit_amount": float("nan"),
                "category": "Bills",
            },
            {
                "transaction_number": 4,
                "transaction_date": "2022-03-15",
                "transaction_direction": "debit",
                "debit_amount": 600.0,
                "credit_amount": float("nan"),
                "category": "Account transfer",
            },
            {
                "transaction_number": 5,
                "transaction_date": "2022-03-20",
                "transaction_direction": "credit",
                "debit_amount": float("nan"),
                "credit_amount": 1000.0,
                "category": "Paycheck",
            },
        ]
    )


def test_synthetic_insights_calculations_and_determinism(tmp_path: Path) -> None:
    """Verify concentration, variability, frequency, persistence, and determinism."""
    df = _synthetic_insights_df()
    cat_df, _ = calculate_category_summary(df)
    mon_df, mc_df, _ = calculate_monthly_trend_summary(df)

    insights_1 = generate_insights_summary(df, cat_df, mon_df, mc_df)
    insights_2 = generate_insights_summary(df, cat_df, mon_df, mc_df)
    assert insights_1 == insights_2

    obs = insights_1["observed_and_calculated"]
    conc = obs["category_concentration"]
    assert conc["total_debit_outflows"] == 1000.0
    assert conc["percentage_sum"] == pytest.approx(100.0)
    assert conc["top_1_category"] == "Account transfer"
    assert conc["top_1_share_pct"] == 60.0
    assert conc["top_3_share_pct"] == 95.0
    assert conc["capital_savings_total"] == 700.0
    assert conc["capital_savings_share_pct"] == 70.0
    assert conc["uncategorized_count"] == 1
    assert conc["uncategorized_total"] == 50.0
    assert conc["uncategorized_share_pct"] == 5.0

    var = obs["monthly_variability"]
    assert var["months_analyzed"] == 3
    assert var["highest_outflow_month"] == "2022-03"
    assert var["lowest_outflow_month"] == "2022-01"
    assert var["median_monthly_outflow"] == 250.0

    freq = obs["frequency_and_large_transactions"]
    assert freq["total_debit_transactions"] == 4
    assert freq["excluded_credit_transactions"] == 1
    assert freq["largest_debit_transactions"][0]["transaction_number"] == 4
    assert freq["largest_debit_transactions"][0]["debit_amount"] == 600.0

    pers = obs["category_persistence"]
    assert pers["total_months_observed"] == 3
    assert "Account transfer" in pers["single_month_categories"]

    md_text = render_insights_markdown(insights_1)
    assert "Currency Unconfirmed" in md_text
    assert "GBP" not in md_text
    assert "Correlation does not imply causation" in md_text

    saved = save_insights_outputs(
        insights_1,
        json_path=tmp_path / "insights.json",
        md_path=tmp_path / "INSIGHTS.md",
    )
    assert saved["json"].exists() and saved["markdown"].exists()
    assert json.loads(saved["json"].read_text(encoding="utf-8")) == insights_1


def test_insights_invalid_inputs_raise_insights_error() -> None:
    """Empty or missing-column inputs must raise InsightsError."""
    with pytest.raises(InsightsError, match="empty"):
        compute_category_concentration(pd.DataFrame())

    with pytest.raises(InsightsError, match="missing required column"):
        compute_monthly_variability(pd.DataFrame([{"year_month": "2022-01"}]))

    with pytest.raises(InsightsError, match="total_months"):
        compute_category_persistence(
            pd.DataFrame([{"year_month": "2022-01", "category": "A", "total_amount": 10.0}]),
            total_months=0,
        )

    with pytest.raises(InsightsError, match="empty"):
        compute_frequency_and_large_transactions(
            _synthetic_insights_df(), pd.DataFrame()
        )


def test_real_dataset_insights_and_generated_outputs() -> None:
    """Verify Phase 11 insights against the real cleaned CSV and generated artifacts."""
    cleaned_df = pd.read_csv(DEFAULT_CLEANED_CSV_PATH)
    cat_df, _ = calculate_category_summary(cleaned_df)
    mon_df, mc_df, _ = calculate_monthly_trend_summary(cleaned_df)

    insights = generate_insights_summary(cleaned_df, cat_df, mon_df, mc_df)
    obs = insights["observed_and_calculated"]
    conc = obs["category_concentration"]
    var = obs["monthly_variability"]
    freq = obs["frequency_and_large_transactions"]

    assert conc["total_debit_outflows"] == 511178.92
    assert conc["top_3_share_pct"] == 52.62
    assert conc["top_5_share_pct"] == 66.50
    assert conc["top_10_share_pct"] == 87.90
    assert conc["capital_savings_total"] == 239297.84
    assert conc["capital_savings_share_pct"] == 46.81
    assert conc["uncategorized_count"] == 24
    assert conc["uncategorized_total"] == 1851.20

    assert var["months_analyzed"] == 85
    assert var["mean_monthly_outflow"] == 6013.87
    assert var["median_monthly_outflow"] == 4213.62
    assert var["highest_outflow_month"] == "2020-03"
    assert var["highest_outflow_amount"] == 106341.03
    assert var["lowest_outflow_month"] == "2015-07"
    assert var["lowest_outflow_amount"] == 1485.87
    assert var["highest_volume_month"] == "2019-08"
    assert var["highest_volume_count"] == 122

    assert freq["pearson_corr_count_vs_total_all_months"] == 0.0335
    assert freq["pearson_corr_count_vs_total_excl_peak"] == 0.3876
    assert freq["largest_debit_transactions"][0]["transaction_number"] == 2713
    assert freq["largest_debit_transactions"][0]["debit_amount"] == 84000.00

    assert DEFAULT_INSIGHTS_JSON_PATH.exists()
    assert DEFAULT_INSIGHTS_MD_PATH.exists()
