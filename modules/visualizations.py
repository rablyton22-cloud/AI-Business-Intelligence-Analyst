"""Plotly visualization factory — all functions return plotly Figure objects."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.utils import ColumnMapping, ColumnRole

# ---------------------------------------------------------------------------
# Neon palette — matches bright futuristic theme
# ---------------------------------------------------------------------------
PALETTE = [
    "#FF3B5C", "#38BDF8", "#22D3EE", "#A78BFA",
    "#34D399", "#FBBF24", "#F472B6", "#34D399",
]

_LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#CBD5E1", size=12),
    title=dict(
        font=dict(size=14, color="#E2E8F0", family="Inter, sans-serif"),
        x=0, xanchor="left",
    ),
    margin=dict(l=24, r=24, t=52, b=24),
    legend=dict(
        font=dict(size=11, color="#CBD5E1"),
        bgcolor="rgba(0,0,0,0)",
        borderwidth=0,
    ),
    xaxis=dict(
        gridcolor="rgba(148,163,184,0.08)",
        zerolinecolor="rgba(148,163,184,0.12)",
        linecolor="rgba(148,163,184,0.15)",
        tickfont=dict(color="#94A3B8", size=11),
        title_font=dict(color="#94A3B8", size=12),
    ),
    yaxis=dict(
        gridcolor="rgba(148,163,184,0.08)",
        zerolinecolor="rgba(148,163,184,0.12)",
        linecolor="rgba(148,163,184,0.15)",
        tickfont=dict(color="#94A3B8", size=11),
        title_font=dict(color="#94A3B8", size=12),
    ),
    hoverlabel=dict(
        bgcolor="rgba(30,41,59,0.95)",
        bordercolor="rgba(148,163,184,0.25)",
        font=dict(color="#F8FAFC", size=12, family="Inter, sans-serif"),
    ),
)


def _apply_layout(fig: go.Figure) -> go.Figure:
    """Apply the shared futuristic layout to a figure."""
    fig.update_layout(**_LAYOUT_DEFAULTS)
    fig.update_layout(height=380)
    return fig


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
def revenue_over_time_chart(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Line chart of revenue over time."""
    date_col = _col_for(df, mappings, ColumnRole.DATE)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not date_col or not sales_col:
        return None

    tmp = df[[date_col, sales_col]].copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    tmp = tmp.dropna(subset=[date_col]).sort_values(date_col)
    tmp["month"] = tmp[date_col].dt.to_period("M").astype(str)
    monthly = tmp.groupby("month")[sales_col].sum().reset_index()

    fig = px.line(
        monthly, x="month", y=sales_col,
        title="Revenue Over Time",
        labels={"month": "Month", sales_col: "Revenue"},
    )
    fig.update_traces(
        line=dict(color="#FF3B5C", width=2.5),
        marker=dict(color="#FF3B5C", size=5),
        fill="tozeroy",
        fillcolor="rgba(255,59,92,0.08)",
        hovertemplate="%{x}<br>$%{y:,.0f}<extra></extra>",
    )
    fig.update_layout(xaxis_tickangle=-45, hovermode="x unified")
    return _apply_layout(fig)


def monthly_sales_trend(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Bar chart of monthly sales."""
    date_col = _col_for(df, mappings, ColumnRole.DATE)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not date_col or not sales_col:
        return None

    tmp = df[[date_col, sales_col]].copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    tmp = tmp.dropna(subset=[date_col])
    tmp["month"] = tmp[date_col].dt.to_period("M").astype(str)
    monthly = tmp.groupby("month")[sales_col].sum().reset_index()

    fig = px.bar(
        monthly, x="month", y=sales_col,
        title="Monthly Sales Trend",
        labels={"month": "Month", sales_col: "Sales"},
    )
    fig.update_traces(
        marker_color="#38BDF8",
        marker_line_width=0,
        opacity=0.85,
        hovertemplate="%{x}<br>$%{y:,.0f}<extra></extra>",
    )
    fig.update_layout(xaxis_tickangle=-45, showlegend=False, hovermode="x")
    return _apply_layout(fig)


def top_products_chart(df: pd.DataFrame, mappings: list[ColumnMapping], n: int = 10) -> go.Figure | None:
    """Horizontal bar chart of top N products."""
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return None

    grouped = df.groupby(product_col)[sales_col].sum().sort_values(ascending=True).tail(n).reset_index()

    fig = px.bar(
        grouped, x=sales_col, y=product_col, orientation="h",
        title=f"Top {n} Products by Revenue",
        labels={product_col: "Product", sales_col: "Revenue"},
    )
    fig.update_traces(
        marker_color="#22D3EE",
        marker_line_width=0,
        opacity=0.85,
        hovertemplate="%{y}<br>$%{x:,.0f}<extra></extra>",
    )
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        yaxis_tickfont=dict(color="#CBD5E1", size=11),
        height=max(320, n * 36 + 80),
    )
    return _apply_layout(fig)


def sales_by_category_chart(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Donut chart of sales by category."""
    cat_col = _col_for(df, mappings, ColumnRole.CATEGORY)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not cat_col or not sales_col:
        return None

    grouped = df.groupby(cat_col)[sales_col].sum().reset_index()
    fig = px.pie(
        grouped, names=cat_col, values=sales_col,
        title="Sales by Category",
        color_discrete_sequence=PALETTE,
        hole=0.4,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(size=12, color="#F8FAFC"),
        hovertemplate="%{label}<br>$%{value:,.0f}<br>%{percent}<extra></extra>",
    )
    return _apply_layout(fig)


def sales_by_region_chart(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Bar chart of sales by region."""
    region_col = _col_for(df, mappings, ColumnRole.REGION)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not region_col or not sales_col:
        return None

    grouped = df.groupby(region_col)[sales_col].sum().reset_index().sort_values(sales_col, ascending=False)
    fig = px.bar(
        grouped, x=region_col, y=sales_col,
        title="Revenue by Region",
        labels={region_col: "Region", sales_col: "Revenue"},
    )
    fig.update_traces(
        marker_color="#A78BFA",
        marker_line_width=0,
        opacity=0.85,
        hovertemplate="%{x}<br>$%{y:,.0f}<extra></extra>",
    )
    fig.update_layout(xaxis_tickfont=dict(color="#CBD5E1", size=11))
    return _apply_layout(fig)


def profit_vs_revenue_chart(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Scatter plot of profit vs revenue."""
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    profit_col = _col_for(df, mappings, ColumnRole.PROFIT)
    if not sales_col or not profit_col:
        return None

    fig = px.scatter(
        df, x=sales_col, y=profit_col,
        title="Profit vs Revenue",
        labels={sales_col: "Revenue", profit_col: "Profit"},
        opacity=0.6,
    )
    fig.update_traces(
        marker=dict(color="#38BDF8", size=7, opacity=0.65),
        hovertemplate="Revenue: $%{x:,.0f}<br>Profit: $%{y:,.0f}<extra></extra>",
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.30)", line_width=1.5)
    return _apply_layout(fig)


def sales_distribution_chart(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Histogram of sales distribution."""
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not sales_col:
        return None

    fig = px.histogram(
        df, x=sales_col,
        title="Sales Distribution",
        labels={sales_col: "Sales"},
        nbins=30,
    )
    fig.update_traces(
        marker_color="#FF3B5C",
        opacity=0.7,
        hovertemplate="$%{x:,.0f}<br>Count: %{y}<extra></extra>",
    )
    fig.update_layout(bargap=0.05)
    return _apply_layout(fig)


def product_contribution_chart(df: pd.DataFrame, mappings: list[ColumnMapping]) -> go.Figure | None:
    """Treemap of product contribution to revenue."""
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return None

    grouped = df.groupby(product_col)[sales_col].sum().reset_index()
    fig = px.treemap(
        grouped, path=[product_col], values=sales_col,
        title="Product Revenue Contribution",
        color=sales_col,
        color_continuous_scale=["#1E293B", "#FF3B5C"],
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(
        textfont=dict(color="#F8FAFC", size=13),
        hovertemplate="%{label}<br>$%{value:,.0f}<extra></extra>",
    )
    return _apply_layout(fig)


def forecast_chart(historical: pd.DataFrame, forecast: pd.DataFrame, date_col: str, value_col: str) -> go.Figure:
    """Line chart showing historical data and forecast."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=historical[date_col], y=historical[value_col],
        mode="lines+markers", name="Historical",
        line=dict(color="#38BDF8", width=2.5),
        marker=dict(color="#38BDF8", size=5),
        fill="tozeroy",
        fillcolor="rgba(56,189,248,0.08)",
        hovertemplate="%{x}<br>$%{y:,.0f}<extra>Historical</extra>",
    ))
    if not forecast.empty:
        fig.add_trace(go.Scatter(
            x=forecast[date_col], y=forecast[value_col],
            mode="lines+markers", name="Forecast",
            line=dict(color="#FF3B5C", width=2.5, dash="dash"),
            marker=dict(color="#FF3B5C", size=5),
            hovertemplate="%{x}<br>$%{y:,.0f}<extra>Forecast</extra>",
        ))
    fig.update_layout(title="Sales Forecast", xaxis_title="Month", yaxis_title="Revenue", hovermode="x unified")
    return _apply_layout(fig)


def confusion_matrix_chart(y_true, y_pred) -> go.Figure | None:
    """Confusion matrix heatmap for churn prediction."""
    from sklearn.metrics import confusion_matrix
    labels = sorted(set(y_true) | set(y_pred))
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    fig = px.imshow(
        cm, text_auto=True,
        color_continuous_scale=["#1E293B", "#38BDF8"],
        x=[str(l) for l in labels], y=[str(l) for l in labels],
        labels={"x": "Predicted", "y": "Actual"},
        title="Confusion Matrix",
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(
        textfont=dict(color="#F8FAFC", size=14),
        hovertemplate="Actual: %{y}<br>Predicted: %{x}<br>Count: %{z}<extra></extra>",
    )
    return _apply_layout(fig)


def feature_importance_chart(feature_names: list[str], importances: list[float]) -> go.Figure | None:
    """Bar chart of feature importances."""
    if not feature_names or not importances:
        return None
    data = pd.DataFrame({"feature": feature_names, "importance": importances})
    data = data.sort_values("importance", ascending=True)
    fig = px.bar(
        data, x="importance", y="feature", orientation="h",
        title="Feature Importance",
        color="importance",
        color_continuous_scale=["#1E293B", "#34D399"],
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(
        hovertemplate="%{y}: %{x:.3f}<extra></extra>",
        yaxis_tickfont=dict(color="#CBD5E1", size=11),
    )
    return _apply_layout(fig)


def churn_distribution_chart(churn_counts: dict[str, int]) -> go.Figure:
    """Pie chart of churn distribution."""
    fig = px.pie(
        names=list(churn_counts.keys()),
        values=list(churn_counts.values()),
        title="Customer Risk Distribution",
        color_discrete_sequence=PALETTE,
        hole=0.35,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(size=12, color="#F8FAFC"),
        hovertemplate="%{label}<br>Count: %{value}<br>%{percent}<extra></extra>",
    )
    return _apply_layout(fig)


def kpi_metric_chart(kpi_name: str, current: float, previous: float | None = None) -> go.Figure | None:
    """Gauge chart for a single KPI."""
    if current is None:
        return None
    fig = go.Figure(go.Indicator(
        mode="number+delta" if previous is not None else "number",
        value=current,
        title={"text": kpi_name},
        delta={"reference": previous} if previous is not None else None,
    ))
    return _apply_layout(fig)


def _col_for(df: pd.DataFrame, mappings: list[ColumnMapping], role: ColumnRole) -> str | None:
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None
