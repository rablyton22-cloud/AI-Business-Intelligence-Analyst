"""Dataset profiling — per-column stats and overall classification."""

from __future__ import annotations

import pandas as pd

from modules.utils import ColumnMapping, ColumnRole, ColumnProfile, ProfileReport


def _profile_numeric(series: pd.Series) -> dict:
    return {
        "mean": float(series.mean()) if not series.empty else None,
        "median": float(series.median()) if not series.empty else None,
        "std": float(series.std()) if not series.empty else None,
        "min_val": series.min(),
        "max_val": series.max(),
    }


def _profile_categorical(series: pd.Series, top_n: int = 5) -> dict:
    vc = series.value_counts().head(top_n)
    return {"top_values": vc.to_dict()}


def _profile_date(series: pd.Series) -> dict:
    valid = series.dropna()
    return {
        "min_date": str(valid.min()) if not valid.empty else None,
        "max_date": str(valid.max()) if not valid.empty else None,
    }


def profile_dataset(
    df: pd.DataFrame,
    mappings: list[ColumnMapping],
) -> ProfileReport:
    """Generate a comprehensive profile report for the DataFrame."""
    role_map = {m.original_name: m.role for m in mappings}

    column_profiles: list[ColumnProfile] = []
    numeric_cols: list[str] = []
    categorical_cols: list[str] = []
    date_cols: list[str] = []
    total_missing = 0

    for col in df.columns:
        series = df[col]
        role = role_map.get(col, ColumnRole.UNKNOWN)
        non_null = int(series.count())
        null_count = int(series.isna().sum())
        total_missing += null_count
        null_pct = (null_count / len(series) * 100) if len(series) > 0 else 0.0

        profile = ColumnProfile(
            name=col,
            dtype=str(series.dtype),
            role=role,
            non_null_count=non_null,
            null_count=null_count,
            null_pct=round(null_pct, 2),
            unique_count=int(series.nunique()),
            sample_values=[str(v) for v in series.dropna().head(5).tolist()],
        )

        if pd.api.types.is_numeric_dtype(series):
            numeric_cols.append(col)
            stats = _profile_numeric(series)
            profile.mean = stats["mean"]
            profile.median = stats["median"]
            profile.std = stats["std"]
            profile.min_val = stats["min_val"]
            profile.max_val = stats["max_val"]

        elif pd.api.types.is_datetime64_any_dtype(series):
            date_cols.append(col)
            stats = _profile_date(series)
            profile.min_date = stats["min_date"]
            profile.max_date = stats["max_date"]

        else:
            categorical_cols.append(col)
            stats = _profile_categorical(series)
            profile.top_values = stats["top_values"]

        column_profiles.append(profile)

    memory_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)

    return ProfileReport(
        total_rows=len(df),
        total_columns=len(df.columns),
        column_profiles=column_profiles,
        numeric_columns=numeric_cols,
        categorical_columns=categorical_cols,
        date_columns=date_cols,
        duplicate_rows=int(df.duplicated().sum()),
        total_missing_cells=total_missing,
        memory_usage_mb=round(memory_mb, 3),
    )
