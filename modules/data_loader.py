"""CSV file loading, encoding detection, and column-role mapping."""

from __future__ import annotations

from difflib import SequenceMatcher

import pandas as pd

from modules.utils import (
    ROLE_KEYWORDS,
    ColumnMapping,
    ColumnRole,
    LoadResult,
    RAW_DATA_DIR,
    safe_read_csv,
    standardize_column_name,
)


def _best_role_match(header: str, threshold: float = 0.6) -> ColumnRole:
    """Match a CSV header against known business-column keywords.

    Uses a tiered scoring system:
      1. Exact match (header == keyword) → score 1.0
      2. All keyword tokens present in header → score 0.9
      3. Substring containment → score 0.8
      4. Fuzzy similarity → score = similarity ratio
    The highest-scoring role wins. Ties broken by iteration order.
    """
    normalised = header.lower().strip().replace("-", " ").replace("_", " ")
    tokens = set(normalised.split())

    best_role: ColumnRole = ColumnRole.UNKNOWN
    best_score = 0.0

    for role, keywords in ROLE_KEYWORDS.items():
        for kw in keywords:
            score = 0.0
            if normalised == kw:
                score = 1.0
            elif all(t in tokens for t in kw.split()):
                score = 0.9
            elif kw in normalised or normalised in kw:
                score = 0.8
            else:
                ratio = SequenceMatcher(None, normalised, kw).ratio()
                if ratio >= threshold:
                    score = ratio

            if score > best_score:
                best_score = score
                best_role = role

    return best_role


def detect_columns(df: pd.DataFrame) -> list[ColumnMapping]:
    """Auto-detect business roles for each column in the DataFrame."""
    mappings: list[ColumnMapping] = []
    seen_roles: set[ColumnRole] = set()

    for col in df.columns:
        role = _best_role_match(str(col))

        if role in seen_roles and role in (
            ColumnRole.SALES, ColumnRole.PROFIT,
            ColumnRole.QUANTITY, ColumnRole.DATE,
        ):
            role = ColumnRole.UNKNOWN

        seen_roles.add(role)
        std_name = standardize_column_name(str(col))
        mappings.append(ColumnMapping(
            original_name=str(col),
            standardized_name=std_name,
            role=role,
        ))

    return mappings


def load_csv(file_name: str, file_bytes: bytes) -> LoadResult:
    """Load a CSV upload and return a LoadResult with column mappings."""
    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    file_size = len(file_bytes)
    df = safe_read_csv(file_bytes, file_name)

    if df.empty:
        raise ValueError(
            "The file was read successfully but contains no data rows."
        )

    df.columns = [str(c).strip() for c in df.columns]
    mappings = detect_columns(df)

    save_path = RAW_DATA_DIR / file_name
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(save_path, index=False)

    return LoadResult(
        dataframe=df,
        column_mappings=mappings,
        file_name=file_name,
        file_size_bytes=file_size,
        encoding="detected",
        total_rows=len(df),
        total_columns=len(df.columns),
    )


def update_mapping(
    mappings: list[ColumnMapping], col_name: str, new_role: ColumnRole
) -> list[ColumnMapping]:
    """Return a new list with the given column's role updated."""
    return [
        ColumnMapping(
            original_name=m.original_name,
            standardized_name=m.standardized_name,
            role=new_role,
        )
        if m.original_name == col_name
        else m
        for m in mappings
    ]


def apply_mappings(df: pd.DataFrame, mappings: list[ColumnMapping]) -> pd.DataFrame:
    """Apply column-role mappings by renaming columns to role-based names."""
    rename_map: dict[str, str] = {}
    for m in mappings:
        if m.role != ColumnRole.UNKNOWN:
            rename_map[m.original_name] = m.sql_name
    return df.rename(columns=rename_map)
