"""Unit and integration tests for Phase 8 data visualization."""

from pathlib import Path
import pandas as pd
from PIL import Image
import pytest

from expense_tracker.config import (
    CHART_FILENAMES,
    DEFAULT_MONTHLY_CATEGORY_CSV_PATH,
    DEFAULT_MONTHLY_SUMMARY_CSV_PATH,
    OUTPUTS_CHARTS_DIR,
)
from expense_tracker.visualization import (
    VisualizationError,
    generate_all_charts,
    plot_category_distribution,
    plot_category_expense_bar,
    plot_month_over_month_change,
    plot_monthly_category_trend,
    plot_monthly_expense_trend,
    plot_monthly_transaction_volume,
    plot_top_five_categories,
    prepare_monthly_category_pivot,
)


def _sample_category_summary() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"category": "Bills", "total_amount": 200.0, "percentage_share": 20.0},
            {"category": "Investment", "total_amount": 500.0, "percentage_share": 50.0},
            {"category": "Groceries", "total_amount": 150.0, "percentage_share": 15.0},
            {"category": "Travel", "total_amount": 80.0, "percentage_share": 8.0},
            {"category": "Cash", "total_amount": 50.0, "percentage_share": 5.0},
            {"category": "Others", "total_amount": 20.0, "percentage_share": 2.0},
        ]
    )


def _sample_monthly_summary() -> pd.DataFrame:
    # Unsorted order to verify chronological sorting inside chart functions
    return pd.DataFrame(
        [
            {
                "year_month": "2022-03",
                "total_amount": 300.0,
                "transaction_count": 5,
                "mom_change": 150.0,
            },
            {
                "year_month": "2022-01",
                "total_amount": 200.0,
                "transaction_count": 3,
                "mom_change": float("nan"),
            },
            {
                "year_month": "2022-02",
                "total_amount": 150.0,
                "transaction_count": 4,
                "mom_change": -50.0,
            },
        ]
    )


def _sample_monthly_category_summary() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"year_month": "2022-01", "category": "Investment", "total_amount": 120.0},
            {"year_month": "2022-01", "category": "Bills", "total_amount": 50.0},
            {"year_month": "2022-01", "category": "Groceries", "total_amount": 30.0},
            {"year_month": "2022-02", "category": "Investment", "total_amount": 90.0},
            {"year_month": "2022-02", "category": "Bills", "total_amount": 40.0},
            {"year_month": "2022-02", "category": "Others", "total_amount": 20.0},
        ]
    )


def _assert_valid_png(path: Path) -> None:
    assert path.exists()
    assert path.stat().st_size > 0
    with Image.open(path) as im:
        assert im.format == "PNG"
        assert im.size[0] > 100 and im.size[1] > 100


def test_generate_all_charts_creates_valid_pngs_in_tmp(tmp_path: Path) -> None:
    """All seven charts should render cleanly into a nested output directory."""
    nested_dir = tmp_path / "nested" / "charts"
    paths = generate_all_charts(
        _sample_category_summary(),
        _sample_monthly_summary(),
        _sample_monthly_category_summary(),
        output_dir=nested_dir,
    )
    assert set(paths.keys()) == set(CHART_FILENAMES)
    for path in paths.values():
        _assert_valid_png(path)


def test_individual_chart_functions_and_mom_nan_handling(tmp_path: Path) -> None:
    """Verify each chart function individually, including NaN MoM omission."""
    cat_df = _sample_category_summary()
    mon_df = _sample_monthly_summary()
    mc_df = _sample_monthly_category_summary()

    _assert_valid_png(plot_category_expense_bar(cat_df, tmp_path / "bar.png"))
    _assert_valid_png(
        plot_category_distribution(cat_df, tmp_path / "dist.png", top_n_labels=3)
    )
    _assert_valid_png(plot_top_five_categories(cat_df, tmp_path / "top5.png"))
    _assert_valid_png(plot_monthly_expense_trend(mon_df, tmp_path / "trend.png"))
    _assert_valid_png(plot_monthly_transaction_volume(mon_df, tmp_path / "vol.png"))
    _assert_valid_png(
        plot_monthly_category_trend(mc_df, tmp_path / "mcat.png", top_n=2)
    )
    _assert_valid_png(plot_month_over_month_change(mon_df, tmp_path / "mom.png"))


def test_empty_and_missing_column_validation(tmp_path: Path) -> None:
    """Empty DataFrames, missing columns, and all-NaN MoM must raise clear errors."""
    with pytest.raises(VisualizationError, match="empty"):
        plot_category_expense_bar(pd.DataFrame(), tmp_path / "x.png")

    with pytest.raises(VisualizationError, match="missing required column"):
        plot_top_five_categories(pd.DataFrame([{"category": "A"}]), tmp_path / "x.png")

    with pytest.raises(VisualizationError, match="missing required column"):
        plot_monthly_expense_trend(pd.DataFrame([{"year_month": "2022-01"}]), tmp_path / "x.png")

    all_nan_mom = pd.DataFrame(
        [{"year_month": "2022-01", "mom_change": float("nan")}]
    )
    with pytest.raises(VisualizationError, match="No defined month-over-month"):
        plot_month_over_month_change(all_nan_mom, tmp_path / "x.png")

    with pytest.raises(ValueError, match="at least 1"):
        plot_monthly_category_trend(
            _sample_monthly_category_summary(), tmp_path / "x.png", top_n=0
        )


def test_real_generated_charts_exist_and_are_valid_pngs() -> None:
    """Verify all seven default PNGs generated by main.py exist and are valid."""
    for name in CHART_FILENAMES:
        _assert_valid_png(OUTPUTS_CHARTS_DIR / name)


def test_sparse_monthly_category_pivot_zero_fills_and_reconciles(tmp_path: Path) -> None:
    """Single-month categories must be zero-filled (no NaNs) and preserve monthly totals."""
    sparse_df = pd.DataFrame(
        [
            {"year_month": "2022-01", "category": "Bills", "total_amount": 100.0},
            {"year_month": "2022-01", "category": "Groceries", "total_amount": 50.0},
            {"year_month": "2022-02", "category": "OneOffTransfer", "total_amount": 500.0},
            {"year_month": "2022-02", "category": "Bills", "total_amount": 80.0},
            {"year_month": "2022-03", "category": "Groceries", "total_amount": 60.0},
        ]
    )
    pivot_1, selected_1 = prepare_monthly_category_pivot(sparse_df, top_n=2)
    pivot_2, selected_2 = prepare_monthly_category_pivot(sparse_df, top_n=2)

    assert pivot_1.equals(pivot_2)
    assert selected_1 == selected_2 == ["OneOffTransfer", "Bills"]
    assert not pivot_1.isna().any().any()
    assert pivot_1["OneOffTransfer"].tolist() == [0.0, 500.0, 0.0]
    assert pivot_1["Other Categories"].tolist() == [50.0, 0.0, 60.0]
    assert pivot_1.sum(axis=1).tolist() == [150.0, 580.0, 60.0]
    _assert_valid_png(
        plot_monthly_category_trend(sparse_df, tmp_path / "sparse.png", top_n=2)
    )


def test_real_account_transfer_visible_at_2020_03_and_reconciles() -> None:
    """Regression test: Account transfer at 2020-03 (84,000.00) must not be NaN-dropped."""
    mc_df = pd.read_csv(DEFAULT_MONTHLY_CATEGORY_CSV_PATH)
    m_df = pd.read_csv(DEFAULT_MONTHLY_SUMMARY_CSV_PATH).sort_values("year_month")

    pivot, selected = prepare_monthly_category_pivot(mc_df, top_n=5)
    assert "Account transfer" in selected
    assert not pivot.isna().any().any()
    assert float(pivot.loc["2020-03", "Account transfer"]) == 84000.0
    assert (pivot.drop(index="2020-03")["Account transfer"] == 0.0).all()

    # Every month's sum across top 5 + Other Categories reconciles to monthly_expense_summary.csv
    expected_totals = m_df.set_index("year_month")["total_amount"]
    max_diff = float((pivot.sum(axis=1) - expected_totals).abs().max())
    assert max_diff < 1e-6
