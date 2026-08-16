"""Tests for modules/forecasting.py"""

from __future__ import annotations

import pandas as pd
import numpy as np
import pytest

from modules.forecasting import forecast_sales, ForecastResult
from modules.utils import ColumnMapping, ColumnRole


def _make_ts_df(n_months=12):
    dates = pd.date_range("2024-01-01", periods=n_months, freq="ME")
    sales = np.linspace(1000, 2000, n_months) + np.random.normal(0, 50, n_months)
    return pd.DataFrame({
        "Order Date": dates,
        "Sales": sales,
    })


def _make_mappings():
    return [
        ColumnMapping("Order Date", "order_date", ColumnRole.DATE),
        ColumnMapping("Sales", "sales", ColumnRole.SALES),
    ]


class TestForecasting:
    def test_insufficient_data(self):
        df = pd.DataFrame({
            "Order Date": pd.to_datetime(["2024-01-01", "2024-02-01"]),
            "Sales": [100, 200],
        })
        mappings = _make_mappings()
        result = forecast_sales(df, mappings)
        assert not result.available
        assert "6" in result.reason or "fewer" in result.reason.lower() or "least" in result.reason.lower()

    def test_no_date_column(self):
        df = pd.DataFrame({"Sales": [100, 200, 300]})
        result = forecast_sales(df, [])
        assert not result.available

    def test_successful_forecast(self):
        df = _make_ts_df(12)
        result = forecast_sales(df, _make_mappings(), periods=3)
        assert result.available
        assert result.forecast is not None
        assert len(result.forecast) == 3
        assert "mae" in result.metrics
        assert "rmse" in result.metrics

    def test_forecast_non_negative(self):
        df = _make_ts_df(12)
        result = forecast_sales(df, _make_mappings(), periods=6)
        assert result.available
        assert all(result.forecast["revenue"] >= 0)

    def test_assumptions_listed(self):
        df = _make_ts_df(12)
        result = forecast_sales(df, _make_mappings())
        assert len(result.assumptions) > 0

    def test_model_name(self):
        df = _make_ts_df(12)
        result = forecast_sales(df, _make_mappings())
        assert result.model_name != ""
