"""Interactive Streamlit dashboard for Personal Expense Tracker with Data Visualization.

Author: Akash Das
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
for path_str in (str(PROJECT_ROOT), str(SRC_DIR)):
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from app.components.dashboard_data import (  # noqa: E402
    compute_dashboard_views,
    filter_debit_transactions,
    get_filter_bounds,
    load_cleaned_transactions,
    load_report_artifacts,
    sanitize_markdown_preview,
)
from expense_tracker.config import DEFAULT_CLEANED_CSV_PATH  # noqa: E402
from expense_tracker.data_loader import DataLoadError  # noqa: E402
from expense_tracker.insights import generate_insights_summary  # noqa: E402
from expense_tracker.visualization import prepare_monthly_category_pivot  # noqa: E402


@st.cache_data(show_spinner=False)
def _cached_load_transactions():
    return load_cleaned_transactions(DEFAULT_CLEANED_CSV_PATH)


def main() -> None:
    """Render the interactive Streamlit dashboard."""
    st.set_page_config(
        page_title="Personal Expense Tracker | Akash Das",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("Personal Expense Tracker with Data Visualization")
    st.caption(
        "Author: **Akash Das** | Dataset: MoneyData – Bank Transactions Dataset "
        "(DOI: `10.17632/dnxtg6n4rv.1`, CC BY 4.0) | "
        "Monetary Basis: **Categorized Debit Outflows (Currency Unconfirmed — Neutral Units)**"
    )

    try:
        df = _cached_load_transactions()
        bounds = get_filter_bounds(df)
    except (DataLoadError, ValueError) as exc:
        st.error(
            f"Unable to load cleaned transaction data from `{DEFAULT_CLEANED_CSV_PATH}`: {exc}\n\n"
            "Run `python main.py` from the repository root to generate the cleaned dataset and summaries."
        )
        st.stop()

    with st.expander("Analytical Scope & Interpretation Notes", expanded=False):
        st.markdown(
            "- **Categorized Debit Outflows vs. Consumption:** Analysis covers debit transactions only "
            f"(`{bounds['total_debit_rows']:,}` debits; `{bounds['total_credit_rows']:,}` credits excluded). "
            "Categories such as `Investment`, `Account transfer`, and `Savings` represent capital or savings "
            "movements rather than ordinary consumption spending.\n"
            "- **Unconfirmed Currency:** The source workbook does not confirm a currency unit; all amounts "
            "are displayed in neutral monetary units without currency symbols.\n"
            "- **Uncategorized Transactions:** Missing source categories are grouped as `Uncategorized` for "
            "reporting without altering underlying records."
        )

    # Sidebar filters
    st.sidebar.header("Filters")
    date_selection = st.sidebar.date_input(
        "Transaction Date Range",
        value=(bounds["min_date"], bounds["max_date"]),
        min_value=bounds["min_date"],
        max_value=bounds["max_date"],
    )

    if isinstance(date_selection, tuple) and len(date_selection) == 2:
        start_date, end_date = date_selection
    else:
        start_date = bounds["min_date"]
        end_date = bounds["max_date"]

    if start_date > end_date:
        st.sidebar.error("Start date must be on or before end date.")
        st.stop()

    selected_categories = st.sidebar.multiselect(
        "Categories",
        options=bounds["categories"],
        default=bounds["categories"],
    )
    st.sidebar.info(
        f"Showing debit outflows only (`{bounds['total_credit_rows']:,}` credit rows excluded)."
    )

    filtered_df = filter_debit_transactions(
        df,
        start_date=start_date,
        end_date=end_date,
        selected_categories=selected_categories,
    )
    views = compute_dashboard_views(filtered_df)

    if views["is_empty"]:
        st.warning(
            "No debit transactions match the current filter selection. "
            "Adjust the date range or category filters in the sidebar."
        )
        return

    # KPI metrics row
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(
        "Total Categorized Debit Outflows",
        f"{views['total_outflow']:,.2f}",
        help="Neutral monetary units (currency unconfirmed).",
    )
    k2.metric("Debit Transactions", f"{views['transaction_count']:,}")
    k3.metric("Average Outflow / Transaction", f"{views['average_outflow']:,.2f}")
    k4.metric(
        "Active Categories",
        f"{views['active_categories']}",
        delta=f"Uncategorized: {views['uncategorized_count']} tx",
        delta_color="off",
    )

    tab_cat, tab_mon, tab_mcat, tab_ins, tab_rep = st.tabs(
        [
            "Category Analysis",
            "Monthly Trends & Volume",
            "Monthly Category Breakdown",
            "Insights & Interpretation",
            "Reports & Attribution",
        ]
    )

    with tab_cat:
        cat_df = views["category_summary"]
        fig_bar = px.bar(
            cat_df.sort_values("total_amount", ascending=True),
            x="total_amount",
            y="category",
            orientation="h",
            title="Categorized Debit Outflows by Category (Currency Unconfirmed)",
            labels={
                "total_amount": "Total Outflow Amount (Neutral Units)",
                "category": "Category",
            },
            hover_data=["transaction_count", "average_amount", "percentage_share"],
        )
        fig_bar.update_layout(height=max(420, 26 * len(cat_df)))
        st.plotly_chart(fig_bar, use_container_width=True)

        st.subheader("Category Summary Table")
        st.dataframe(cat_df, use_container_width=True, hide_index=True)

    with tab_mon:
        mon_df = views["monthly_summary"]
        fig_trend = px.line(
            mon_df,
            x="year_month",
            y="total_amount",
            markers=True,
            title="Monthly Categorized Debit Outflow Trend (Currency Unconfirmed)",
            labels={
                "year_month": "Calendar Month (YYYY-MM)",
                "total_amount": "Monthly Outflow Amount (Neutral Units)",
            },
            hover_data=["transaction_count", "average_amount", "mom_change"],
        )
        st.plotly_chart(fig_trend, use_container_width=True)

        fig_vol = px.bar(
            mon_df,
            x="year_month",
            y="transaction_count",
            title="Monthly Debit Transaction Volume",
            labels={
                "year_month": "Calendar Month (YYYY-MM)",
                "transaction_count": "Debit Transaction Count",
            },
        )
        st.plotly_chart(fig_vol, use_container_width=True)

    with tab_mcat:
        mc_df = views["monthly_category_summary"]
        pivot_df, _ = prepare_monthly_category_pivot(mc_df, top_n=5)
        long_pivot = pivot_df.reset_index().melt(
            id_vars="year_month",
            var_name="category",
            value_name="total_amount",
        )
        fig_mcat = px.line(
            long_pivot,
            x="year_month",
            y="total_amount",
            color="category",
            markers=True,
            title="Monthly Outflows: Top 5 Categories + Other Categories (Currency Unconfirmed)",
            labels={
                "year_month": "Calendar Month (YYYY-MM)",
                "total_amount": "Monthly Outflow Amount (Neutral Units)",
                "category": "Category",
            },
        )
        st.plotly_chart(fig_mcat, use_container_width=True)

    with tab_ins:
        st.subheader("Evidence-Based Insights (Filtered Selection)")
        insights = generate_insights_summary(
            filtered_df,
            views["category_summary"],
            views["monthly_summary"],
            views["monthly_category_summary"],
        )
        conc = insights["observed_and_calculated"]["category_concentration"]
        var = insights["observed_and_calculated"]["monthly_variability"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Top 3 Concentration", f"{conc['top_3_share_pct']:.2f}%")
        c2.metric("Capital & Savings Share", f"{conc['capital_savings_share_pct']:.2f}%")
        c3.metric("Median Monthly Outflow", f"{var['median_monthly_outflow']:,.2f}")
        for note in insights["interpretations"]:
            st.markdown(f"- {note}")

    with tab_rep:
        st.subheader("Generated Analytical Reports")
        artifacts = load_report_artifacts()
        col_md, col_pdf = st.columns(2)
        if artifacts["markdown_text"] is not None:
            col_md.download_button(
                label="Download Markdown Report (EXPENSE_REPORT.md)",
                data=artifacts["markdown_text"],
                file_name="EXPENSE_REPORT.md",
                mime="text/markdown",
            )
        else:
            col_md.warning("Markdown report not found. Run `python main.py` to generate it.")

        if artifacts["pdf_bytes"] is not None:
            col_pdf.download_button(
                label="Download PDF Report (EXPENSE_REPORT.pdf)",
                data=artifacts["pdf_bytes"],
                file_name="EXPENSE_REPORT.pdf",
                mime="application/pdf",
            )
        else:
            col_pdf.warning("PDF report not found. Run `python main.py` to generate it.")

        if artifacts["markdown_text"] is not None:
            with st.expander("Preview EXPENSE_REPORT.md", expanded=False):
                st.markdown(sanitize_markdown_preview(artifacts["markdown_text"]))

        st.markdown(
            "---\n"
            "**Project Author:** Akash Das  \n"
            "**Dataset:** MoneyData – Bank Transactions Dataset (Robert Laramee, "
            "DOI: `10.17632/dnxtg6n4rv.1`, License: CC BY 4.0)  \n"
            "**Citation:** Firat et al., *MoneyVis: Open Bank Transaction Data for Visualization and Beyond*, "
            "EuroVis Short Papers 2023, `https://doi.org/10.2312/evs.20231052`."
        )


if __name__ == "__main__":
    main()
