"""Customer churn prediction and risk assessment."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from modules.utils import ColumnMapping, ColumnRole


@dataclass
class ChurnResult:
    """Results from churn analysis."""
    mode: str  # "supervised" or "heuristic"
    available: bool
    reason: str = ""
    churn_rate: float | None = None
    feature_names: list[str] = field(default_factory=list)
    feature_importances: list[float] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)
    predictions: pd.DataFrame = field(default_factory=pd.DataFrame)
    risk_table: pd.DataFrame = field(default_factory=pd.DataFrame)
    model: Any = None
    confusion_matrix_data: tuple | None = None


def _col_for(df: pd.DataFrame, mappings: list[ColumnMapping], role: ColumnRole) -> str | None:
    for m in mappings:
        if m.role == role and m.original_name in df.columns:
            return m.original_name
    return None


def _has_sufficient_customer_data(df: pd.DataFrame, mappings: list[ColumnMapping]) -> tuple[bool, str]:
    """Check if the dataset has enough customer-level data for analysis."""
    cust_col = _col_for(df, mappings, ColumnRole.CUSTOMER_ID)
    if not cust_col:
        return False, "No Customer ID column detected. Customer-level analysis requires a Customer ID."

    n_customers = df[cust_col].nunique()
    if n_customers < 5:
        return False, f"Only {n_customers} unique customer(s) found. At least 5 are needed."

    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    if not sales_col:
        return False, "No Sales/Revenue column detected."

    return True, ""


def compute_rfm(df: pd.DataFrame, mappings: list[ColumnMapping]) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary value per customer."""
    cust_col = _col_for(df, mappings, ColumnRole.CUSTOMER_ID)
    sales_col = _col_for(df, mappings, ColumnRole.SALES)
    date_col = _col_for(df, mappings, ColumnRole.DATE)

    if not cust_col or not sales_col:
        return pd.DataFrame()

    rfm = df.groupby(cust_col).agg(
        frequency=(cust_col, "count"),
        monetary=(sales_col, "sum"),
    ).reset_index()

    if date_col and pd.api.types.is_datetime64_any_dtype(df[date_col]):
        reference_date = df[date_col].max()
        recency = df.groupby(cust_col)[date_col].max().reset_index()
        recency["recency_days"] = (reference_date - recency[date_col]).dt.days
        rfm = rfm.merge(recency[[cust_col, "recency_days"]], on=cust_col, how="left")
    else:
        rfm["recency_days"] = 0

    return rfm


def compute_churn_risk_heuristic(df: pd.DataFrame, mappings: list[ColumnMapping]) -> ChurnResult:
    """Compute churn risk using behavioral heuristics (no supervised model)."""
    ok, reason = _has_sufficient_customer_data(df, mappings)
    if not ok:
        return ChurnResult(mode="heuristic", available=False, reason=reason)

    rfm = compute_rfm(df, mappings)
    if rfm.empty:
        return ChurnResult(mode="heuristic", available=False, reason="Could not compute RFM metrics.")

    recency_col = "recency_days"
    if recency_col not in rfm.columns:
        rfm[recency_col] = 0

    median_recency = rfm[recency_col].median()
    median_freq = rfm["frequency"].median()
    median_monetary = rfm["monetary"].median()

    def _risk_score(row):
        score = 0
        if row[recency_col] > median_recency * 2:
            score += 40
        elif row[recency_col] > median_recency:
            score += 20
        if row["frequency"] < median_freq * 0.5:
            score += 30
        elif row["frequency"] < median_freq:
            score += 10
        if row["monetary"] < median_monetary * 0.5:
            score += 30
        elif row["monetary"] < median_monetary:
            score += 10
        return score

    rfm["risk_score"] = rfm.apply(_risk_score, axis=1)

    def _risk_label(score):
        if score >= 50:
            return "High Risk"
        elif score >= 25:
            return "Medium Risk"
        return "Low Risk"

    rfm["risk_level"] = rfm["risk_score"].apply(_risk_label)

    churn_counts = rfm["risk_level"].value_counts().to_dict()
    total = len(rfm)
    high_risk = churn_counts.get("High Risk", 0)
    churn_rate = round(high_risk / total * 100, 2) if total > 0 else 0.0

    return ChurnResult(
        mode="heuristic",
        available=True,
        churn_rate=churn_rate,
        risk_table=rfm.sort_values("risk_score", ascending=False),
        metrics={"total_customers": total, "high_risk": high_risk},
    )


def train_churn_model(df: pd.DataFrame, mappings: list[ColumnMapping]) -> ChurnResult:
    """Train a supervised churn prediction model if a churn label exists."""
    churn_col = _col_for(df, mappings, ColumnRole.CHURN)
    if not churn_col:
        return compute_churn_risk_heuristic(df, mappings)

    ok, reason = _has_sufficient_customer_data(df, mappings)
    if not ok:
        return ChurnResult(mode="supervised", available=False, reason=reason)

    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

    feature_cols = []
    for role in [ColumnRole.SALES, ColumnRole.QUANTITY, ColumnRole.PROFIT, ColumnRole.DISCOUNT]:
        col = _col_for(df, mappings, role)
        if col and pd.api.types.is_numeric_dtype(df[col]):
            feature_cols.append(col)

    if not feature_cols:
        return ChurnResult(
            mode="supervised", available=False,
            reason="No numeric feature columns available for churn prediction.",
        )

    model_df = df[feature_cols + [churn_col]].dropna()
    if len(model_df) < 20:
        return ChurnResult(
            mode="supervised", available=False,
            reason=f"Only {len(model_df)} complete rows. At least 20 are needed for model training.",
        )

    X = model_df[feature_cols]
    y = model_df[churn_col]

    if y.nunique() < 2:
        return ChurnResult(
            mode="supervised", available=False,
            reason="Churn column has only one class. Cannot train a classifier.",
        )

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1] if len(model.classes_) == 2 else None

    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
    }
    if y_proba is not None and len(model.classes_) == 2:
        try:
            metrics["roc_auc"] = round(roc_auc_score(y_test, y_proba), 4)
        except ValueError:
            pass

    importances = model.feature_importances_.tolist()

    return ChurnResult(
        mode="supervised",
        available=True,
        churn_rate=round(float(y.mean()) * 100, 2),
        feature_names=feature_cols,
        feature_importances=[round(i, 4) for i in importances],
        metrics=metrics,
        model=model,
        confusion_matrix_data=(y_test.tolist(), y_pred.tolist()),
    )
