"""AI Business Analyst — deterministic NL-to-analysis routing."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from modules.utils import ColumnMapping, ColumnRole


@dataclass
class AnalysisAnswer:
    """Result from the AI analyst."""
    question: str
    answer: str
    sql_query: str = ""
    chart_type: str = ""
    supporting_data: pd.DataFrame = field(default_factory=pd.DataFrame)
    key_metrics: dict[str, Any] = field(default_factory=dict)
    source: str = "deterministic"


def _col_for(df: pd.DataFrame, mappings: list[ColumnMapping], role: ColumnRole) -> str | None:
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None


def _detect_intent(question: str) -> tuple[str, dict[str, str]]:
    """Detect the intent of a business question and extract parameters."""
    q = question.lower().strip()

    patterns = {
        "top_products": r"(best.?sell|top.?product|most.?sell|highest.?sell|best.?product|top.?selling)",
        "bottom_products": r"(worst.?sell|lowest.?sell|bottom.?product|least.?sell|poorest.?sell)",
        "revenue_by_category": r"(revenue|sales).*(category|segment|type)|category.*(revenue|sales|profit)",
        "revenue_by_region": r"(revenue|sales).*(region|area|territory|geography)|region.*(revenue|sales)",
        "revenue_by_state": r"(revenue|sales).*(state|province)",
        "revenue_by_city": r"(revenue|sales).*(city|town)",
        "monthly_revenue": r"(monthly|month.?over.?month|revenue.*over.*time|sales.*trend|revenue.*trend)",
        "revenue_decline": r"(declin|decrease|drop|fall|reduc).*(revenue|sales|profit)|why.*(down|lower|decrease)",
        "top_customers": r"(top.?customer|best.?customer|most.?valuab|highest.?spend|biggest.?customer)",
        "total_revenue": r"(total|overall|sum|aggregate).*(revenue|sales|amount)",
        "total_profit": r"(total|overall).*(profit|margin|earnings)",
        "profit_by_category": r"profit.*(category|segment)|category.*profit",
        "product_contribution": r"(contribution|share|percent|percentage).*(product|revenue)",
        "churn_risk": r"(churn|attrition|risk|at.?risk|likely.*leav|customer.*loss)",
        "forecast": r"(predict|forecast|future|next.?month|next.?quarter|project|estimat)",
        "recommendations": r"(recommend|suggest|improv|advice|what.?should|action.?item|business.?insight)",
        "biggest_risks": r"(risk|problem|concern|issue|threat|danger|challenge)",
        "avg_order_value": r"(average|avg).*(order|transaction|purchase).*(value|amount|size)",
        "customer_count": r"(how.?many|count|number).*(customer|client|buyer)",
    }

    for intent, pattern in patterns.items():
        if re.search(pattern, q):
            params = {}
            nums = re.findall(r"\d+", q)
            if nums:
                params["limit"] = nums[0]
            return intent, params

    return "unknown", {}


def answer_question(
    question: str,
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
    forecast_result: Any = None,
    churn_result: Any = None,
) -> AnalysisAnswer:
    """Route a natural language question to the appropriate analysis."""
    intent, params = _detect_intent(question)
    limit = int(params.get("limit", 10))

    handlers = {
        "top_products": _handle_top_products,
        "bottom_products": _handle_bottom_products,
        "revenue_by_category": _handle_revenue_by_category,
        "revenue_by_region": _handle_revenue_by_region,
        "revenue_by_state": _handle_revenue_by_state,
        "revenue_by_city": _handle_revenue_by_city,
        "monthly_revenue": _handle_monthly_revenue,
        "revenue_decline": _handle_revenue_decline,
        "top_customers": _handle_top_customers,
        "total_revenue": _handle_total_revenue,
        "total_profit": _handle_total_profit,
        "profit_by_category": _handle_profit_by_category,
        "product_contribution": _handle_product_contribution,
        "churn_risk": _handle_churn_risk,
        "forecast": _handle_forecast,
        "recommendations": _handle_recommendations,
        "biggest_risks": _handle_biggest_risks,
        "avg_order_value": _handle_avg_order_value,
        "customer_count": _handle_customer_count,
    }

    handler = handlers.get(intent, _handle_unknown)
    return handler(question, df, mappings, params, forecast_result, churn_result)


def _handle_top_products(q, df, mappings, params, fc, cr):
    limit = int(params.get("limit", 10))
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Product and Sales columns are required for this analysis.")
    grouped = df.groupby(product_col)[sales_col].sum().sort_values(ascending=False).head(limit)
    answer = f"The top {limit} products by revenue are:\n"
    for i, (name, val) in enumerate(grouped.items(), 1):
        answer += f"{i}. **{name}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_bottom_products(q, df, mappings, params, fc, cr):
    limit = int(params.get("limit", 5))
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Product and Sales columns are required.")
    grouped = df.groupby(product_col)[sales_col].sum().sort_values(ascending=True).head(limit)
    answer = f"The bottom {limit} products by revenue are:\n"
    for i, (name, val) in enumerate(grouped.items(), 1):
        answer += f"{i}. **{name}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_revenue_by_category(q, df, mappings, params, fc, cr):
    cat_col = _col_for(df, mappings, ColumnRole.CATEGORY)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not cat_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Category and Sales columns are required.")
    grouped = df.groupby(cat_col)[sales_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    answer = "Revenue by category:\n"
    for cat, val in grouped.items():
        pct = round(val / total * 100, 1) if total > 0 else 0
        answer += f"- **{cat}**: ${val:,.2f} ({pct}%)\n"
    top_cat = grouped.idxmax()
    answer += f"\nThe **{top_cat}** category generates the most revenue."
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="pie")


def _handle_revenue_by_region(q, df, mappings, params, fc, cr):
    region_col = _col_for(df, mappings, ColumnRole.REGION)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not region_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Region and Sales columns are required.")
    grouped = df.groupby(region_col)[sales_col].sum().sort_values(ascending=False)
    answer = "Revenue by region:\n"
    for reg, val in grouped.items():
        answer += f"- **{reg}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_revenue_by_state(q, df, mappings, params, fc, cr):
    state_col = _col_for(df, mappings, ColumnRole.STATE)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not state_col or not sales_col:
        return AnalysisAnswer(question=q, answer="State and Sales columns are required.")
    grouped = df.groupby(state_col)[sales_col].sum().sort_values(ascending=False).head(15)
    answer = "Revenue by state (top 15):\n"
    for st, val in grouped.items():
        answer += f"- **{st}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_revenue_by_city(q, df, mappings, params, fc, cr):
    city_col = _col_for(df, mappings, ColumnRole.CITY)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not city_col or not sales_col:
        return AnalysisAnswer(question=q, answer="City and Sales columns are required.")
    grouped = df.groupby(city_col)[sales_col].sum().sort_values(ascending=False).head(15)
    answer = "Revenue by city (top 15):\n"
    for city, val in grouped.items():
        answer += f"- **{city}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_monthly_revenue(q, df, mappings, params, fc, cr):
    date_col = _col_for(df, mappings, ColumnRole.DATE)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not date_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Date and Sales columns are required.")
    tmp = df[[date_col, sales_col]].copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    tmp = tmp.dropna(subset=[date_col])
    tmp["month"] = tmp[date_col].dt.to_period("M").astype(str)
    monthly = tmp.groupby("month")[sales_col].sum().reset_index().sort_values("month")
    answer = "Monthly revenue:\n"
    for _, row in monthly.iterrows():
        answer += f"- **{row['month']}**: ${row[sales_col]:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=monthly, chart_type="line")


def _handle_revenue_decline(q, df, mappings, params, fc, cr):
    from modules.analytics import revenue_decline_detection
    declines = revenue_decline_detection(df, mappings)
    if not declines:
        return AnalysisAnswer(question=q, answer="No month-over-month revenue declines were detected in the data.")
    answer = "Revenue declines detected:\n"
    for d in declines:
        answer += f"- **{d['month']}**: Revenue dropped by {d['decline_pct']}% (from ${d['previous_revenue']:,.2f} to ${d['revenue']:,.2f})\n"
    answer += "\nPossible causes to investigate: seasonal patterns, reduced orders, product availability, or market changes."
    return AnalysisAnswer(question=q, answer=answer, supporting_data=pd.DataFrame(declines))


def _handle_top_customers(q, df, mappings, params, fc, cr):
    limit = int(params.get("limit", 10))
    cust_col = _col_for(df, mappings, ColumnRole.CUSTOMER_ID)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not cust_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Customer ID and Sales columns are required.")
    grouped = df.groupby(cust_col)[sales_col].sum().sort_values(ascending=False).head(limit)
    answer = f"Top {limit} customers by revenue:\n"
    for i, (cid, val) in enumerate(grouped.items(), 1):
        answer += f"{i}. **{cid}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_total_revenue(q, df, mappings, params, fc, cr):
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not sales_col:
        return AnalysisAnswer(question=q, answer="No Sales/Revenue column detected.")
    total = df[sales_col].sum()
    return AnalysisAnswer(question=q, answer=f"Total revenue: **${total:,.2f}**", key_metrics={"total_revenue": round(total, 2)})


def _handle_total_profit(q, df, mappings, params, fc, cr):
    profit_col = _col_for(df, mappings, ColumnRole.PROFIT)
    if not profit_col:
        return AnalysisAnswer(question=q, answer="No Profit column detected.")
    total = df[profit_col].sum()
    return AnalysisAnswer(question=q, answer=f"Total profit: **${total:,.2f}**", key_metrics={"total_profit": round(total, 2)})


def _handle_profit_by_category(q, df, mappings, params, fc, cr):
    cat_col = _col_for(df, mappings, ColumnRole.CATEGORY)
    profit_col = _col_for(df, mappings, ColumnRole.PROFIT)
    if not cat_col or not profit_col:
        return AnalysisAnswer(question=q, answer="Category and Profit columns are required.")
    grouped = df.groupby(cat_col)[profit_col].sum().sort_values(ascending=False)
    answer = "Profit by category:\n"
    for cat, val in grouped.items():
        answer += f"- **{cat}**: ${val:,.2f}\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="bar")


def _handle_product_contribution(q, df, mappings, params, fc, cr):
    product_col = _col_for(df, mappings, ColumnRole.PRODUCT)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not product_col or not sales_col:
        return AnalysisAnswer(question=q, answer="Product and Sales columns are required.")
    grouped = df.groupby(product_col)[sales_col].sum().sort_values(ascending=False)
    total = grouped.sum()
    answer = "Product revenue contribution:\n"
    for prod, val in grouped.head(10).items():
        pct = round(val / total * 100, 1) if total > 0 else 0
        answer += f"- **{prod}**: {pct}% (${val:,.2f})\n"
    return AnalysisAnswer(question=q, answer=answer, supporting_data=grouped.reset_index(), chart_type="treemap")


def _handle_churn_risk(q, df, mappings, params, fc, cr):
    if cr and cr.available:
        answer = f"Churn analysis (mode: {cr.mode}):\n"
        answer += f"Churn rate: **{cr.churn_rate}%**\n"
        if cr.mode == "heuristic" and not cr.risk_table.empty:
            high = len(cr.risk_table[cr.risk_table["risk_level"] == "High Risk"])
            med = len(cr.risk_table[cr.risk_table["risk_level"] == "Medium Risk"])
            low = len(cr.risk_table[cr.risk_table["risk_level"] == "Low Risk"])
            answer += f"- High Risk: {high} customers\n- Medium Risk: {med} customers\n- Low Risk: {low} customers\n"
            answer += "\n*Note: Risk levels are based on behavioral heuristics (recency, frequency, monetary value), not a supervised ML model.*"
        return AnalysisAnswer(question=q, answer=answer)
    return AnalysisAnswer(question=q, answer="Churn analysis is not available for this dataset. Ensure a Customer ID column exists.")


def _handle_forecast(q, df, mappings, params, fc, cr):
    if fc and fc.available:
        answer = f"Sales forecast ({fc.model_name}):\n"
        for _, row in fc.forecast.iterrows():
            answer += f"- **{row['date'].strftime('%Y-%m')}**: ${row['revenue']:,.2f}\n"
        if fc.metrics:
            answer += f"\nModel metrics: MAE=${fc.metrics.get('mae', 'N/A')}, RMSE=${fc.metrics.get('rmse', 'N/A')}"
        return AnalysisAnswer(question=q, answer=answer)
    reason = fc.reason if fc else "No forecast results available."
    return AnalysisAnswer(question=q, answer=f"Sales forecasting is not available. {reason}")


def _handle_recommendations(q, df, mappings, params, fc, cr):
    return AnalysisAnswer(
        question=q,
        answer="Please visit the **Recommendations** page for detailed, data-driven business recommendations.",
    )


def _handle_biggest_risks(q, df, mappings, params, fc, cr):
    risks = []
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if sales_col:
        from modules.analytics import revenue_decline_detection
        declines = revenue_decline_detection(df, mappings)
        for d in declines[:3]:
            risks.append(f"Revenue declined by {d['decline_pct']}% in {d['month']}.")

    if cr and cr.available and cr.churn_rate and cr.churn_rate > 20:
        risks.append(f"High churn rate detected: {cr.churn_rate}%.")

    if not risks:
        return AnalysisAnswer(question=q, answer="No major business risks detected from the available data.")
    answer = "Key business risks:\n" + "\n".join(f"- {r}" for r in risks)
    return AnalysisAnswer(question=q, answer=answer)


def _handle_avg_order_value(q, df, mappings, params, fc, cr):
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    order_col = _col_for(df, mappings, ColumnRole.ID)
    if not sales_col:
        return AnalysisAnswer(question=q, answer="Sales column is required.")
    if order_col:
        aov = df.groupby(order_col)[sales_col].sum().mean()
    else:
        aov = df[sales_col].mean()
    return AnalysisAnswer(question=q, answer=f"Average order value: **${aov:,.2f}**", key_metrics={"aov": round(aov, 2)})


def _handle_customer_count(q, df, mappings, params, fc, cr):
    cust_col = _col_for(df, mappings, ColumnRole.CUSTOMER_ID)
    if not cust_col:
        return AnalysisAnswer(question=q, answer="No Customer ID column detected.")
    count = df[cust_col].nunique()
    return AnalysisAnswer(question=q, answer=f"Total unique customers: **{count:,}**", key_metrics={"customer_count": count})


def _handle_unknown(q, df, mappings, params, fc, cr):
    return AnalysisAnswer(
        question=q,
        answer=(
            "I wasn't able to determine the intent of your question. "
            "Try asking about:\n"
            "- Best-selling products\n"
            "- Revenue by category or region\n"
            "- Monthly revenue trends\n"
            "- Revenue declines\n"
            "- Top customers\n"
            "- Total revenue or profit\n"
            "- Churn risk\n"
            "- Sales forecast\n"
            "- Business recommendations"
        ),
    )


def get_suggested_questions(mappings: list[ColumnMapping]) -> list[str]:
    """Return suggested questions based on detected columns."""
    roles = {m.role for m in mappings}
    questions = []

    if ColumnRole.PRODUCT in roles and ColumnRole.SALES in roles:
        questions.append("What are our best-selling products?")
        questions.append("Show product revenue contribution.")
    if ColumnRole.CATEGORY in roles and ColumnRole.SALES in roles:
        questions.append("Which category generates the most revenue?")
    if ColumnRole.REGION in roles and ColumnRole.SALES in roles:
        questions.append("What is revenue by region?")
    if ColumnRole.DATE in roles and ColumnRole.SALES in roles:
        questions.append("What are the monthly revenue trends?")
        questions.append("Did revenue decrease in any month?")
    if ColumnRole.CUSTOMER_ID in roles and ColumnRole.SALES in roles:
        questions.append("Who are our top customers?")
        questions.append("How many unique customers do we have?")
    if ColumnRole.PROFIT in roles:
        questions.append("What is our total profit?")
    if ColumnRole.CHURN in roles:
        questions.append("Which customers are likely to churn?")
    questions.append("Give me 5 business recommendations.")
    questions.append("What are the biggest business risks?")

    return questions[:8]
