"""Unit, integration, and Streamlit AppTest tests for the Phase 10 dashboard."""

from datetime import date
from pathlib import Path
import pytest

import app.streamlit_app as streamlit_app
from app.components.dashboard_data import (
    compute_dashboard_views,
    filter_debit_transactions,
    get_filter_bounds,
    load_cleaned_transactions,
    load_report_artifacts,
    sanitize_markdown_preview,
)
from expense_tracker.data_loader import DataLoadError


def test_load_cleaned_transactions_and_missing_file(tmp_path: Path) -> None:
    """Dashboard loader should read the cleaned CSV and raise on missing files."""
    df = load_cleaned_transactions()
    assert df.shape == (6567, 13)

    with pytest.raises(DataLoadError):
        load_cleaned_transactions(tmp_path / "missing.csv")


def test_filter_bounds_and_filtering_reconcile_real_data() -> None:
    """Verify date bounds, category filtering, Uncategorized, and empty handling."""
    df = load_cleaned_transactions()
    snapshot = df.copy(deep=True)

    bounds = get_filter_bounds(df)
    assert bounds["min_date"] == date(2015, 7, 27)
    assert bounds["max_date"] == date(2022, 7, 25)
    assert bounds["total_debit_rows"] == 6122
    assert bounds["total_credit_rows"] == 445
    assert "Uncategorized" in bounds["categories"]

    # Unfiltered debit views reconcile to 511,178.92
    all_debits = filter_debit_transactions(df)
    views = compute_dashboard_views(all_debits)
    assert df.equals(snapshot)
    assert views["is_empty"] is False
    assert views["total_outflow"] == 511178.92
    assert views["transaction_count"] == 6122
    assert views["active_categories"] == 27
    assert views["uncategorized_count"] == 24

    # Filter to Uncategorized only
    uncat_debits = filter_debit_transactions(df, selected_categories=["Uncategorized"])
    uncat_views = compute_dashboard_views(uncat_debits)
    assert uncat_views["transaction_count"] == 24
    assert uncat_views["total_outflow"] == 1851.20

    # Filter to March 2020 only
    mar20 = filter_debit_transactions(
        df, start_date=date(2020, 3, 1), end_date=date(2020, 3, 31)
    )
    mar20_views = compute_dashboard_views(mar20)
    assert mar20_views["total_outflow"] == 106341.03

    # Empty selection returns graceful empty view
    empty_debits = filter_debit_transactions(df, selected_categories=[])
    empty_views = compute_dashboard_views(empty_debits)
    assert empty_views["is_empty"] is True
    assert empty_views["transaction_count"] == 0


def test_load_report_artifacts_present_and_missing(tmp_path: Path) -> None:
    """Report artifact helper loads existing reports and returns None if absent."""
    real_artifacts = load_report_artifacts()
    assert real_artifacts["markdown_text"] is not None
    assert "Akash Das" in real_artifacts["markdown_text"]
    assert real_artifacts["pdf_bytes"] is not None
    assert real_artifacts["pdf_bytes"].startswith(b"%PDF-")

    missing_artifacts = load_report_artifacts(
        markdown_path=tmp_path / "none.md",
        pdf_path=tmp_path / "none.pdf",
    )
    assert missing_artifacts["markdown_text"] is None
    assert missing_artifacts["pdf_bytes"] is None


def test_streamlit_app_module_and_empty_filter_smoke(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify streamlit_app.main() executes both populated and empty-filter paths."""
    recorded = {"metrics": [], "warnings": [], "charts": 0, "downloads": 0}

    class _Ctx:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class _Col:
        def metric(self, label, value, **kwargs):
            recorded["metrics"].append((label, value))

        def download_button(self, **kwargs):
            recorded["downloads"] += 1

        def warning(self, msg):
            recorded["warnings"].append(msg)

    class _FakeSidebar:
        def __init__(self, selected):
            self._selected = selected

        def header(self, *args, **kwargs):
            pass

        def date_input(self, label, value, **kwargs):
            return value

        def multiselect(self, label, options, default, **kwargs):
            return self._selected

        def info(self, *args, **kwargs):
            pass

        def error(self, *args, **kwargs):
            pass

    def _run_with_selection(selected_cats):
        recorded["metrics"].clear()
        recorded["warnings"].clear()
        recorded["charts"] = 0
        recorded["downloads"] = 0

        monkeypatch.setattr(streamlit_app.st, "set_page_config", lambda **kw: None)
        monkeypatch.setattr(streamlit_app.st, "title", lambda *a, **kw: None)
        monkeypatch.setattr(streamlit_app.st, "caption", lambda *a, **kw: None)
        monkeypatch.setattr(streamlit_app.st, "subheader", lambda *a, **kw: None)
        monkeypatch.setattr(streamlit_app.st, "markdown", lambda *a, **kw: None)
        monkeypatch.setattr(streamlit_app.st, "expander", lambda *a, **kw: _Ctx())
        monkeypatch.setattr(streamlit_app.st, "columns", lambda n: [_Col() for _ in range(n)])
        monkeypatch.setattr(streamlit_app.st, "tabs", lambda names: [_Ctx() for _ in names])
        monkeypatch.setattr(
            streamlit_app.st,
            "plotly_chart",
            lambda *a, **kw: recorded.__setitem__("charts", recorded["charts"] + 1),
        )
        monkeypatch.setattr(streamlit_app.st, "dataframe", lambda *a, **kw: None)
        monkeypatch.setattr(
            streamlit_app.st,
            "warning",
            lambda msg: recorded["warnings"].append(msg),
        )
        monkeypatch.setattr(streamlit_app.st, "sidebar", _FakeSidebar(selected_cats))
        monkeypatch.setattr(
            streamlit_app,
            "_cached_load_transactions",
            lambda: load_cleaned_transactions(),
        )
        streamlit_app.main()

    bounds = get_filter_bounds(load_cleaned_transactions())
    _run_with_selection(bounds["categories"])
    assert len(recorded["metrics"]) == 7
    assert recorded["metrics"][0][1] == "511,178.92"
    assert recorded["metrics"][1][1] == "6,122"
    assert recorded["metrics"][4] == ("Top 3 Concentration", "52.62%")
    assert recorded["metrics"][5] == ("Capital & Savings Share", "46.81%")
    assert recorded["metrics"][6] == ("Median Monthly Outflow", "4,213.62")
    assert recorded["charts"] == 4
    assert recorded["downloads"] == 2
    assert recorded["warnings"] == []

    # Empty category selection triggers graceful warning
    _run_with_selection([])
    assert len(recorded["warnings"]) == 1
    assert "No debit transactions match" in recorded["warnings"][0]


def test_sanitize_markdown_preview_preserves_download_and_removes_broken_links() -> None:
    """Preview helper replaces relative chart links while raw download remains intact."""
    artifacts = load_report_artifacts()
    raw_md = artifacts["markdown_text"]
    assert raw_md is not None
    assert "../outputs/charts/CATEGORY_EXPENSE_BAR.png" in raw_md

    preview_md = sanitize_markdown_preview(raw_md)
    assert "../outputs/charts/" not in preview_md
    assert "view interactively in the dashboard tabs" in preview_md


def test_streamlit_app_missing_data_error_stops_cleanly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When loading fails with DataLoadError, main() calls st.error and st.stop."""

    class _StopCalled(RuntimeError):
        pass

    errors: list[str] = []
    monkeypatch.setattr(streamlit_app.st, "set_page_config", lambda **kw: None)
    monkeypatch.setattr(streamlit_app.st, "title", lambda *a, **kw: None)
    monkeypatch.setattr(streamlit_app.st, "caption", lambda *a, **kw: None)
    monkeypatch.setattr(streamlit_app.st, "error", lambda msg: errors.append(msg))

    def _raise_stop() -> None:
        raise _StopCalled()

    monkeypatch.setattr(streamlit_app.st, "stop", _raise_stop)
    monkeypatch.setattr(
        streamlit_app,
        "_cached_load_transactions",
        lambda: (_ for _ in ()).throw(DataLoadError("missing cleaned csv")),
    )

    with pytest.raises(_StopCalled):
        streamlit_app.main()

    assert len(errors) == 1
    assert "Unable to load cleaned transaction data" in errors[0]


def test_streamlit_app_invalid_date_range_stops_cleanly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When start_date > end_date, main() calls st.sidebar.error and st.stop."""

    class _StopCalled(RuntimeError):
        pass

    class _Ctx:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    sidebar_errors: list[str] = []

    class _BadDateSidebar:
        def header(self, *args, **kwargs):
            pass

        def date_input(self, label, value, **kwargs):
            return (date(2022, 5, 10), date(2022, 5, 1))

        def error(self, msg):
            sidebar_errors.append(msg)

    monkeypatch.setattr(streamlit_app.st, "set_page_config", lambda **kw: None)
    monkeypatch.setattr(streamlit_app.st, "title", lambda *a, **kw: None)
    monkeypatch.setattr(streamlit_app.st, "caption", lambda *a, **kw: None)
    monkeypatch.setattr(streamlit_app.st, "markdown", lambda *a, **kw: None)
    monkeypatch.setattr(streamlit_app.st, "expander", lambda *a, **kw: _Ctx())
    monkeypatch.setattr(streamlit_app.st, "sidebar", _BadDateSidebar())
    monkeypatch.setattr(
        streamlit_app.st,
        "stop",
        lambda: (_ for _ in ()).throw(_StopCalled()),
    )
    monkeypatch.setattr(
        streamlit_app,
        "_cached_load_transactions",
        lambda: load_cleaned_transactions(),
    )

    with pytest.raises(_StopCalled):
        streamlit_app.main()

    assert sidebar_errors == ["Start date must be on or before end date."]
