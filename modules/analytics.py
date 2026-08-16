"""Business analytics — KPI calculations and analytical queries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from modules.utils import ColumnMapping, ColumnRole


@dataclass
class KPIMetrics:
    """Calculated KPI values — only populated when data supports it."""
    total_revenue: float | None = None
    total_orders: int | None = None
    total_quantity: int | None = None
    total_profit: float | None = None
    total_customers: int | None = None
    average_order_value: float | None = None
    profit_margin: float | None = None
    revenue_growth: float | None = None
    top_product: str | None = None
    top_category: str | None = None
    top_region: str | None = None


def _col_for(df: pd.DataFrame, mappings: list[ColumnMapping], role: ColumnRole) -> str | None:
    """Return the original column name for a role, or None if not found."""
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None


def calculate_kpis(df: pd.DataFrame, mappings: list[ColumnMapping]) -> KPIMetrics:
    """Calculate all available KPIs from the dataset."""
    kpis = KPIMetrics()

    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if sales_col and pd.api.types.is_numeric_dtype(df[sales_col]):
        kpis.total_revenue = float(df[sales_col].sum())

    qty_col = _col_for(df, mappings, ColumnRole.QUANTITY)
    if qty_col and pd.api.types.is_numeric_dtype(df[qty_col]):
        kpis.total_quantity = int(df[qty_col].sum())

    profit_col = _col_for(df, mappings, ColumnRole.PROFIT)
    if profit_col and pd.api.types.is_numeric_dtype(df[profit_col]):
        kpis.total_profit = float(df[profit_col].sum())

    order_col = _col_for(df, mappings, ColumnRole.ID)
    if order_col:
        kpis.total_orders = int(df[order_col].nunique())
    elif sales_col:
        kpis.total_orders = len(df)

    cust_col = _col_for(df, mappings, ColumnRole.CUSTOMER_ID)
    if cust_col:
        kpis.total_customers = int(df[cust_col].nunique())

    if kpis.total_revenue and kpis.total_orders and kpis.total_orders > 0:
        kpis.average_order_value = round(kpis.total_revenue / kpis.total_orders, 2)

    if kpis.total_revenue and kpis.total_profit is not None and kpis.total_revenue != 0:
        kpis.profit_margin = round((kpis.total_profit / kpis.total_revenue) * 100, 2)

    date_col = _col_for(df, mappings, ColumnRole.DATE)
    if date_col and sales_col and pd.api.types.is_datetime64_any_dtype(df[date_col]):
        monthly = df.copy()
        monthly["_month"] = monthly[date_col].dt.to_period("M")
        monthly_rev = monthly.groupby("_month")[sales_col].sum().sort_index()
        if len(monthly_rev) >= 2:
            last = monthly_rev.iloc[-1]
            prev = monthly_rev.iloc[-2]
            if prev != 0:
                kpis.revenue_growth = round(((last - prev) / abs(prev)) * 100, 2)

    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    if product_col and sales_col:
        top = df.groupby(product_col)[sales_col].sum().idxmax()
        kpis.top_product = str(top)

    cat_col = _col_for(df, mappings, ColumnRole.CATEGORY)
    if cat_col and sales_col:
        top = df.groupby(cat_col)[sales_col].sum().idxmax()
        kpis.top_category = str(top)

    region_col = _col_for(df, mappings, ColumnRole.REGION)
    if region_col and sales_col:
        top = df.groupby(region_col)[sales_col].sum().idxmax()
        kpis.top_region = str(top)

    return kpis


@dataclass
class TimeSeriesResult:
    """Result of a time-based analysis."""
    period: str
    values: list[dict[str, Any]] = field(default_factory=list)


def monthly_revenue(df: pd.DataFrame, mappings: list[ColumnMapping]) -> pd.DataFrame:
    """Aggregate revenue by month."""
    date_col = _col_for(df, mappings, ColumnRole.DATE)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not date_col or not sales_col:
        return pd.DataFrame()
    tmp = df[[date_col, sales_col]].copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    tmp = tmp.dropna(subset=[date_col])
    tmp["month"] = tmp[date_col].dt.to_period("M").astype(str)
    return tmp.groupby("month")[sales_col].sum().reset_index().sort_values("month")


def revenue_decline_detection(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[dict]:
    """Detect months where revenue declined compared to the previous month."""
    monthly = monthly_revenue(df, mappings)
    if monthly.empty or len(monthly) < 2:
        return []
    sales_col = monthly.columns[-1]
    declines = []
    for i in range(1, len(monthly)):
        curr = monthly.iloc[i][sales_col]
        prev = monthly.iloc[i - 1][sales_col]
        if prev > 0 and curr < prev:
            pct = round(((curr - prev) / prev) * 100, 2)
            declines.append({
                "month": monthly.iloc[i]["month"],
                "revenue": curr,
                "previous_revenue": prev,
                "decline_pct": pct,
            })
    return declines


def top_products(df: pd.DataFrame, mappings: list[ColumnMapping], n: int = 10) -> pd.DataFrame:
    """Return top N products by sales."""
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return pd.DataFrame()
    return (
        df.groupby(product_col)[sales_col]
        .agg(["sum", "count"])
        .rename(columns={"sum": "total_revenue", "count": "order_count"})
        .sort_values("total_revenue", ascending=False)
        .head(n)
        .reset_index()
    )


def revenue_by_category(df: pd.DataFrame, mappings: list[ColumnMapping]) -> pd.DataFrame:
    """Aggregate revenue by category."""
    cat_col = _col_for(df, mappings, ColumnRole.CATEGORY)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not cat_col or not sales_col:
        return pd.DataFrame()
    return (
        df.groupby(cat_col)[sales_col]
        .sum()
        .reset_index()
        .rename(columns={cat_col: "category", sales_col: "total_revenue"})
        .sort_values("total_revenue", ascending=False)
    )


def revenue_by_region(df: pd.DataFrame, mappings: list[ColumnMapping]) -> pd.DataFrame:
    """Aggregate revenue by region."""
    region_col = _col_for(df, mappings, ColumnRole.REGION)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not region_col or not sales_col:
        return pd.DataFrame()
    return (
        df.groupby(region_col)[sales_col]
        .sum()
        .reset_index()
        .rename(columns={region_col: "region", sales_col: "total_revenue"})
        .sort_values("total_revenue", ascending=False)
    )


def product_contribution(df: pd.DataFrame, mappings: list[ColumnMapping]) -> pd.DataFrame:
    """Calculate each product's percentage contribution to total revenue."""
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return pd.DataFrame()
    grouped = df.groupby(product_col)[sales_col].sum().reset_index()
    total = grouped[sales_col].sum()
    if total == 0:
        grouped["contribution_pct"] = 0.0
    else:
        grouped["contribution_pct"] = round((grouped[sales_col] / total) * 100, 2)
    return grouped.rename(columns={product_col: "product", sales_col: "total_revenue"}).sort_values(
        "total_revenue", ascending=False
    )
