"""Shared constants, type aliases, and utility functions."""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

import pandas as pd


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = ROOT_DIR / "models"
SQL_DIR = ROOT_DIR / "sql"


# ---------------------------------------------------------------------------
# Column-role detection
# ---------------------------------------------------------------------------
class ColumnRole(str, Enum):
    DATE = "date"
    ID = "id"
    CUSTOMER_ID = "customer_id"
    PRODUCT = "product"
    CATEGORY = "category"
    SALES = "sales"
    QUANTITY = "quantity"
    PROFIT = "profit"
    REGION = "region"
    STATE = "state"
    CITY = "city"
    SEGMENT = "segment"
    DISCOUNT = "discount"
    CHURN = "churn"
    UNKNOWN = "unknown"


ROLE_KEYWORDS: dict[str, list[str]] = {
    ColumnRole.DATE: [
        "order date", "order_date", "orderdate",
        "purchase date", "purchase_date", "purchasedate",
        "transaction date", "transaction_date",
        "ship date", "ship_date", "shipdate",
        "invoice date", "invoice_date",
        "date",
    ],
    ColumnRole.ID: [
        "order id", "order_id", "orderid",
        "transaction id", "transaction_id",
    ],
    ColumnRole.CUSTOMER_ID: [
        "customer id", "customer_id", "customerid",
        "client id", "client_id",
    ],
    ColumnRole.PRODUCT: [
        "product name", "product_name", "productname",
        "product", "item name", "item_name",
    ],
    ColumnRole.CATEGORY: [
        "product category", "product_category",
        "category", "sub-category", "subcategory", "sub_category",
    ],
    ColumnRole.SALES: [
        "total sales", "total_sales", "order amount", "order_amount",
        "sale amount", "sale_amount", "net sales", "net_sales",
        "sales", "revenue", "amount",
    ],
    ColumnRole.QUANTITY: [
        "quantity", "qty", "units", "num units", "num_units",
    ],
    ColumnRole.PROFIT: [
        "net profit", "net_profit",
        "profit", "margin", "earnings",
    ],
    ColumnRole.REGION: ["region", "area", "territory"],
    ColumnRole.STATE: ["state", "province"],
    ColumnRole.CITY: ["city", "town", "municipality"],
    ColumnRole.SEGMENT: [
        "customer segment", "customer_segment",
        "segment", "market segment",
    ],
    ColumnRole.DISCOUNT: [
        "discount %", "discount_pct", "discount rate", "discount_rate",
        "discount",
    ],
    ColumnRole.CHURN: [
        "churn", "churned", "churn flag", "churn_flag",
        "churn status", "churn_status", "customer_churn",
        "attrition",
    ],
}

# Roles whose values are expected to be non-negative
POSITIVE_ONLY_ROLES: frozenset[ColumnRole] = frozenset({
    ColumnRole.SALES, ColumnRole.QUANTITY,
})


# ---------------------------------------------------------------------------
# Dataclass definitions
# ---------------------------------------------------------------------------
@dataclass
class ColumnMapping:
    """Maps a DataFrame column to a business role."""
    original_name: str
    standardized_name: str
    role: ColumnRole
    sql_name: str = ""

    def __post_init__(self) -> None:
        if not self.sql_name:
            self.sql_name = re.sub(r"[^a-z0-9]+", "_", self.standardized_name).strip("_")


@dataclass
class LoadResult:
    """Result of loading and parsing a CSV file."""
    dataframe: pd.DataFrame
    column_mappings: list[ColumnMapping]
    file_name: str
    file_size_bytes: int
    encoding: str
    total_rows: int
    total_columns: int
    warnings: list[str] = field(default_factory=list)


@dataclass
class CleaningReport:
    """Detailed summary of cleaning operations."""
    original_rows: int
    cleaned_rows: int
    empty_rows_removed: int
    duplicates_removed: int
    missing_before: int
    missing_after: int
    nulls_filled: int
    type_conversions: dict[str, str] = field(default_factory=dict)
    columns_numeric_converted: list[str] = field(default_factory=list)
    columns_date_converted: list[str] = field(default_factory=list)
    invalid_values_detected: int = 0
    invalid_dates_detected: int = 0
    categorical_normalizations: int = 0
    warnings: list[str] = field(default_factory=list)


@dataclass
class OutlierInfo:
    """Outlier details for a single column."""
    column: str
    count: int
    percentage: float
    lower_bound: float
    upper_bound: float


@dataclass
class ValidationWarning:
    """A single validation finding."""
    category: str
    message: str
    severity: str  # "info", "warning", "critical"


@dataclass
class QualityScore:
    """Calculated data quality score with breakdown."""
    score: float
    category: str
    formula: str
    breakdown: dict[str, float] = field(default_factory=dict)


@dataclass
class DataQualityReport:
    """Full validation + quality analysis result."""
    quality_score: QualityScore
    warnings: list[ValidationWarning] = field(default_factory=list)
    outliers: list[OutlierInfo] = field(default_factory=list)
    validation_checks: dict[str, Any] = field(default_factory=dict)


@dataclass
class ColumnProfile:
    """Profiling data for a single column."""
    name: str
    dtype: str
    role: ColumnRole
    non_null_count: int
    null_count: int
    null_pct: float
    unique_count: int
    sample_values: list[Any] = field(default_factory=list)
    mean: float | None = None
    median: float | None = None
    std: float | None = None
    min_val: Any = None
    max_val: Any = None
    top_values: dict[str, int] = field(default_factory=dict)
    min_date: str | None = None
    max_date: str | None = None


@dataclass
class ProfileReport:
    """Comprehensive profiling results for a DataFrame."""
    total_rows: int
    total_columns: int
    column_profiles: list[ColumnProfile] = field(default_factory=list)
    numeric_columns: list[str] = field(default_factory=list)
    categorical_columns: list[str] = field(default_factory=list)
    date_columns: list[str] = field(default_factory=list)
    duplicate_rows: int = 0
    total_missing_cells: int = 0
    memory_usage_mb: float = 0.0


# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------
COMMON_ENCODINGS = [
    "utf-8", "utf-8-sig", "latin-1", "iso-8859-1",
    "cp1252", "cp437", "utf-16", "ascii",
]


def detect_encoding(file_bytes: bytes) -> str:
    """Detect the encoding of raw file bytes using chardet."""
    import chardet

    raw = file_bytes[:1_000_000]
    result = chardet.detect(raw)
    detected = result.get("encoding", "utf-8") or "utf-8"
    alias_map = {"ascii": "utf-8", "windows-1252": "cp1252"}
    return alias_map.get(detected.lower(), detected)


def safe_read_csv(file_bytes: bytes, file_name: str) -> pd.DataFrame:
    """Read CSV bytes into a DataFrame, trying multiple encodings."""
    detected = detect_encoding(file_bytes)
    attempts = [detected] + [e for e in COMMON_ENCODINGS if e != detected]

    last_error: Exception | None = None
    for enc in attempts:
        try:
            df = pd.read_csv(
                io.BytesIO(file_bytes),
                encoding=enc,
                on_bad_lines="warn",
                low_memory=False,
            )
            return df
        except (UnicodeDecodeError, pd.errors.ParserError) as exc:
            last_error = exc
            continue

    raise ValueError(
        f"Unable to read '{file_name}' with any supported encoding. "
        f"Last error: {last_error}"
    )


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------
def format_bytes(size_bytes: int) -> str:
    """Human-readable file size."""
    for unit in ("B", "KB", "MB", "GB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024  # type: ignore[assignment]
    return f"{size_bytes:.1f} TB"


def format_number(n: int | float) -> str:
    """Human-readable number with thousand separators."""
    return f"{n:,.0f}" if isinstance(n, int) else f"{n:,.2f}"


# ---------------------------------------------------------------------------
# Column name standardization
# ---------------------------------------------------------------------------
def standardize_column_name(name: str) -> str:
    """Normalize a column name to a consistent lowercase, underscored form.

    - Lowercases
    - Replaces hyphens/spaces with underscores
    - Collapses multiple underscores
    - Strips leading/trailing underscores
    """
    s = str(name).strip().lower()
    s = re.sub(r"[\s\-]+", "_", s)
    s = re.sub(r"_+", "_", s)
    s = s.strip("_")
    return s


# ---------------------------------------------------------------------------
# Numeric / date probing (used by cleaning and validation)
# ---------------------------------------------------------------------------
def probe_numeric(series: pd.Series) -> tuple[bool, int]:
    """Check if a string/object series can be converted to numeric.

    Returns (can_convert, count_of_coercible_values).
    """
    if pd.api.types.is_numeric_dtype(series):
        return True, int(series.count())

    sample = series.dropna().head(500)
    if sample.empty:
        return False, 0

    coerced = pd.to_numeric(sample.astype(str).str.replace(r"[^\d.\-]", "", regex=True), errors="coerce")
    valid = coerced.notna().sum()
    return valid / len(sample) >= 0.8, int(valid)


def probe_datetime(series: pd.Series) -> tuple[bool, int]:
    """Check if a string/object series can be parsed as dates.

    Returns (can_convert, count_of_parseable_values).
    """
    if pd.api.types.is_datetime64_any_dtype(series):
        return True, int(series.count())

    sample = series.dropna().head(500)
    if sample.empty:
        return False, 0

    parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
    valid = parsed.notna().sum()
    return valid / len(sample) >= 0.8, int(valid)
