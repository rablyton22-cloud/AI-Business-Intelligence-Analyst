"""Tests for modules/churn.py"""

from __future__ import annotations

import pandas as pd
import numpy as np
import pytest

from modules.churn import compute_rfm, compute_churn_risk_heuristic, train_churn_model, ChurnResult
from modules.utils import ColumnMapping, ColumnRole


def _make_df():
    np.random.seed(42)
    n = 50
    return pd.DataFrame({
        "Customer ID": [f"C{i:03d}" for i in range(n)],
        "Sales": np.random.uniform(10, 500, n),
        "Quantity": np.random.randint(1, 10, n),
        "Order Date": pd.date_range("2024-01-01", periods=n, freq="ME"),
    })


def _make_mappings():
    return [
        ColumnMapping("Customer ID", "customer_id", ColumnRole.CUSTOMER_ID),
        ColumnMapping("Sales", "sales", ColumnRole.SALES),
        ColumnMapping("Quantity", "quantity", ColumnRole.QUANTITY),
        ColumnMapping("Order Date", "order_date", ColumnRole.DATE),
    ]


def _make_df_with_churn():
    df = _make_df()
    df["Churn"] = np.random.choice([0, 1], size=len(df), p=[0.7, 0.3])
    return df


def _make_mappings_with_churn():
    m = _make_mappings()
    m.append(ColumnMapping("Churn", "churn", ColumnRole.CHURN))
    return m


class TestRFM:
    def test_rfm_computed(self):
        rfm = compute_rfm(_make_df(), _make_mappings())
        assert "frequency" in rfm.columns
        assert "monetary" in rfm.columns
        assert "recency_days" in rfm.columns
        assert len(rfm) > 0


class TestHeuristic:
    def test_insufficient_data_no_customer(self):
        df = pd.DataFrame({"Sales": [100, 200]})
        result = compute_churn_risk_heuristic(df, [])
        assert not result.available

    def test_insufficient_customers(self):
        df = pd.DataFrame({"Customer ID": ["C1", "C2"], "Sales": [100, 200]})
        mappings = [ColumnMapping("Customer ID", "customer_id", ColumnRole.CUSTOMER_ID),
                     ColumnMapping("Sales", "sales", ColumnRole.SALES)]
        result = compute_churn_risk_heuristic(df, mappings)
        assert not result.available

    def test_heuristic_with_data(self):
        result = compute_churn_risk_heuristic(_make_df(), _make_mappings())
        assert result.available
        assert result.mode == "heuristic"
        assert result.churn_rate is not None
        assert not result.risk_table.empty
        assert "risk_level" in result.risk_table.columns


class TestSupervisedModel:
    def test_no_churn_column_uses_heuristic(self):
        result = train_churn_model(_make_df(), _make_mappings())
        assert result.mode == "heuristic"

    def test_supervised_with_churn(self):
        result = train_churn_model(_make_df_with_churn(), _make_mappings_with_churn())
        assert result.mode == "supervised"
        assert result.available
        assert "accuracy" in result.metrics
        assert "f1" in result.metrics
        assert result.feature_names is not None
        assert len(result.feature_names) > 0

    def test_single_class_target(self):
        df = _make_df()
        df["Churn"] = 0
        mappings = _make_mappings_with_churn()
        result = train_churn_model(df, mappings)
        assert not result.available
        assert "one class" in result.reason.lower()
