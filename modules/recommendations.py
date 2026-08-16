"""Business recommendation engine — data-driven insights."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from modules.utils import ColumnMapping, ColumnRole


@dataclass
class Recommendation:
    """A single data-driven business recommendation."""
    title: str
    insight: str
    evidence: str
    recommended_action: str
    priority: str  # "High", "Medium", "Low"


def _col_for(df: pd.DataFrame, mappings: list[ColumnMapping], role: ColumnRole) -> str | None:
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None


def generate_recommendations(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
) -> list[Recommendation]:
    """Generate data-driven recommendations based on the uploaded dataset."""
    recs: list[Recommendation] = []

    recs.extend(_revenue_decline_recs(df, mappings))
    recs.extend(_product_optimization_recs(df, mappings))
    recs.extend(_category_performance_recs(df, mappings))
    recs.extend(_geographic_recs(df, mappings))
    recs.extend(_customer_recs(df, mappings))
    recs.extend(_discount_recs(df, mappings))

    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    recs.sort(key=lambda r: priority_order.get(r.priority, 2))

    if len(recs) > 5:
        recs = recs[:5]

    if not recs:
        recs.append(Recommendation(
            title="Insufficient Data for Recommendations",
            insight="The dataset does not contain enough analyzable patterns.",
            evidence="Recommendations require Sales, Product, Category, Date, or Customer columns.",
            recommended_action="Upload a richer dataset with sales, product, and customer dimensions.",
            priority="Low",
        ))

    return recs


def _revenue_decline_recs(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[Recommendation]:
    from modules.analytics import revenue_decline_detection
    declines = revenue_decline_detection(df, mappings)
    recs = []
    for d in declines[:2]:
        recs.append(Recommendation(
            title=f"Revenue Decline in {d['month']}",
            insight=f"Revenue declined by {d['decline_pct']}% from ${d['previous_revenue']:,.2f} to ${d['revenue']:,.2f}.",
            evidence=f"Month-over-month revenue comparison shows a {d['decline_pct']}% drop in {d['month']}.",
            recommended_action="Investigate contributing factors: seasonal patterns, reduced order volume, product availability, or competitive pressure.",
            priority="High" if d["decline_pct"] > 20 else "Medium",
        ))
    return recs


def _product_optimization_recs(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[Recommendation]:
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return []

    grouped = df.groupby(product_col)[sales_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    if total == 0 or len(grouped) < 3:
        return []

    top_product = grouped.index[0]
    top_pct = round(grouped.iloc[0] / total * 100, 1)
    bottom_product = grouped.index[-1]
    bottom_pct = round(grouped.iloc[-1] / total * 100, 1)

    recs = []
    if top_pct > 40:
        recs.append(Recommendation(
            title=f"Revenue Concentration Risk: {top_product}",
            insight=f"{top_product} accounts for {top_pct}% of total revenue.",
            evidence=f"Total revenue: ${total:,.2f}. {top_product} alone contributes ${grouped.iloc[0]:,.2f}.",
            recommended_action="Diversify revenue by expanding complementary product lines and reducing dependency on a single product.",
            priority="High",
        ))

    if bottom_pct < 2 and len(grouped) > 5:
        recs.append(Recommendation(
            title=f"Underperforming Product: {bottom_product}",
            insight=f"{bottom_product} contributes only {bottom_pct}% of revenue.",
            evidence=f"Revenue: ${grouped.iloc[-1]:,.2f} out of ${total:,.2f} total.",
            recommended_action="Evaluate whether to discontinue, reposition, or promote this product to improve its contribution.",
            priority="Low",
        ))

    return recs


def _category_performance_recs(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[Recommendation]:
    cat_col = _col_for(df, mappings, ColumnRole.CATEGORY)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not cat_col or not sales_col:
        return []

    grouped = df.groupby(cat_col)[sales_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    if total == 0 or len(grouped) < 2:
        return []

    recs = []
    top_cat = grouped.index[0]
    top_pct = round(grouped.iloc[0] / total * 100, 1)
    if top_pct > 60:
        recs.append(Recommendation(
            title=f"Category Dependency: {top_cat}",
            insight=f"The {top_cat} category represents {top_pct}% of all revenue.",
            evidence=f"Revenue distribution: {', '.join(f'{c}: {round(v/total*100,1)}%' for c, v in grouped.items())}.",
            recommended_action=f"Invest in growth opportunities in underperforming categories to balance revenue mix.",
            priority="Medium",
        ))

    return recs


def _geographic_recs(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[Recommendation]:
    region_col = _col_for(df, mappings, ColumnRole.REGION)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not region_col or not sales_col:
        return []

    grouped = df.groupby(region_col)[sales_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    if total == 0 or len(grouped) < 2:
        return []

    bottom_region = grouped.index[-1]
    bottom_pct = round(grouped.iloc[-1] / total * 100, 1)

    recs = []
    if bottom_pct < 10:
        recs.append(Recommendation(
            title=f"Geographic Opportunity: {bottom_region}",
            insight=f"The {bottom_region} region contributes only {bottom_pct}% of revenue.",
            evidence=f"Total revenue: ${total:,.2f}. {bottom_region}: ${grouped.iloc[-1]:,.2f}.",
            recommended_action=f"Evaluate market potential in {bottom_region} and consider targeted marketing or distribution expansion.",
            priority="Medium",
        ))

    return recs


def _customer_recs(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[Recommendation]:
    cust_col = _col_for(df, mappings, ColumnRole.CUSTOMER_ID)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not cust_col or not sales_col:
        return []

    grouped = df.groupby(cust_col)[sales_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    if total == 0 or len(grouped) < 5:
        return []

    top10_pct = round(grouped.head(10).sum() / total * 100, 1)
    recs = []
    if top10_pct > 50:
        recs.append(Recommendation(
            title="High Customer Concentration",
            insight=f"The top 10 customers account for {top10_pct}% of total revenue.",
            evidence=f"Total customers: {len(grouped)}. Top 10 contribute ${grouped.head(10).sum():,.2f} of ${total:,.2f}.",
            recommended_action="Implement customer retention programs and diversify the customer base to reduce concentration risk.",
            priority="High",
        ))

    return recs


def _discount_recs(df: pd.DataFrame, mappings: list[ColumnMapping]) -> list[Recommendation]:
    discount_col = _col_for(df, mappings, ColumnRole.DISCOUNT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    profit_col = _col_for(df, mappings, ColumnRole.PROFIT)
    if not discount_col or not sales_col or not profit_col:
        return []

    if not pd.api.types.is_numeric_dtype(df[discount_col]):
        return []

    high_discount = df[df[discount_col] > 0.3]
    if len(high_discount) == 0:
        return []

    avg_profit_high_disc = high_discount[profit_col].mean()
    avg_profit_all = df[profit_col].mean()

    recs = []
    if avg_profit_high_disc < avg_profit_all * 0.5:
        recs.append(Recommendation(
            title="High Discounts Reducing Profitability",
            insight=f"Transactions with >30% discount have an average profit of ${avg_profit_high_disc:,.2f}, compared to ${avg_profit_all:,.2f} overall.",
            evidence=f"High-discount transactions: {len(high_discount)} out of {len(df)}.",
            recommended_action="Review discount strategy to ensure high discounts are justified by volume or strategic value.",
            priority="High",
        ))

    return recs
