"""Sales forecasting using regression-based time-series approaches."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from modules.utils import ColumnMapping, ColumnRole


@dataclass
class ForecastResult:
    """Results from sales forecasting."""
    available: bool
    reason: str = ""
    historical: pd.DataFrame = field(default_factory=pd.DataFrame)
    forecast: pd.DataFrame = field(default_factory=pd.DataFrame)
    metrics: dict[str, float] = field(default_factory=dict)
    model_name: str = ""
    assumptions: list[str] = field(default_factory=list)


def _col_for(df: pd.DataFrame, mappings: list[ColumnMapping], role: ColumnRole) -> str | None:
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None


def forecast_sales(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
    periods: int = 6,
) -> ForecastResult:
    """Forecast future sales using available historical data.

    Strategy:
    1. Aggregate to monthly sales.
    2. Require at least 6 months of history.
    3. Use Linear Regression on month index + lag features.
    4. Evaluate with time-aware split.
    5. Project forward.
    """
    date_col = _col_for(df, mappings, ColumnRole.DATE)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)

    if not date_col or not sales_col:
        return ForecastResult(
            available=False,
            reason="Sales forecasting requires both a Date and a Sales/Revenue column.",
        )

    tmp = df[[date_col, sales_col]].copy()
    tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
    tmp = tmp.dropna(subset=[date_col, sales_col])
    tmp = tmp.sort_values(date_col)

    if len(tmp) < 6:
        return ForecastResult(
            available=False,
            reason=f"Only {len(tmp)} valid date-sales records found. At least 6 months of data are needed for forecasting.",
        )

    monthly = tmp.set_index(date_col).resample("ME")[sales_col].sum().reset_index()
    monthly.columns = ["date", "revenue"]
    monthly = monthly[monthly["revenue"] > 0]

    if len(monthly) < 6:
        return ForecastResult(
            available=False,
            reason="After aggregating to monthly, fewer than 6 months with positive revenue remain.",
        )

    monthly["month_idx"] = np.arange(len(monthly))

    for lag in [1, 2, 3]:
        monthly[f"lag_{lag}"] = monthly["revenue"].shift(lag)
    monthly["rolling_mean_3"] = monthly["revenue"].rolling(3).mean()
    monthly = monthly.dropna()

    if len(monthly) < 4:
        return ForecastResult(
            available=False,
            reason="Insufficient data points after lag feature engineering.",
        )

    feature_cols = ["month_idx", "lag_1", "lag_2", "lag_3", "rolling_mean_3"]
    X = monthly[feature_cols].values
    y = monthly["revenue"].values

    split_idx = max(1, int(len(X) * 0.8))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import mean_absolute_error, mean_squared_error

    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test) if len(X_test) > 0 else np.array([])

    metrics: dict[str, float] = {}
    if len(y_test) > 0:
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        metrics["mae"] = round(float(mae), 2)
        metrics["rmse"] = round(float(rmse), 2)
        nonzero = y_test[y_test != 0]
        if len(nonzero) > 0:
            mape_vals = np.abs((nonzero - y_pred[:len(nonzero)]) / nonzero)
            metrics["mape"] = round(float(np.mean(mape_vals) * 100), 2)

    last_idx = int(monthly["month_idx"].iloc[-1])
    last_values = monthly["revenue"].iloc[-3:].tolist()

    forecast_rows = []
    current_lags = list(last_values)

    for i in range(1, periods + 1):
        future_idx = last_idx + i
        rolling = np.mean(current_lags[-3:]) if len(current_lags) >= 3 else np.mean(current_lags)
        row = [future_idx, current_lags[-1], current_lags[-2] if len(current_lags) >= 2 else current_lags[-1], current_lags[-3] if len(current_lags) >= 3 else current_lags[-1], rolling]
        pred = model.predict([row])[0]
        pred = max(0, pred)
        forecast_date = monthly["date"].iloc[-1] + pd.DateOffset(months=i)
        forecast_rows.append({"date": forecast_date, "revenue": round(pred, 2)})
        current_lags.append(pred)

    forecast_df = pd.DataFrame(forecast_rows)
    historical_df = monthly[["date", "revenue"]].copy()

    return ForecastResult(
        available=True,
        historical=historical_df,
        forecast=forecast_df,
        metrics=metrics,
        model_name="Linear Regression with Lag Features",
        assumptions=[
            "Forecast uses monthly aggregated revenue.",
            "Features include month index, lag values (1-3 months), and rolling mean.",
            "Linear trend assumption — does not capture seasonality.",
            f"Forecast horizon: {periods} months.",
            "Accuracy degrades further into the future.",
        ],
    )
