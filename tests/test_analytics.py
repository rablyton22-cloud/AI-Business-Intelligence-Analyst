"""Tests for modules/analytics.py"""

from __future__ import annotations

import pandas as pd
import numpy as np
import pytest

from modules.analytics import (
    calculate_kpis, monthly_revenue, revenue_decline_detection,
    top_products, revenue_by_category, revenue_by_region, product_contribution,
)
from modules.utils import ColumnMapping, ColumnRole


def _make_df():
    return pd.DataFrame({
        "Order Date": pd.to_datetime(["2024-01-15", "2024-02-20", "2024-03-10", "2024-04-05", "2024-05-12"]),
        "Customer ID": ["C1", "C2", "C1", "C3", "C2"],
        "Product Name": ["Widget", "Gadget", "Widget", "Widget", "Gadget"],
        "Category": ["Electronics", "Electronics", "Furniture", "Furniture", "Electronics"],
        "Sales": [100.0, 200.0, 150.0, 300.0, 50.0],
        "Quantity": [2, 1, 3, 1, 2],
        "Profit": [20.0, 50.0, 30.0, 80.0, 10.0],
        "Region": ["North", "South", "North", "West", "South"],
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


class TestKPIs:
    def test_revenue(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.total_revenue == pytest.approx(800.0)

    def test_quantity(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.total_quantity == 9

    def test_profit(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.total_profit == pytest.approx(190.0)

    def test_customers(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.total_customers == 3

    def test_top_product(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.top_product == "Widget"

    def test_top_category(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.top_category == "Furniture"

    def test_profit_margin(self):
        kpis = calculate_kpis(_make_df(), _make_mappings())
        assert kpis.profit_margin is not None
        assert kpis.profit_margin == pytest.approx(23.75, abs=0.01)


class TestMonthlyRevenue:
    def test_monthly_agg(self):
        result = monthly_revenue(_make_df(), _make_mappings())
        assert len(result) == 5
        assert "month" in result.columns

    def test_empty_without_date(self):
        mappings = [ColumnMapping("Sales", "sales", ColumnRole.SALES)]
        df = pd.DataFrame({"Sales": [100, 200]})
        result = monthly_revenue(df, mappings)
        assert result.empty


class TestDeclineDetection:
    def test_no_decline(self):
        df = pd.DataFrame({
            "Order Date": pd.to_datetime(["2024-01-01", "2024-02-01"]),
            "Sales": [100, 200],
        })
        mappings = [
            ColumnMapping("Order Date", "order_date", ColumnRole.DATE),
            ColumnMapping("Sales", "sales", ColumnRole.SALES),
        ]
        declines = revenue_decline_detection(df, mappings)
        assert len(declines) == 0

    def test_detects_decline(self):
        df = pd.DataFrame({
            "Order Date": pd.to_datetime(["2024-01-01", "2024-02-01", "2024-03-01"]),
            "Sales": [100, 200, 150],
        })
        mappings = [
            ColumnMapping("Order Date", "order_date", ColumnRole.DATE),
            ColumnMapping("Sales", "sales", ColumnRole.SALES),
        ]
        declines = revenue_decline_detection(df, mappings)
        assert len(declines) == 1
        assert abs(declines[0]["decline_pct"]) == 25.0


class TestTopProducts:
    def test_top_n(self):
        result = top_products(_make_df(), _make_mappings(), n=2)
        assert len(result) == 2
        assert result.iloc[0]["total_revenue"] >= result.iloc[1]["total_revenue"]


class TestRevenueByCategory:
    def test_categories(self):
        result = revenue_by_category(_make_df(), _make_mappings())
        assert len(result) == 2


class TestRevenueByRegion:
    def test_regions(self):
        result = revenue_by_region(_make_df(), _make_mappings())
        assert len(result) == 3


class TestProductContribution:
    def test_contribution_pct(self):
        result = product_contribution(_make_df(), _make_mappings())
        assert "contribution_pct" in result.columns
        assert result["contribution_pct"].sum() == pytest.approx(100.0, abs=0.1)
