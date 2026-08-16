"""Tests for modules/sql_engine.py"""

from __future__ import annotations

import pandas as pd
import pytest

from modules.sql_engine import init_database, execute_query, get_available_queries, _safe_table_name
from modules.utils import ColumnMapping, ColumnRole


def _make_df():
    return pd.DataFrame({
        "Order ID": ["O1", "O2", "O3", "O4"],
        "Order Date": pd.to_datetime(["2024-01-15", "2024-02-20", "2024-03-10", "2024-04-05"]),
        "Customer ID": ["C1", "C2", "C1", "C3"],
        "Product Name": ["Widget", "Gadget", "Widget", "Doohickey"],
        "Category": ["Electronics", "Electronics", "Furniture", "Furniture"],
        "Sales": [100.0, 200.0, 150.0, 300.0],
        "Quantity": [2, 1, 3, 1],
        "Profit": [20.0, 50.0, 30.0, 80.0],
        "Region": ["North", "South", "North", "West"],
    })


def _make_mappings():
    return [
        ColumnMapping("Order ID", "order_id", ColumnRole.ID),
        ColumnMapping("Order Date", "order_date", ColumnRole.DATE),
        ColumnMapping("Customer ID", "customer_id", ColumnRole.CUSTOMER_ID),
        ColumnMapping("Product Name", "product_name", ColumnRole.PRODUCT),
        ColumnMapping("Category", "category", ColumnRole.CATEGORY),
        ColumnMapping("Sales", "sales", ColumnRole.SALES),
        ColumnMapping("Quantity", "quantity", ColumnRole.QUANTITY),
        ColumnMapping("Profit", "profit", ColumnRole.PROFIT),
        ColumnMapping("Region", "region", ColumnRole.REGION),
    ]


class TestSafeTableName:
    def test_normal_name(self):
        assert _safe_table_name("sales_data") == "sales_data"

    def test_special_chars(self):
        assert _safe_table_name("my table!") == "my_table"

    def test_empty(self):
        assert _safe_table_name("") == "sales_data"


class TestDatabaseInit:
    def test_init_and_query(self):
        df = _make_df()
        table = init_database(df, "test_table")
        result = execute_query(f"SELECT COUNT(*) as cnt FROM {table}")
        assert result["cnt"].iloc[0] == 4

    def test_sum_query(self):
        df = _make_df()
        table = init_database(df)
        result = execute_query(f"SELECT SUM(Sales) as total FROM {table}")
        assert result["total"].iloc[0] == pytest.approx(750.0)

    def test_group_by(self):
        df = _make_df()
        table = init_database(df)
        result = execute_query(f"SELECT Category, SUM(Sales) as total FROM {table} GROUP BY Category")
        assert len(result) == 2


class TestSQLSafety:
    def test_rejects_drop(self):
        with pytest.raises(ValueError, match="Destructive"):
            execute_query("DROP TABLE sales_data")

    def test_rejects_delete(self):
        with pytest.raises(ValueError, match="Destructive"):
            execute_query("DELETE FROM sales_data")

    def test_rejects_insert(self):
        with pytest.raises(ValueError, match="Destructive"):
            execute_query("INSERT INTO sales_data VALUES (1)")

    def test_rejects_non_select(self):
        with pytest.raises(ValueError):
            execute_query("UPDATE sales_data SET Sales = 0")


class TestAvailableQueries:
    def test_queries_generated(self):
        mappings = _make_mappings()
        queries = get_available_queries(mappings)
        assert "top_products_by_revenue" in queries
        assert "monthly_revenue" in queries
        assert "revenue_by_category" in queries
        assert "top_customers" in queries
        assert "revenue_by_region" in queries

    def test_queries_without_columns(self):
        queries = get_available_queries([])
        assert len(queries) == 0
