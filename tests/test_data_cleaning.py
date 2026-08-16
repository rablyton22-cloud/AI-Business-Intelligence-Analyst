"""Tests for modules/data_cleaning.py"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from modules.data_cleaning import (
    clean_dataset,
    count_missing,
    handle_missing_values,
    remove_duplicates,
)
from modules.utils import ColumnMapping, ColumnRole


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _make_mappings(cols: list[tuple[str, ColumnRole]]) -> list[ColumnMapping]:
    return [
        ColumnMapping(original_name=c, standardized_name=c.lower().replace(" ", "_"), role=r)
        for c, r in cols
    ]


# ---------------------------------------------------------------------------
# Empty datasets
# ---------------------------------------------------------------------------
class TestEmptyDatasets:
    def test_completely_empty_df(self):
        df = pd.DataFrame()
        mappings: list[ColumnMapping] = []
        cleaned, report = clean_dataset(df, mappings)
        assert len(cleaned) == 0
        assert report.original_rows == 0
        assert report.cleaned_rows == 0

    def test_all_null_rows(self):
        df = pd.DataFrame({"a": [np.nan, np.nan], "b": [np.nan, np.nan]})
        mappings = _make_mappings([("a", ColumnRole.UNKNOWN), ("b", ColumnRole.UNKNOWN)])
        cleaned, report = clean_dataset(df, mappings)
        assert len(cleaned) == 0
        assert report.empty_rows_removed == 2

    def test_some_null_rows(self):
        df = pd.DataFrame({"a": [1.0, np.nan, 3.0], "b": [4.0, np.nan, 6.0]})
        mappings = _make_mappings([("a", ColumnRole.UNKNOWN), ("b", ColumnRole.UNKNOWN)])
        cleaned, report = clean_dataset(df, mappings)
        assert len(cleaned) == 2
        assert report.empty_rows_removed == 1


# ---------------------------------------------------------------------------
# Duplicate rows
# ---------------------------------------------------------------------------
class TestDuplicates:
    def test_exact_duplicates_removed(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
        mappings = _make_mappings([("a", ColumnRole.UNKNOWN), ("b", ColumnRole.UNKNOWN)])
        cleaned, report = clean_dataset(df, mappings)
        assert len(cleaned) == 2
        assert report.duplicates_removed == 1

    def test_no_duplicates(self):
        df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
        mappings = _make_mappings([("a", ColumnRole.UNKNOWN), ("b", ColumnRole.UNKNOWN)])
        cleaned, report = clean_dataset(df, mappings)
        assert report.duplicates_removed == 0

    def test_remove_duplicates_standalone(self):
        df = pd.DataFrame({"a": [1, 1, 1], "b": [2, 2, 2]})
        result, count = remove_duplicates(df)
        assert len(result) == 1
        assert count == 2


# ---------------------------------------------------------------------------
# Missing values
# ---------------------------------------------------------------------------
class TestMissingValues:
    def test_count_missing(self):
        df = pd.DataFrame({"a": [1, np.nan, 3], "b": [np.nan, np.nan, np.nan]})
        assert count_missing(df) == 4

    def test_handle_missing_none_strategy(self):
        df = pd.DataFrame({"a": [1.0, np.nan, 3.0]})
        mappings = _make_mappings([("a", ColumnRole.SALES)])
        result, filled = handle_missing_values(df, mappings, strategy="none")
        assert filled == 0
        assert result["a"].isna().sum() == 1

    def test_handle_missing_median(self):
        df = pd.DataFrame({"a": [10.0, np.nan, 30.0]})
        mappings = _make_mappings([("a", ColumnRole.SALES)])
        result, filled = handle_missing_values(df, mappings, strategy="median")
        assert filled == 1
        assert result["a"].iloc[1] == 20.0

    def test_handle_missing_mode(self):
        df = pd.DataFrame({"a": [5.0, 5.0, np.nan]})
        mappings = _make_mappings([("a", ColumnRole.UNKNOWN)])
        result, filled = handle_missing_values(df, mappings, strategy="mode")
        assert filled == 1
        assert result["a"].iloc[2] == 5.0

    def test_categorical_fill_unknown(self):
        df = pd.DataFrame({"a": ["yes", None, "no"]})
        mappings = _make_mappings([("a", ColumnRole.SEGMENT)])
        result, filled = handle_missing_values(df, mappings, strategy="median")
        assert filled == 1
        assert result["a"].iloc[1] == "Unknown"


# ---------------------------------------------------------------------------
# Numeric conversion
# ---------------------------------------------------------------------------
class TestNumericConversion:
    def test_sales_to_float(self):
        df = pd.DataFrame({"Sales": ["$100.50", "$200", "not_a_number"]})
        mappings = _make_mappings([("Sales", ColumnRole.SALES)])
        cleaned, report = clean_dataset(df, mappings)
        assert pd.api.types.is_numeric_dtype(cleaned["Sales"])
        assert "Sales" in report.columns_numeric_converted
        assert cleaned["Sales"].iloc[0] == pytest.approx(100.50, abs=0.01)
        assert cleaned["Sales"].iloc[1] == pytest.approx(200.0, abs=0.01)
        assert pd.isna(cleaned["Sales"].iloc[2])
        assert report.invalid_values_detected == 1

    def test_quantity_to_int64(self):
        df = pd.DataFrame({"Quantity": ["3", "5", "abc"]})
        mappings = _make_mappings([("Quantity", ColumnRole.QUANTITY)])
        cleaned, report = clean_dataset(df, mappings)
        assert str(cleaned["Quantity"].dtype) == "Int64"
        assert cleaned["Quantity"].iloc[0] == 3
        assert cleaned["Quantity"].iloc[1] == 5
        assert pd.isna(cleaned["Quantity"].iloc[2])

    def test_profit_with_currency_symbol(self):
        df = pd.DataFrame({"Profit": ["($50.00)", "$100", "$25.50"]})
        mappings = _make_mappings([("Profit", ColumnRole.PROFIT)])
        cleaned, report = clean_dataset(df, mappings)
        assert pd.api.types.is_numeric_dtype(cleaned["Profit"])
        assert cleaned["Profit"].iloc[0] == pytest.approx(-50.0, abs=0.5)


# ---------------------------------------------------------------------------
# Date parsing
# ---------------------------------------------------------------------------
class TestDateParsing:
    def test_valid_dates(self):
        df = pd.DataFrame({"Order Date": ["2024-01-15", "2024-02-20", "2024-03-10"]})
        mappings = _make_mappings([("Order Date", ColumnRole.DATE)])
        cleaned, report = clean_dataset(df, mappings)
        assert pd.api.types.is_datetime64_any_dtype(cleaned["Order Date"])
        assert "Order Date" in report.columns_date_converted
        assert report.invalid_dates_detected == 0

    def test_invalid_dates(self):
        df = pd.DataFrame({"Date": ["2024-01-15", "not a date", "2024-03-10"]})
        mappings = _make_mappings([("Date", ColumnRole.DATE)])
        cleaned, report = clean_dataset(df, mappings)
        assert report.invalid_dates_detected == 1
        assert pd.isna(cleaned["Date"].iloc[1])

    def test_mixed_date_formats(self):
        df = pd.DataFrame({"Date": ["01/15/2024", "2024-02-20", "Mar 10, 2024"]})
        mappings = _make_mappings([("Date", ColumnRole.DATE)])
        cleaned, report = clean_dataset(df, mappings)
        assert pd.api.types.is_datetime64_any_dtype(cleaned["Date"])


# ---------------------------------------------------------------------------
# Churn normalization
# ---------------------------------------------------------------------------
class TestChurnNormalization:
    def test_yes_no_to_binary(self):
        df = pd.DataFrame({"Churn": ["Yes", "No", "yes", "no", "maybe"]})
        mappings = _make_mappings([("Churn", ColumnRole.CHURN)])
        cleaned, report = clean_dataset(df, mappings)
        assert set(cleaned["Churn"].unique()).issubset({0, 1})
        assert "Churn" in report.type_conversions


# ---------------------------------------------------------------------------
# Whitespace handling
# ---------------------------------------------------------------------------
class TestWhitespace:
    def test_strip_and_normalize(self):
        df = pd.DataFrame({"Name": ["  Alice  ", "Bob   Smith", "  Charlie  "]})
        mappings = _make_mappings([("Name", ColumnRole.UNKNOWN)])
        cleaned, _ = clean_dataset(df, mappings)
        assert cleaned["Name"].iloc[0] == "Alice"
        assert cleaned["Name"].iloc[1] == "Bob Smith"
        assert cleaned["Name"].iloc[2] == "Charlie"


# ---------------------------------------------------------------------------
# Full pipeline integration
# ---------------------------------------------------------------------------
class TestFullPipeline:
    def test_mixed_dataset(self):
        data = {
            "Order ID": ["O1", "O2", "O2", "O4"],
            "Order Date": ["2024-01-01", "2024-02-15", "2024-02-15", "invalid"],
            "Sales": ["$100", "$200", "$200", "$50"],
            "Quantity": [1, 2, 2, 3],
            "Category": ["A", "B", "B", "A"],
        }
        df = pd.DataFrame(data)
        mappings = _make_mappings([
            ("Order ID", ColumnRole.ID),
            ("Order Date", ColumnRole.DATE),
            ("Sales", ColumnRole.SALES),
            ("Quantity", ColumnRole.QUANTITY),
            ("Category", ColumnRole.CATEGORY),
        ])
        cleaned, report = clean_dataset(df, mappings)
        assert report.original_rows == 4
        assert report.duplicates_removed == 1
        assert report.empty_rows_removed == 0
        assert len(cleaned) == 3
        assert pd.api.types.is_numeric_dtype(cleaned["Sales"])
        assert pd.api.types.is_datetime64_any_dtype(cleaned["Order Date"])
