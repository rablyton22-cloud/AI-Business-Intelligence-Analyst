"""Tests for modules/ai_analyst.py"""

from __future__ import annotations

import pandas as pd
import pytest

from modules.ai_analyst import answer_question, get_suggested_questions, _detect_intent
from modules.utils import ColumnMapping, ColumnRole


def _make_df():
    return pd.DataFrame({
        "Order Date": pd.to_datetime(["2024-01-15", "2024-02-20", "2024-03-10"]),
        "Customer ID": ["C1", "C2", "C1"],
        "Product Name": ["Widget", "Gadget", "Widget"],
        "Category": ["Electronics", "Furniture", "Electronics"],
        "Sales": [100.0, 200.0, 150.0],
        "Quantity": [2, 1, 3],
        "Profit": [20.0, 50.0, 30.0],
        "Region": ["North", "South", "North"],
    })


def _make_mappings():
    return [
        ColumnMapping("Order Date", "order_date", ColumnRole.DATE),
        ColumnMapping("Customer ID", "customer_id", ColumnRole.CUSTOMER_ID),
        ColumnMapping("Product Name", "product_name", ColumnRole.PRODUCT),
        ColumnMapping("Category", "category", ColumnRole.CATEGORY),
        ColumnMapping("Sales", "sales", ColumnRole.SALES),
        ColumnMapping("Quantity", "quantity", ColumnRole.QUANTITY),
        ColumnMapping("Profit", "profit", ColumnRole.PROFIT),
        ColumnMapping("Region", "region", ColumnRole.REGION),
    ]


class TestIntentDetection:
    def test_top_products_intent(self):
        intent, _ = _detect_intent("What are our best-selling products?")
        assert intent == "top_products"

    def test_revenue_category_intent(self):
        intent, _ = _detect_intent("Which category generates the most revenue?")
        assert intent == "revenue_by_category"

    def test_monthly_revenue_intent(self):
        intent, _ = _detect_intent("What are the monthly revenue trends?")
        assert intent == "monthly_revenue"

    def test_churn_intent(self):
        intent, _ = _detect_intent("Which customers are likely to churn?")
        assert intent == "churn_risk"

    def test_forecast_intent(self):
        intent, _ = _detect_intent("Predict next month's sales.")
        assert intent == "forecast"

    def test_recommendations_intent(self):
        intent, _ = _detect_intent("Give me 5 business recommendations.")
        assert intent == "recommendations"

    def test_unknown_intent(self):
        intent, _ = _detect_intent("hello world")
        assert intent == "unknown"


class TestAnswerQuestion:
    def test_top_products_answer(self):
        result = answer_question("What are our best-selling products?", _make_df(), _make_mappings())
        assert "Widget" in result.answer or "Gadget" in result.answer
        assert result.chart_type == "bar"

    def test_revenue_by_category(self):
        result = answer_question("Which category generates the most revenue?", _make_df(), _make_mappings())
        assert "Electronics" in result.answer or "Furniture" in result.answer

    def test_total_revenue(self):
        result = answer_question("What is total revenue?", _make_df(), _make_mappings())
        assert "450" in result.answer

    def test_customer_count(self):
        result = answer_question("How many customers do we have?", _make_df(), _make_mappings())
        assert "2" in result.answer

    def test_unknown_question(self):
        result = answer_question("hello world", _make_df(), _make_mappings())
        assert "wasn't able" in result.answer.lower() or "try asking" in result.answer.lower()


class TestSuggestedQuestions:
    def test_suggestions_generated(self):
        qs = get_suggested_questions(_make_mappings())
        assert len(qs) > 0
        assert any("product" in q.lower() for q in qs)
