"""SQLite-based analytical SQL engine."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from modules.utils import ColumnMapping, ColumnRole, SQL_DIR

_TABLE_NAME = "sales_data"
_conn: sqlite3.Connection | None = None


def _safe_table_name(name: str) -> str:
    """Sanitize a string for use as a SQLite table name."""
    safe = re.sub(r"[^a-zA-Z0-9_]", "_", name).strip("_")
    return safe or "sales_data"


def _get_conn() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(":memory:", check_same_thread=False)
        _conn.execute("PRAGMA journal_mode=WAL")
    return _conn


def init_database(df: pd.DataFrame, table_name: str = _TABLE_NAME) -> str:
    """Load a DataFrame into an in-memory SQLite database.

    Returns the actual table name used.
    """
    conn = _get_conn()
    safe_name = _safe_table_name(table_name)

    df_copy = df.copy()
    for col in df_copy.columns:
        if pd.api.types.is_datetime64_any_dtype(df_copy[col]):
            df_copy[col] = df_copy[col].dt.strftime("%Y-%m-%d")
        elif pd.api.types.is_extension_array_dtype(df_copy[col]):
            df_copy[col] = df_copy[col].astype(object).where(df_copy[col].notna(), None)

    df_copy.to_sql(safe_name, conn, if_exists="replace", index=False)
    return safe_name


def get_table_name() -> str:
    return _TABLE_NAME


def execute_query(sql: str) -> pd.DataFrame:
    """Execute a read-only SQL query and return results as a DataFrame."""
    conn = _get_conn()

    normalized = sql.strip().upper()
    forbidden = ("DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "CREATE", "TRUNCATE")
    for word in forbidden:
        if re.search(rf"\b{word}\b", normalized):
            raise ValueError(f"Destructive SQL detected: '{word}' is not allowed.")

    if not normalized.startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed.")

    return pd.read_sql_query(sql, conn)


def get_table_schema() -> dict[str, str]:
    """Return {column_name: sqlite_type} for the loaded table."""
    conn = _get_conn()
    try:
        cursor = conn.execute(f"PRAGMA table_info({_TABLE_NAME})")
        return {row[1]: row[2] for row in cursor.fetchall()}
    except sqlite3.OperationalError:
        return {}


def get_available_queries(mappings: list[ColumnMapping]) -> dict[str, dict[str, Any]]:
    """Return available predefined queries based on detected column roles."""
    role_map = {m.role: m.original_name for m in mappings}
    queries: dict[str, dict[str, Any]] = {}

    if ColumnRole.PRODUCT in role_map and ColumnRole.SALES in role_map:
        product = role_map[ColumnRole.PRODUCT]
        sales = role_map[ColumnRole.SALES]
        queries["top_products_by_revenue"] = {
            "title": "Top Products by Revenue",
            "sql": f"SELECT [{product}] AS product, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{product}] ORDER BY total_revenue DESC",
            "requires": [product, sales],
        }
        queries["bottom_products_by_revenue"] = {
            "title": "Bottom Products by Revenue",
            "sql": f"SELECT [{product}] AS product, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{product}] ORDER BY total_revenue ASC",
            "requires": [product, sales],
        }

    if ColumnRole.PRODUCT in role_map and ColumnRole.QUANTITY in role_map:
        product = role_map[ColumnRole.PRODUCT]
        qty = role_map[ColumnRole.QUANTITY]
        queries["top_products_by_quantity"] = {
            "title": "Top Products by Quantity Sold",
            "sql": f"SELECT [{product}] AS product, SUM([{qty}]) AS total_quantity FROM {_TABLE_NAME} GROUP BY [{product}] ORDER BY total_quantity DESC",
            "requires": [product, qty],
        }

    if ColumnRole.CATEGORY in role_map and ColumnRole.SALES in role_map:
        cat = role_map[ColumnRole.CATEGORY]
        sales = role_map[ColumnRole.SALES]
        queries["revenue_by_category"] = {
            "title": "Revenue by Category",
            "sql": f"SELECT [{cat}] AS category, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{cat}] ORDER BY total_revenue DESC",
            "requires": [cat, sales],
        }

    if ColumnRole.CATEGORY in role_map and ColumnRole.PROFIT in role_map:
        cat = role_map[ColumnRole.CATEGORY]
        profit = role_map[ColumnRole.PROFIT]
        queries["profit_by_category"] = {
            "title": "Profit by Category",
            "sql": f"SELECT [{cat}] AS category, ROUND(SUM([{profit}]), 2) AS total_profit FROM {_TABLE_NAME} GROUP BY [{cat}] ORDER BY total_profit DESC",
            "requires": [cat, profit],
        }

    if ColumnRole.DATE in role_map and ColumnRole.SALES in role_map:
        date_col = role_map[ColumnRole.DATE]
        sales = role_map[ColumnRole.SALES]
        queries["monthly_revenue"] = {
            "title": "Monthly Revenue",
            "sql": (
                f"SELECT strftime('%Y-%m', [{date_col}]) AS month, "
                f"ROUND(SUM([{sales}]), 2) AS total_revenue "
                f"FROM {_TABLE_NAME} "
                f"WHERE [{date_col}] IS NOT NULL "
                f"GROUP BY month ORDER BY month"
            ),
            "requires": [date_col, sales],
        }

    if ColumnRole.CUSTOMER_ID in role_map and ColumnRole.SALES in role_map:
        cust = role_map[ColumnRole.CUSTOMER_ID]
        sales = role_map[ColumnRole.SALES]
        queries["top_customers"] = {
            "title": "Top Customers by Revenue",
            "sql": f"SELECT [{cust}] AS customer, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{cust}] ORDER BY total_revenue DESC LIMIT 20",
            "requires": [cust, sales],
        }

    if ColumnRole.REGION in role_map and ColumnRole.SALES in role_map:
        region = role_map[ColumnRole.REGION]
        sales = role_map[ColumnRole.SALES]
        queries["revenue_by_region"] = {
            "title": "Revenue by Region",
            "sql": f"SELECT [{region}] AS region, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{region}] ORDER BY total_revenue DESC",
            "requires": [region, sales],
        }

    if ColumnRole.STATE in role_map and ColumnRole.SALES in role_map:
        state = role_map[ColumnRole.STATE]
        sales = role_map[ColumnRole.SALES]
        queries["revenue_by_state"] = {
            "title": "Revenue by State",
            "sql": f"SELECT [{state}] AS state, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{state}] ORDER BY total_revenue DESC",
            "requires": [state, sales],
        }

    if ColumnRole.CITY in role_map and ColumnRole.SALES in role_map:
        city = role_map[ColumnRole.CITY]
        sales = role_map[ColumnRole.SALES]
        queries["revenue_by_city"] = {
            "title": "Revenue by City",
            "sql": f"SELECT [{city}] AS city, ROUND(SUM([{sales}]), 2) AS total_revenue FROM {_TABLE_NAME} GROUP BY [{city}] ORDER BY total_revenue DESC",
            "requires": [city, sales],
        }

    return queries


def load_sql_file(filename: str) -> str:
    """Load a SQL file from the sql/ directory."""
    path = SQL_DIR / filename
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""
