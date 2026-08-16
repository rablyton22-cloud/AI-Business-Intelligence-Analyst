"""Data cleaning pipeline — modular, auditable, user-triggered."""

from __future__ import annotations

import pandas as pd

from modules.utils import CleaningReport, ColumnMapping, ColumnRole, POSITIVE_ONLY_ROLES


# ---------------------------------------------------------------------------
# Individual cleaning steps (each returns the modified df + report updates)
# ---------------------------------------------------------------------------

def _drop_empty_rows(df: pd.DataFrame, report: CleaningReport) -> pd.DataFrame:
    """Remove rows where every cell is null."""
    before = len(df)
    df = df.dropna(how="all")
    removed = before - len(df)
    report.empty_rows_removed = removed
    if removed:
        report.warnings.append(f"Removed {removed} completely empty row(s).")
    return df


def _drop_duplicates(df: pd.DataFrame, report: CleaningReport) -> pd.DataFrame:
    """Remove exact duplicate rows."""
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    report.duplicates_removed = removed
    if removed:
        report.warnings.append(f"Removed {removed} duplicate row(s).")
    return df


def _strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from all string columns."""
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in str_cols:
        df[col] = df[col].map(lambda x: x.strip() if isinstance(x, str) else x)
    return df


def _normalize_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Collapse multiple spaces into one in string columns."""
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in str_cols:
        df[col] = df[col].map(
            lambda x: " ".join(x.split()) if isinstance(x, str) else x
        )
    return df


def _normalize_categoricals(df: pd.DataFrame, report: CleaningReport) -> pd.DataFrame:
    """Lowercase and strip categorical text columns for consistency."""
    cat_roles = {
        ColumnRole.CATEGORY, ColumnRole.SEGMENT, ColumnRole.REGION,
        ColumnRole.STATE, ColumnRole.CITY, ColumnRole.PRODUCT,
    }
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    count = 0
    for col in str_cols:
        count += 1
        df[col] = df[col].map(
            lambda x: x.strip().lower().title() if isinstance(x, str) else x
        )
    report.categorical_normalizations = count
    return df


def _convert_dates(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
    report: CleaningReport,
) -> pd.DataFrame:
    """Attempt to parse date columns. Report invalid dates."""
    for m in mappings:
        if m.role != ColumnRole.DATE:
            continue
        col = m.original_name
        if col not in df.columns:
            continue

        before_nulls = int(df[col].isna().sum())
        df[col] = pd.to_datetime(df[col], errors="coerce", format="mixed")
        after_nulls = int(df[col].isna().sum())
        invalid = after_nulls - before_nulls

        if invalid > 0:
            report.invalid_dates_detected += invalid
            report.warnings.append(
                f"Column '{col}': {invalid} value(s) could not be parsed as dates "
                f"and were set to null."
            )
        report.columns_date_converted.append(col)
        report.type_conversions[col] = "datetime"

    return df


def _convert_numeric(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
    report: CleaningReport,
) -> pd.DataFrame:
    """Convert sales/profit/discount to float, quantity to Int64."""
    float_roles = {ColumnRole.SALES, ColumnRole.PROFIT, ColumnRole.DISCOUNT}
    for m in mappings:
        col = m.original_name
        if col not in df.columns:
            continue

        if m.role in float_roles:
            before_nulls = int(df[col].isna().sum())
            raw = df[col].astype(str)
            # Handle accounting-style negatives: ($50.00) → -50.00
            neg_mask = raw.str.match(r"^\(.*\)$")
            cleaned = raw.str.replace(r"[^\d.\-]", "", regex=True)
            cleaned.loc[neg_mask] = "-" + cleaned.loc[neg_mask].str.strip("()")
            df[col] = pd.to_numeric(cleaned, errors="coerce")
            after_nulls = int(df[col].isna().sum())
            new_invalid = after_nulls - before_nulls
            if new_invalid > 0:
                report.invalid_values_detected += new_invalid
                report.warnings.append(
                    f"Column '{col}': {new_invalid} value(s) could not be "
                    f"converted to numeric."
                )
            report.columns_numeric_converted.append(col)
            report.type_conversions[col] = "float64"

        elif m.role == ColumnRole.QUANTITY:
            before_nulls = int(df[col].isna().sum())
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(r"[^\d\-]", "", regex=True),
                errors="coerce",
            )
            after_nulls = int(df[col].isna().sum())
            new_invalid = after_nulls - before_nulls
            if new_invalid > 0:
                report.invalid_values_detected += new_invalid
            df[col] = df[col].round().astype("Int64")
            report.columns_numeric_converted.append(col)
            report.type_conversions[col] = "Int64"

    return df


def _normalize_churn(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
    report: CleaningReport,
) -> pd.DataFrame:
    """Convert churn-like columns to binary 0/1."""
    churn_map = {
        "yes": 1, "true": 1, "1": 1, "churned": 1, "attrition": 1,
        "no": 0, "false": 0, "0": 0, "active": 0,
    }
    for m in mappings:
        if m.role != ColumnRole.CHURN:
            continue
        col = m.original_name
        if col not in df.columns:
            continue
        df[col] = (
            df[col].astype(str).str.strip().str.lower()
            .map(churn_map).fillna(0).astype(int)
        )
        report.type_conversions[col] = "int (0/1)"
    return df


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def count_missing(df: pd.DataFrame) -> int:
    """Total number of null cells in the DataFrame."""
    return int(df.isna().sum().sum())


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove duplicate rows. Returns (cleaned_df, count_removed)."""
    before = len(df)
    df = df.drop_duplicates()
    return df, before - len(df)


def handle_missing_values(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
    strategy: str = "none",
) -> tuple[pd.DataFrame, int]:
    """Fill missing values based on the chosen strategy.

    Strategies:
      - "none"      → no filling (report-only)
      - "median"    → fill numeric cols with median, categoricals with "Unknown"
      - "mode"      → fill numeric cols with mode, categoricals with "Unknown"

    Returns (df, total_nulls_filled).
    """
    if strategy == "none":
        return df, 0

    df = df.copy()
    filled = 0
    role_map = {m.original_name: m.role for m in mappings}

    for col in df.columns:
        null_count = int(df[col].isna().sum())
        if null_count == 0:
            continue

        role = role_map.get(col, ColumnRole.UNKNOWN)

        if pd.api.types.is_numeric_dtype(df[col]):
            if strategy == "median":
                fill = df[col].median()
            elif strategy == "mode":
                fill = df[col].mode().iloc[0] if not df[col].mode().empty else 0
            else:
                continue
            if pd.isna(fill):
                fill = 0
            df[col] = df[col].fillna(fill)
            filled += null_count

        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].fillna(pd.NaT)

        else:
            df[col] = df[col].fillna("Unknown")
            filled += null_count

    return df, filled


def clean_dataset(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
) -> tuple[pd.DataFrame, CleaningReport]:
    """Run the full cleaning pipeline on the DataFrame.

    This performs structural cleaning only (empty rows, duplicates,
    whitespace, type coercion). Does NOT auto-fill missing values —
    that is an explicit user action via handle_missing_values().
    """
    report = CleaningReport(
        original_rows=len(df),
        cleaned_rows=0,
        empty_rows_removed=0,
        duplicates_removed=0,
        missing_before=count_missing(df),
        missing_after=0,
        nulls_filled=0,
    )

    df = df.copy()
    df = _drop_empty_rows(df, report)
    df = _drop_duplicates(df, report)
    df = _strip_whitespace(df)
    df = _normalize_whitespace(df)
    df = _convert_dates(df, mappings, report)
    df = _convert_numeric(df, mappings, report)
    df = _normalize_churn(df, mappings, report)

    report.missing_after = count_missing(df)
    report.cleaned_rows = len(df)

    return df, report
