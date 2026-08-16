"""AI Business Intelligence Analyst — Futuristic Streamlit Application."""

from __future__ import annotations

import streamlit as st
import pandas as pd

from modules.utils import ColumnRole, format_bytes, format_number
from modules.data_loader import load_csv
from modules.data_cleaning import clean_dataset, count_missing, handle_missing_values, remove_duplicates
from modules.data_profiler import profile_dataset
from modules.data_validation import validate_dataset
from modules.analytics import (
    calculate_kpis, monthly_revenue, revenue_decline_detection,
    top_products, revenue_by_category, revenue_by_region, product_contribution,
)
from modules.visualizations import (
    revenue_over_time_chart, monthly_sales_trend, top_products_chart,
    sales_by_category_chart, sales_by_region_chart, profit_vs_revenue_chart,
    sales_distribution_chart, product_contribution_chart,
)
from modules.sql_engine import init_database, get_available_queries, execute_query, get_table_name
from modules.churn import train_churn_model, compute_rfm
from modules.forecasting import forecast_sales
from modules.ai_analyst import answer_question, get_suggested_questions
from modules.recommendations import generate_recommendations
from modules.styles import (
    inject_global_css, render_hero, render_kpi_row, render_insight,
    render_section_header, render_quality_score, render_empty_state,
    render_badge, render_status_badge, render_forecast_legend,
    render_sidebar_brand, render_status_bar,
)

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Business Intelligence Analyst",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
_defaults = {
    "raw_df": None, "cleaned_df": None, "mappings": [], "load_result": None,
    "cleaning_report": None, "profile": None, "quality_report": None,
    "current_page": "Executive Overview",
    "churn_result": None, "forecast_result": None,
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    render_sidebar_brand()

    st.markdown('<div class="nav-section-label">Analytics</div>', unsafe_allow_html=True)
    pages_analytics = ["Executive Overview", "Sales Intelligence", "Customer Intelligence"]

    st.markdown('<div class="nav-section-label">AI &amp; Predictions</div>', unsafe_allow_html=True)
    pages_ai = ["AI Business Analyst", "Sales Forecast", "Recommendations"]

    st.markdown('<div class="nav-section-label">Data</div>', unsafe_allow_html=True)
    pages_data = ["SQL Analytics", "Data Quality"]

    st.markdown('<div class="nav-section-label">Other</div>', unsafe_allow_html=True)
    pages_other = ["About"]

    all_pages = pages_analytics + pages_ai + pages_data + pages_other

    st.session_state.current_page = st.radio(
        "Navigation",
        all_pages,
        index=all_pages.index(st.session_state.current_page),
        label_visibility="collapsed",
    )

    st.markdown('<div class="nav-section-label" style="margin-top:20px;">Data Source</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Upload CSV",
        type=["csv"],
        help="Supports common CSV formats. Auto-detects encoding.",
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.read()
        try:
            result = load_csv(uploaded_file.name, file_bytes)
            st.session_state.load_result = result
            st.session_state.raw_df = result.dataframe.copy()
            st.session_state.mappings = result.column_mappings

            cleaned, report = clean_dataset(result.dataframe, result.column_mappings)
            st.session_state.cleaned_df = cleaned
            st.session_state.cleaning_report = report
            st.session_state.profile = profile_dataset(cleaned, result.column_mappings)
            st.session_state.quality_report = validate_dataset(cleaned, result.column_mappings)
            st.session_state.churn_result = None
            st.session_state.forecast_result = None

            st.success(f"Loaded **{uploaded_file.name}**")
            st.caption(
                f"{format_number(result.total_rows)} rows × {result.total_columns} columns  "
                f"• {format_bytes(result.file_size_bytes)}"
            )
        except Exception as exc:
            st.error(f"Failed to load file: {exc}")

    if st.session_state.raw_df is not None:
        if st.button("Clear Dataset", use_container_width=True, type="secondary"):
            for k in _defaults:
                st.session_state[k] = _defaults[k]
            st.rerun()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
page = st.session_state.current_page


def require_data() -> bool:
    if st.session_state.cleaned_df is None:
        render_empty_state(
            "📁",
            "No Dataset Loaded",
            "Upload a CSV file from the sidebar to begin your analysis.",
        )
        return False
    return True


def _col_for(role: ColumnRole) -> str | None:
    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings
    if df is None:
        return None
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None


# ---------------------------------------------------------------------------
# Page: Executive Overview
# ---------------------------------------------------------------------------
def page_executive_overview() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings
    qr = st.session_state.quality_report
    qs = qr.quality_score if qr else None
    lr = st.session_state.load_result

    quality_badge = f"Quality: {qs.score}/100 — {qs.category}" if qs else ""
    render_hero(
        "Executive Overview",
        "Real-time summary of your business performance.",
        badge=quality_badge,
        show_greeting=True,
    )

    # Status bar
    dataset_name = lr.file_name if lr else "Dataset"
    render_status_bar(dataset_name, df.shape[0], df.shape[1])

    # KPI row 1
    kpis = calculate_kpis(df, mappings)
    kpi1: list[tuple[str, str, str | None, bool | None]] = []
    if kpis.total_revenue is not None:
        kpi1.append(("Total Revenue", f"${kpis.total_revenue:,.0f}", None, None))
    if kpis.total_orders is not None:
        kpi1.append(("Total Orders", format_number(kpis.total_orders), None, None))
    if kpis.total_customers is not None:
        kpi1.append(("Customers", format_number(kpis.total_customers), None, None))
    if kpis.average_order_value is not None:
        kpi1.append(("Avg Order Value", f"${kpis.average_order_value:,.2f}", None, None))
    if kpi1:
        render_kpi_row(kpi1)

    # KPI row 2
    kpi2: list[tuple[str, str, str | None, bool | None]] = []
    if kpis.total_profit is not None:
        kpi2.append(("Total Profit", f"${kpis.total_profit:,.0f}", None, None))
    if kpis.profit_margin is not None:
        kpi2.append(("Profit Margin", f"{kpis.profit_margin}%", None, None))
    if kpis.revenue_growth is not None:
        direction = "up" if kpis.revenue_growth > 0 else "down"
        kpi2.append(("MoM Revenue Growth", f"{kpis.revenue_growth}%", f"{direction} vs prior month", kpis.revenue_growth > 0))
    if kpi2:
        render_kpi_row(kpi2)

    # Key Insights
    render_section_header("Key Insights")

    insights: list[tuple[str, str]] = []
    if kpis.top_product:
        insights.append((f"<strong>Top Product:</strong> {kpis.top_product}", "positive"))
    if kpis.top_category:
        insights.append((f"<strong>Top Category:</strong> {kpis.top_category}", "positive"))
    if kpis.top_region:
        insights.append((f"<strong>Top Region:</strong> {kpis.top_region}", "default"))
    if kpis.revenue_growth is not None:
        direction = "increased" if kpis.revenue_growth > 0 else "decreased"
        variant = "positive" if kpis.revenue_growth > 0 else "danger"
        insights.append((f"<strong>Revenue Trend:</strong> Revenue {direction} by {abs(kpis.revenue_growth)}% month-over-month.", variant))

    declines = revenue_decline_detection(df, mappings)
    if declines:
        worst = max(declines, key=lambda d: d["decline_pct"])
        insights.append((f"<strong>Major Risk:</strong> Revenue declined by {worst['decline_pct']}% in {worst['month']}.", "danger"))

    if insights:
        for text, variant in insights:
            render_insight(text, variant)
    else:
        render_insight("Dataset loaded successfully. Explore other pages for deeper insights.", "default")

    # Data preview
    render_section_header("Data Preview")
    st.dataframe(df.head(50), use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Page: Sales Intelligence
# ---------------------------------------------------------------------------
def page_sales_intelligence() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings
    sales_col = _col_for(ColumnRole.SALES)

    render_hero("Sales Intelligence", "Revenue trends, product performance, category and regional analysis.")

    # Filters
    with st.expander("Filters", expanded=False):
        filter_cols = st.columns(3)
        cat_filter, region_filter, product_filter = None, None, None

        cat_col = _col_for(ColumnRole.CATEGORY)
        if cat_col:
            cats = ["All"] + sorted(df[cat_col].dropna().unique().tolist())
            cat_filter = filter_cols[0].selectbox("Category", cats, key="si_cat")

        region_col = _col_for(ColumnRole.REGION)
        if region_col:
            regions = ["All"] + sorted(df[region_col].dropna().unique().tolist())
            region_filter = filter_cols[1].selectbox("Region", regions, key="si_region")

        product_col = _col_for(ColumnRole.PRODUCT)
        if product_col:
            products = ["All"] + sorted(df[product_col].dropna().unique().tolist())
            product_filter = filter_cols[2].selectbox("Product", products, key="si_product")

    filtered = df.copy()
    if cat_filter and cat_filter != "All" and cat_col:
        filtered = filtered[filtered[cat_col] == cat_filter]
    if region_filter and region_filter != "All" and region_col:
        filtered = filtered[filtered[region_col] == region_filter]
    if product_filter and product_filter != "All" and product_col:
        filtered = filtered[filtered[product_col] == product_filter]

    if filtered.empty:
        st.warning("No data matches the selected filters.")
        return

    # Filtered KPIs
    kpis = calculate_kpis(filtered, mappings)
    kpi_items: list[tuple[str, str, str | None, bool | None]] = []
    if kpis.total_revenue is not None:
        kpi_items.append(("Revenue", f"${kpis.total_revenue:,.0f}", None, None))
    if kpis.total_orders is not None:
        kpi_items.append(("Orders", format_number(kpis.total_orders), None, None))
    if kpis.average_order_value is not None:
        kpi_items.append(("AOV", f"${kpis.average_order_value:,.2f}", None, None))
    if kpis.profit_margin is not None:
        kpi_items.append(("Margin", f"{kpis.profit_margin}%", None, None))
    if kpi_items:
        render_kpi_row(kpi_items)

    # Charts grouped by section
    render_section_header("Revenue Performance")
    c1, c2 = st.columns(2)
    fig1 = revenue_over_time_chart(filtered, mappings)
    fig2 = monthly_sales_trend(filtered, mappings)
    if fig1:
        with c1:
            st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})
    if fig2:
        with c2:
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    render_section_header("Product Performance")
    c3, c4 = st.columns(2)
    fig3 = top_products_chart(filtered, mappings)
    fig4 = product_contribution_chart(filtered, mappings)
    if fig3:
        with c3:
            st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
    if fig4:
        with c4:
            st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

    render_section_header("Category & Regional Analysis")
    c5, c6 = st.columns(2)
    fig5 = sales_by_category_chart(filtered, mappings)
    fig6 = sales_by_region_chart(filtered, mappings)
    if fig5:
        with c5:
            st.plotly_chart(fig5, use_container_width=True, config={"displayModeBar": False})
    if fig6:
        with c6:
            st.plotly_chart(fig6, use_container_width=True, config={"displayModeBar": False})

    render_section_header("Profitability")
    c7, c8 = st.columns(2)
    fig7 = profit_vs_revenue_chart(filtered, mappings)
    fig8 = sales_distribution_chart(filtered, mappings)
    if fig7:
        with c7:
            st.plotly_chart(fig7, use_container_width=True, config={"displayModeBar": False})
    if fig8:
        with c8:
            st.plotly_chart(fig8, use_container_width=True, config={"displayModeBar": False})


# ---------------------------------------------------------------------------
# Page: Customer Intelligence
# ---------------------------------------------------------------------------
def page_customer_intelligence() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings
    cust_col = _col_for(ColumnRole.CUSTOMER_ID)
    sales_col = _col_for(ColumnRole.SALES)

    render_hero("Customer Intelligence", "Customer value analysis, churn risk assessment, and RFM segmentation.")

    if not cust_col:
        render_empty_state(
            "👥",
            "Customer Analysis Unavailable",
            "No Customer ID column detected. Add a customer identifier column to enable this analysis.",
        )
        return

    # Customer KPIs
    kpis = calculate_kpis(df, mappings)
    kpi_items: list[tuple[str, str, str | None, bool | None]] = []
    kpi_items.append(("Total Customers", format_number(kpis.total_customers or 0), None, None))
    if sales_col:
        avg_val = df.groupby(cust_col)[sales_col].sum().mean()
        kpi_items.append(("Avg Customer Value", f"${avg_val:,.2f}", None, None))
        purchase_freq = df.groupby(cust_col).size().mean()
        kpi_items.append(("Avg Purchase Frequency", f"{purchase_freq:.1f}", None, None))
    render_kpi_row(kpi_items)

    # Top Customers
    render_section_header("Top Customers by Revenue")
    if sales_col:
        top_cust = df.groupby(cust_col)[sales_col].sum().sort_values(ascending=False).head(15).reset_index()
        top_cust.columns = ["Customer", "Total Revenue"]
        st.dataframe(top_cust, use_container_width=True, hide_index=True)

    # Churn Analysis
    render_section_header("Churn Analysis")

    if st.session_state.churn_result is None:
        with st.spinner("Running churn analysis..."):
            st.session_state.churn_result = train_churn_model(df, mappings)

    cr = st.session_state.churn_result
    if cr.available:
        mode_label = "Supervised ML" if cr.mode == "supervised" else "Heuristic (RFM)"
        mode_variant = "excellent" if cr.mode == "supervised" else "attention"
        st.markdown(
            f'<span class="status-badge status-{mode_variant}" style="margin-bottom:8px;">{mode_label}</span>',
            unsafe_allow_html=True,
        )

        if cr.churn_rate is not None:
            st.metric("Churn Rate", f"{cr.churn_rate}%")

        if cr.mode == "supervised" and cr.metrics:
            st.markdown('<div class="section-subheader">Model Metrics</div>', unsafe_allow_html=True)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Accuracy", f"{cr.metrics.get('accuracy', 0):.2%}")
            m2.metric("Precision", f"{cr.metrics.get('precision', 0):.2%}")
            m3.metric("Recall", f"{cr.metrics.get('recall', 0):.2%}")
            m4.metric("F1 Score", f"{cr.metrics.get('f1', 0):.2%}")

            if cr.feature_names and cr.feature_importances:
                from modules.visualizations import feature_importance_chart
                fig = feature_importance_chart(cr.feature_names, cr.feature_importances)
                if fig:
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            if cr.confusion_matrix_data:
                from modules.visualizations import confusion_matrix_chart
                y_true, y_pred = cr.confusion_matrix_data
                fig = confusion_matrix_chart(y_true, y_pred)
                if fig:
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        elif cr.mode == "heuristic" and not cr.risk_table.empty:
            st.info(
                "Risk levels are based on behavioral heuristics (recency, frequency, monetary value), "
                "not a supervised ML model."
            )

            st.markdown('<div class="section-subheader">Risk Distribution</div>', unsafe_allow_html=True)
            risk_counts = cr.risk_table["risk_level"].value_counts().to_dict()
            from modules.visualizations import churn_distribution_chart
            fig = churn_distribution_chart(risk_counts)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

            st.markdown('<div class="section-subheader">Customer Risk Table</div>', unsafe_allow_html=True)
            display_cols = [
                c for c in ["customer_id", "frequency", "monetary", "recency_days", "risk_level", "risk_score"]
                if c in cr.risk_table.columns
            ]
            st.dataframe(cr.risk_table[display_cols].head(30), use_container_width=True, hide_index=True)

            csv = cr.risk_table.to_csv(index=False)
            st.download_button("Download Risk Table", csv, "churn_risk.csv", "text/csv")
    else:
        st.warning(f"Churn analysis unavailable: {cr.reason}")


# ---------------------------------------------------------------------------
# Page: AI Business Analyst
# ---------------------------------------------------------------------------
def page_ai_business_analyst() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings
    suggestions = get_suggested_questions(mappings)

    render_hero("AI Business Analyst", "Ask questions. Discover insights. Make smarter decisions.")

    # Suggested questions
    if suggestions:
        st.markdown('<div class="section-subheader">Try a Question</div>', unsafe_allow_html=True)
        chips_html = ""
        for sq in suggestions:
            chips_html += f'<span class="suggestion-chip">{sq}</span> '
        st.markdown(chips_html, unsafe_allow_html=True)

        st.markdown("")
        selected_suggestion = st.selectbox(
            "Or select a suggested question",
            [""] + suggestions,
            format_func=lambda x: "— choose a question —" if x == "" else x,
            key="ai_suggestion_select",
        )
        if selected_suggestion:
            question = selected_suggestion
        else:
            question = st.text_input(
                "Your question",
                placeholder="e.g., What are our best-selling products?",
                key="ai_custom_question",
            )
    else:
        question = st.text_input(
            "Your question",
            placeholder="e.g., What are our best-selling products?",
            key="ai_custom_question",
        )

    if question:
        with st.spinner("Analyzing..."):
            fc = st.session_state.get("forecast_result")
            cr = st.session_state.get("churn_result")
            result = answer_question(question, df, mappings, fc, cr)

        st.markdown('<div class="section-subheader" style="margin-top:0.5rem;">Answer</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ai-answer-box"><p>{result.answer}</p></div>', unsafe_allow_html=True)

        if result.key_metrics:
            st.markdown('<div class="section-subheader">Key Metrics</div>', unsafe_allow_html=True)
            cols = st.columns(min(len(result.key_metrics), 4))
            for i, (k, v) in enumerate(result.key_metrics.items()):
                cols[i % len(cols)].metric(k.replace("_", " ").title(), str(v))

        if not result.supporting_data.empty:
            with st.expander("Supporting Data"):
                st.dataframe(result.supporting_data, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Page: Sales Forecast
# ---------------------------------------------------------------------------
def page_sales_forecast() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings

    render_hero("Sales Forecast", "Revenue projections using linear regression with lag features.")

    if st.session_state.forecast_result is None:
        with st.spinner("Building forecast model..."):
            st.session_state.forecast_result = forecast_sales(df, mappings)

    fr = st.session_state.forecast_result
    if not fr.available:
        render_empty_state(
            "📈",
            "Forecasting Unavailable",
            f"{fr.reason}. Ensure the dataset has at least 6 months of date + sales data.",
        )
        return

    st.markdown(f'<span class="status-badge status-good">{fr.model_name}</span>', unsafe_allow_html=True)

    if fr.metrics:
        kpi_items: list[tuple[str, str, str | None, bool | None]] = []
        if "mae" in fr.metrics:
            kpi_items.append(("MAE", f"${fr.metrics['mae']:,.0f}", None, None))
        if "rmse" in fr.metrics:
            kpi_items.append(("RMSE", f"${fr.metrics['rmse']:,.0f}", None, None))
        if "mape" in fr.metrics:
            kpi_items.append(("MAPE", f"{fr.metrics['mape']}%", None, None))
        if kpi_items:
            render_kpi_row(kpi_items)

    render_section_header("Historical vs Forecast")
    render_forecast_legend()

    from modules.visualizations import forecast_chart
    fig = forecast_chart(fr.historical, fr.forecast, "date", "revenue")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    render_section_header("Forecast Values")
    st.dataframe(fr.forecast, use_container_width=True, hide_index=True)

    csv = fr.forecast.to_csv(index=False)
    st.download_button("Download Forecast Data", csv, "forecast.csv", "text/csv")

    with st.expander("Assumptions & Limitations"):
        for a in fr.assumptions:
            st.markdown(f"- {a}")


# ---------------------------------------------------------------------------
# Page: Recommendations
# ---------------------------------------------------------------------------
def page_recommendations() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings

    render_hero("Business Recommendations", "Data-driven prioritized actions to improve performance.")

    recs = generate_recommendations(df, mappings)

    if not recs:
        render_empty_state(
            "💡",
            "No Recommendations",
            "Ensure the dataset has sufficient sales, product, or customer data for analysis.",
        )
        return

    for i, rec in enumerate(recs, 1):
        variant = {"High": "high", "Medium": "medium", "Low": "low"}.get(rec.priority, "low")
        badge_html = render_badge(rec.priority, variant)

        st.markdown(f"""
        <div class="rec-card">
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
                <span class="rec-title">#{i}. {rec.title}</span>
                {badge_html}
            </div>
            <div class="rec-label">Insight</div>
            <div class="rec-body">{rec.insight}</div>
            <div class="rec-label">Evidence</div>
            <div class="rec-body">{rec.evidence}</div>
            <div class="rec-label">Recommended Action</div>
            <div class="rec-body">{rec.recommended_action}</div>
        </div>
        """, unsafe_allow_html=True)

    all_recs = "\n\n".join(
        f"### {i}. {r.title} [{r.priority}]\n\n**Insight:** {r.insight}\n\n**Evidence:** {r.evidence}\n\n**Action:** {r.recommended_action}"
        for i, r in enumerate(recs, 1)
    )
    st.download_button("Download Recommendations (Markdown)", all_recs, "recommendations.md", "text/markdown")


# ---------------------------------------------------------------------------
# Page: SQL Analytics
# ---------------------------------------------------------------------------
def page_sql_analytics() -> None:
    if not require_data():
        return

    df = st.session_state.cleaned_df
    mappings = st.session_state.mappings

    render_hero("SQL Analytics", "Run predefined business queries or write custom SQL against your dataset.")

    with st.spinner("Loading data into database..."):
        init_database(df)

    queries = get_available_queries(mappings)
    if not queries:
        render_empty_state(
            "🗄️",
            "No Predefined Queries",
            "Ensure the dataset has Sales, Product, Category, or Date columns.",
        )
        return

    render_section_header("Predefined Queries")
    selected = st.selectbox("Select a query", list(queries.keys()), format_func=lambda k: queries[k]["title"])

    if selected:
        q_info = queries[selected]

        st.markdown('<div class="section-subheader">Generated SQL</div>', unsafe_allow_html=True)
        st.code(q_info["sql"], language="sql")

        with st.spinner("Executing query..."):
            try:
                result_df = execute_query(q_info["sql"])
                st.markdown('<div class="section-subheader">Results</div>', unsafe_allow_html=True)
                st.dataframe(result_df, use_container_width=True, hide_index=True)
                csv = result_df.to_csv(index=False)
                st.download_button("Download Results", csv, f"{selected}.csv", "text/csv")
            except Exception as e:
                st.error(f"Query error: {e}")

    render_section_header("Custom SQL Query")
    custom_sql = st.text_area(
        "Enter a SELECT query",
        placeholder="SELECT * FROM sales_data LIMIT 10",
        height=100,
    )
    if st.button("Run Custom Query", use_container_width=True):
        if custom_sql.strip():
            with st.spinner("Executing..."):
                try:
                    result_df = execute_query(custom_sql)
                    st.dataframe(result_df, use_container_width=True, hide_index=True)
                except Exception as e:
                    st.error(f"Query error: {e}")


# ---------------------------------------------------------------------------
# Page: Data Quality
# ---------------------------------------------------------------------------
def page_data_quality() -> None:
    if not require_data():
        return

    raw_df = st.session_state.raw_df
    df = st.session_state.cleaned_df
    profile = st.session_state.profile
    qr = st.session_state.quality_report
    cr = st.session_state.cleaning_report
    mappings = st.session_state.mappings
    qs = qr.quality_score if qr else None

    render_hero("Data Quality Report", "Data health scoring, cleaning controls, validation, and outlier analysis.")

    # Cleaning controls
    render_section_header("Cleaning Controls")
    ctrl_cols = st.columns(4)

    with ctrl_cols[0]:
        if st.button("Remove Duplicates", use_container_width=True):
            new_df, removed = remove_duplicates(df)
            if removed > 0:
                st.session_state.cleaned_df = new_df
                st.session_state.profile = profile_dataset(new_df, mappings)
                st.session_state.quality_report = validate_dataset(new_df, mappings)
                st.success(f"Removed {removed} duplicate(s).")
                st.rerun()
            else:
                st.info("No duplicates found.")

    with ctrl_cols[1]:
        strategy = st.selectbox("Missing value strategy", ["none", "median", "mode"], index=0, key="missing_strat")

    with ctrl_cols[2]:
        if st.button("Apply Missing Fill", use_container_width=True):
            if strategy == "none":
                st.warning("Select a strategy first.")
            else:
                new_df, filled = handle_missing_values(df, mappings, strategy)
                if filled > 0:
                    st.session_state.cleaned_df = new_df
                    st.session_state.profile = profile_dataset(new_df, mappings)
                    st.session_state.quality_report = validate_dataset(new_df, mappings)
                    st.success(f"Filled {filled} missing value(s).")
                    st.rerun()
                else:
                    st.info("No missing values to fill.")

    with ctrl_cols[3]:
        if df is not None:
            csv_data = df.to_csv(index=False)
            st.download_button("Download Cleaned CSV", csv_data, "cleaned_data.csv", "text/csv", use_container_width=True)

    # Quality score
    if qs:
        render_section_header("Quality Score")
        sc_row = st.columns([1, 3])
        with sc_row[0]:
            render_quality_score(qs.score, qs.category)
        with sc_row[1]:
            stat_cols = st.columns(3)
            stat_cols[0].metric("Rows", format_number(profile.total_rows))
            stat_cols[1].metric("Columns", profile.total_columns)
            stat_cols[2].metric("Duplicates", format_number(profile.duplicate_rows))

        with st.expander("Score Formula"):
            st.code(qs.formula, language=None)
            st.markdown("**Penalties:**")
            for k, v in qs.breakdown.items():
                st.caption(f"• {k}: −{v}")

    # Cleaning summary
    if cr:
        render_section_header("Cleaning Summary")
        cs_items: list[tuple[str, str, str | None, bool | None]] = [
            ("Original Rows", format_number(cr.original_rows), None, None),
            ("Final Rows", format_number(cr.cleaned_rows), None, None),
            ("Empty Removed", format_number(cr.empty_rows_removed), None, None),
            ("Duplicates Removed", format_number(cr.duplicates_removed), None, None),
        ]
        render_kpi_row(cs_items)

    # Validation warnings
    render_section_header("Validation Warnings")
    if qr and qr.warnings:
        for w in qr.warnings:
            severity_map = {
                "critical": ("🚨", "danger"),
                "warning":  ("⚠️", "warning"),
                "info":     ("ℹ️", "default"),
            }
            icon, variant = severity_map.get(w.severity, ("⚪", "default"))
            render_insight(f"{icon} <strong>[{w.category}]</strong> {w.message}", variant)
    else:
        st.success("No validation warnings detected.")

    # Outliers
    if qr and qr.outliers:
        render_section_header("Outlier Analysis (IQR)")
        ol_data = [
            {
                "Column": o.column,
                "Count": o.count,
                "% of Data": f"{o.percentage}%",
                "Lower Bound": f"{o.lower_bound:,.2f}",
                "Upper Bound": f"{o.upper_bound:,.2f}",
            }
            for o in qr.outliers
        ]
        st.dataframe(pd.DataFrame(ol_data), use_container_width=True, hide_index=True)

    # Cleaned data preview
    render_section_header("Cleaned Data Preview")
    st.dataframe(df.head(100), use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Page: About
# ---------------------------------------------------------------------------
def page_about() -> None:
    render_hero("About", "AI-Powered Business Intelligence Analyst — portfolio project demonstrating end-to-end data analysis.")

    render_section_header("Technology Stack")
    cols = st.columns(3)
    tech = [
        ("Frontend", "Streamlit"),
        ("Language", "Python 3.14"),
        ("Data", "Pandas, NumPy"),
        ("Database", "SQLite (in-memory)"),
        ("Visualization", "Plotly"),
        ("ML", "Scikit-learn"),
        ("AI", "Intent routing + optional LLM"),
        ("Testing", "pytest — 100 unit tests"),
        ("Design", "Custom CSS + SVG logo"),
    ]
    for i, (label, value) in enumerate(tech):
        with cols[i % 3]:
            st.markdown(f"**{label}**")
            st.caption(value)

    render_section_header("Architecture")
    st.markdown("""
    - **app.py** — Thin Streamlit UI orchestrator (no business logic)
    - **modules/** — All analytics, ML, and visualization logic
    - **sql/** — Reference SQL schema and business queries
    - **powerbi/** — Power BI dashboard specifications
    - **tests/** — 100 unit tests across 8 test files
    """)

    render_section_header("Project Phases")
    phases = [
        ("Phase 1", "Data ingestion, profiling, cleaning"),
        ("Phase 2", "Data validation, quality scoring"),
        ("Phase 3", "SQL analytics engine"),
        ("Phase 4", "Sales intelligence dashboard"),
        ("Phase 5", "Customer intelligence & churn"),
        ("Phase 6", "Sales forecasting"),
        ("Phase 7", "AI business analyst"),
        ("Phase 8", "Business recommendations"),
        ("Phase 9", "Executive overview"),
        ("Phase 10", "Power BI documentation"),
        ("Phase 11", "Premium UI/UX design system"),
    ]
    for phase, desc in phases:
        st.markdown(f"**{phase}** — {desc}")


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------
PAGES = {
    "Executive Overview": page_executive_overview,
    "Sales Intelligence": page_sales_intelligence,
    "Customer Intelligence": page_customer_intelligence,
    "AI Business Analyst": page_ai_business_analyst,
    "Sales Forecast": page_sales_forecast,
    "Recommendations": page_recommendations,
    "SQL Analytics": page_sql_analytics,
    "Data Quality": page_data_quality,
    "About": page_about,
}

PAGES[page]()
