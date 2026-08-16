"""Tests for modules/recommendations.py"""

from __future__ import annotations

import pandas as pd
import numpy as np
import pytest

from modules.recommendations import generate_recommendations, Recommendation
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


class TestRecommendations:
    def test_recs_generated(self):
        recs = generate_recommendations(_make_df(), _make_mappings())
        assert len(recs) > 0
        assert len(recs) <= 5

    def test_rec_structure(self):
        recs = generate_recommendations(_make_df(), _make_mappings())
        for rec in recs:
            assert isinstance(rec, Recommendation)
            assert rec.title
            assert rec.insight
            assert rec.evidence
            assert rec.recommended_action
            assert rec.priority in ("High", "Medium", "Low")

    def test_empty_data(self):
        recs = generate_recommendations(pd.DataFrame(), [])
        assert len(recs) == 1
        assert "Insufficient" in recs[0].title

    def test_priorities_sorted(self):
        recs = generate_recommendations(_make_df(), _make_mappings())
        priorities = [r.priority for r in recs]
        order = {"High": 0, "Medium": 1, "Low": 2}
        sorted_p = sorted(priorities, key=lambda p: order.get(p, 2))
        assert priorities == sorted_p

    def test_recs_use_data(self):
        recs = generate_recommendations(_make_df(), _make_mappings())
        for rec in recs:
            assert "$" in rec.evidence or "%" in rec.evidence or "revenue" in rec.evidence.lower() or "customer" in rec.evidence.lower()
