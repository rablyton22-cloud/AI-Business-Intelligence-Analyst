"""Data validation, outlier detection, and quality scoring."""

from __future__ import annotations

import numpy as np
import pandas as pd

from modules.utils import (
    ColumnMapping,
    ColumnRole,
    DataQualityReport,
    OutlierInfo,
    POSITIVE_ONLY_ROLES,
    QualityScore,
    ValidationWarning,
)


# ---------------------------------------------------------------------------
# Outlier detection (IQR method)
# ---------------------------------------------------------------------------

def detect_outliers(df: pd.DataFrame, columns: list[str] | None = None) -> list[OutlierInfo]:
    """Detect outliers using the IQR method. Flags but does not remove."""
    if columns is None:
        columns = df.select_dtypes(include="number").columns.tolist()

    results: list[OutlierInfo] = []
    total_rows = len(df)
    if total_rows == 0:
        return results

    for col in columns:
        if col not in df.columns:
            continue
        series = df[col].dropna()
        if series.empty or series.nunique() < 4:
            continue

        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        if iqr == 0:
            continue

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        mask = (series < lower) | (series > upper)
        count = int(mask.sum())

        if count > 0:
            results.append(OutlierInfo(
                column=col,
                count=count,
                percentage=round(count / total_rows * 100, 2),
                lower_bound=round(lower, 4),
                upper_bound=round(upper, 4),
            ))

    return results


# ---------------------------------------------------------------------------
# Validation checks
# ---------------------------------------------------------------------------

def validate_dataset(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
) -> DataQualityReport:
    """Run all validation checks and compute a quality score."""
    warnings: list[ValidationWarning] = []
    checks: dict[str, any] = {}

    total_rows = len(df)
    total_cells = total_rows * len(df.columns) if total_rows > 0 else 1

    # --- 1. Empty dataset ---
    if total_rows == 0:
        warnings.append(ValidationWarning(
            category="empty_dataset",
            message="Dataset contains no rows.",
            severity="critical",
        ))
        return DataQualityReport(
            quality_score=QualityScore(score=0, category="Poor", formula="Empty dataset"),
            warnings=warnings,
        )

    # --- 2. Duplicate rows ---
    dup_count = int(df.duplicated().sum())
    dup_pct = round(dup_count / total_rows * 100, 2)
    checks["duplicate_rows"] = dup_count
    if dup_count > 0:
        severity = "warning" if dup_pct < 20 else "critical"
        warnings.append(ValidationWarning(
            category="duplicates",
            message=f"{dup_count} duplicate row(s) detected ({dup_pct}% of data).",
            severity=severity,
        ))

    # --- 3. Missing values ---
    missing_by_col = df.isnull().sum()
    total_missing = int(missing_by_col.sum())
    missing_pct = round(total_missing / total_cells * 100, 2)
    checks["total_missing_cells"] = total_missing
    if total_missing > 0:
        cols_with_missing = missing_by_col[missing_by_col > 0]
        for col, cnt in cols_with_missing.items():
            pct = round(cnt / total_rows * 100, 2)
            sev = "warning" if pct < 30 else "critical"
            warnings.append(ValidationWarning(
                category="missing_values",
                message=f"Column '{col}': {cnt} missing value(s) ({pct}%).",
                severity=sev,
            ))

    # --- 4. Invalid dates ---
    invalid_dates = 0
    for m in mappings:
        if m.role == ColumnRole.DATE and m.original_name in df.columns:
            series = df[m.original_name]
            if pd.api.types.is_datetime64_any_dtype(series):
                n_nat = int(series.isna().sum())
                if n_nat > 0:
                    invalid_dates += n_nat
    checks["invalid_dates"] = invalid_dates
    if invalid_dates > 0:
        warnings.append(ValidationWarning(
            category="invalid_dates",
            message=f"{invalid_dates} invalid/unparseable date value(s) found.",
            severity="warning",
        ))

    # --- 5. Negative values in positive-only columns ---
    for m in mappings:
        if m.role not in POSITIVE_ONLY_ROLES:
            continue
        col = m.original_name
        if col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
            continue
        neg_count = int((df[col].dropna() < 0).sum())
        if neg_count > 0:
            checks[f"negative_{col}"] = neg_count
            warnings.append(ValidationWarning(
                category="negative_values",
                message=(
                    f"Column '{col}' ({m.role.value}): {neg_count} negative "
                    f"value(s) detected. This may be intentional (e.g. returns, "
                    f"refunds) — review recommended."
                ),
                severity="warning",
            ))

    # --- 6. Zero sales / zero quantity ---
    for m in mappings:
        if m.role not in {ColumnRole.SALES, ColumnRole.QUANTITY}:
            continue
        col = m.original_name
        if col not in df.columns or not pd.api.types.is_numeric_dtype(df[col]):
            continue
        zero_count = int((df[col].dropna() == 0).sum())
        if zero_count > 0:
            checks[f"zero_{col}"] = zero_count
            warnings.append(ValidationWarning(
                category="zero_values",
                message=f"Column '{col}': {zero_count} zero value(s) detected.",
                severity="info",
            ))

    # --- 7. Extremely large values (z-score > 5) ---
    for col in df.select_dtypes(include="number").columns:
        series = df[col].dropna()
        if series.empty or series.std() == 0:
            continue
        z = (series - series.mean()).abs() / series.std()
        extreme = int((z > 5).sum())
        if extreme > 0:
            checks[f"extreme_{col}"] = extreme
            warnings.append(ValidationWarning(
                category="extreme_values",
                message=(
                    f"Column '{col}': {extreme} value(s) with z-score > 5 "
                    f"(statistically extreme)."
                ),
                severity="info",
            ))

    # --- 8. Outlier detection ---
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    outliers = detect_outliers(df, numeric_cols)

    # --- Quality score ---
    quality_score = _compute_quality_score(
        total_rows=total_rows,
        total_cells=total_cells,
        dup_count=dup_count,
        total_missing=total_missing,
        invalid_dates=invalid_dates,
        outlier_count=sum(o.count for o in outliers),
    )

    return DataQualityReport(
        quality_score=quality_score,
        warnings=warnings,
        outliers=outliers,
        validation_checks=checks,
    )


# ---------------------------------------------------------------------------
# Quality score
# ---------------------------------------------------------------------------

def _compute_quality_score(
    total_rows: int,
    total_cells: int,
    dup_count: int,
    total_missing: int,
    invalid_dates: int,
    outlier_count: int,
) -> QualityScore:
    """Compute a transparent data quality score from 0 to 100.

    Formula:
      Start at 100.
      - Deduct for missing values:    -(missing / total_cells) * 40
      - Deduct for duplicates:        -(dup_count / total_rows) * 30
      - Deduct for invalid dates:     -(invalid_dates / total_cells) * 15
      - Deduct for outliers:          -(outlier_count / total_cells) * 15

    Minimum score is 0.
    """
    if total_cells == 0 or total_rows == 0:
        return QualityScore(score=0, category="Poor", formula="Empty dataset")

    missing_pen = (total_missing / total_cells) * 40
    dup_pen = (dup_count / total_rows) * 30
    date_pen = (invalid_dates / total_cells) * 15
    outlier_pen = (outlier_count / total_cells) * 15

    total_pen = missing_pen + dup_pen + date_pen + outlier_pen
    score = max(0.0, round(100 - total_pen, 1))

    if score >= 90:
        category = "Excellent"
    elif score >= 75:
        category = "Good"
    elif score >= 50:
        category = "Needs Attention"
    else:
        category = "Poor"

    formula = (
        f"100 - (missing {missing_pen:.1f} + duplicates {dup_pen:.1f} "
        f"+ invalid dates {date_pen:.1f} + outliers {outlier_pen:.1f})"
    )

    return QualityScore(
        score=score,
        category=category,
        formula=formula,
        breakdown={
            "missing_penalty": round(missing_pen, 2),
            "duplicate_penalty": round(dup_pen, 2),
            "invalid_date_penalty": round(date_pen, 2),
            "outlier_penalty": round(outlier_pen, 2),
        },
    )
