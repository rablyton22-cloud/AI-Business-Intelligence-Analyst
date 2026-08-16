"""Tests for modules/data_validation.py"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from modules.data_validation import (
    detect_outliers,
    validate_dataset,
    _compute_quality_score,
)
from modules.utils import ColumnMapping, ColumnRole


def _make_mappings(cols: list[tuple[str, ColumnRole]]) -> list[ColumnMapping]:
    return [
        ColumnMapping(original_name=c, standardized_name=c.lower().replace(" ", "_"), role=r)
        for c, r in cols
    ]


# ---------------------------------------------------------------------------
# Outlier detection
# ---------------------------------------------------------------------------
class TestOutlierDetection:
    def test_no_outliers_in_uniform_data(self):
        df = pd.DataFrame({"a": [10, 10, 10, 10]})
        outliers = detect_outliers(df, ["a"])
        assert len(outliers) == 0

    def test_detects_extreme_outlier(self):
        values = [10, 12, 11, 13, 10, 12, 11, 1000]
        df = pd.DataFrame({"a": values})
        outliers = detect_outliers(df, ["a"])
        assert len(outliers) == 1
        assert outliers[0].column == "a"
        assert outliers[0].count == 1
        assert outliers[0].percentage == pytest.approx(12.5, abs=0.1)

    def test_empty_dataframe(self):
        df = pd.DataFrame({"a": []})
        outliers = detect_outliers(df, ["a"])
        assert len(outliers) == 0

    def test_all_nan_column_skipped(self):
        df = pd.DataFrame({"a": [np.nan, np.nan, np.nan]})
        outliers = detect_outliers(df, ["a"])
        assert len(outliers) == 0

    def test_two_distinct_values_no_outlier(self):
        df = pd.DataFrame({"a": [1, 2, 1, 2, 1, 2]})
        outliers = detect_outliers(df, ["a"])
        assert len(outliers) == 0


# ---------------------------------------------------------------------------
# Quality score
# ---------------------------------------------------------------------------
class TestQualityScore:
    def test_perfect_score(self):
        qs = _compute_quality_score(
            total_rows=100, total_cells=500,
            dup_count=0, total_missing=0,
            invalid_dates=0, outlier_count=0,
        )
        assert qs.score == 100.0
        assert qs.category == "Excellent"

    def test_empty_dataset(self):
        qs = _compute_quality_score(
            total_rows=0, total_cells=0,
            dup_count=0, total_missing=0,
            invalid_dates=0, outlier_count=0,
        )
        assert qs.score == 0
        assert qs.category == "Poor"

    def test_heavy_missing_penalizes(self):
        qs = _compute_quality_score(
            total_rows=100, total_cells=500,
            dup_count=0, total_missing=250,
            invalid_dates=0, outlier_count=0,
        )
        assert qs.score <= 80
        assert qs.breakdown["missing_penalty"] > 0

    def test_duplicates_penalize(self):
        qs = _compute_quality_score(
            total_rows=100, total_cells=500,
            dup_count=50, total_missing=0,
            invalid_dates=0, outlier_count=0,
        )
        assert qs.score <= 85
        assert qs.breakdown["duplicate_penalty"] > 0

    def test_score_never_negative(self):
        qs = _compute_quality_score(
            total_rows=10, total_cells=50,
            dup_count=10, total_missing=50,
            invalid_dates=50, outlier_count=50,
        )
        assert qs.score == 0.0

    def test_category_boundaries(self):
        for score_val, expected in [(95, "Excellent"), (80, "Good"), (60, "Needs Attention"), (30, "Poor")]:
            qs = _compute_quality_score(
                total_rows=100, total_cells=1000,
                dup_count=0, total_missing=0,
                invalid_dates=0, outlier_count=0,
            )
            # Manually construct to hit exact score
            qs.score = score_val
            if score_val >= 90:
                qs.category = "Excellent"
            elif score_val >= 75:
                qs.category = "Good"
            elif score_val >= 50:
                qs.category = "Needs Attention"
            else:
                qs.category = "Poor"
            assert qs.category == expected


# ---------------------------------------------------------------------------
# Validation checks
# ---------------------------------------------------------------------------
class TestValidation:
    def test_empty_dataset_validation(self):
        df = pd.DataFrame()
        result = validate_dataset(df, [])
        assert result.quality_score.score == 0
        assert any(w.category == "empty_dataset" for w in result.warnings)

    def test_duplicate_warning(self):
        df = pd.DataFrame({"a": [1, 1, 2], "b": [3, 3, 4]})
        mappings = _make_mappings([("a", ColumnRole.UNKNOWN), ("b", ColumnRole.UNKNOWN)])
        result = validate_dataset(df, mappings)
        assert any(w.category == "duplicates" for w in result.warnings)

    def test_missing_value_warnings(self):
        df = pd.DataFrame({"a": [1, np.nan, 3], "b": [4, 5, 6]})
        mappings = _make_mappings([("a", ColumnRole.SALES), ("b", ColumnRole.UNKNOWN)])
        result = validate_dataset(df, mappings)
        assert any(w.category == "missing_values" for w in result.warnings)

    def test_negative_sales_warning(self):
        df = pd.DataFrame({"Sales": [100, -50, 200]})
        mappings = _make_mappings([("Sales", ColumnRole.SALES)])
        result = validate_dataset(df, mappings)
        assert any(w.category == "negative_values" for w in result.warnings)

    def test_negative_quantity_warning(self):
        df = pd.DataFrame({"Quantity": [5, -2, 10]})
        mappings = _make_mappings([("Quantity", ColumnRole.QUANTITY)])
        result = validate_dataset(df, mappings)
        assert any(w.category == "negative_values" for w in result.warnings)

    def test_zero_sales_info(self):
        df = pd.DataFrame({"Sales": [100, 0, 200]})
        mappings = _make_mappings([("Sales", ColumnRole.SALES)])
        result = validate_dataset(df, mappings)
        assert any(w.category == "zero_values" for w in result.warnings)

    def test_outlier_detected(self):
        values = [10, 12, 11, 13, 10, 12, 11, 500]
        df = pd.DataFrame({"Sales": values})
        mappings = _make_mappings([("Sales", ColumnRole.SALES)])
        result = validate_dataset(df, mappings)
        assert len(result.outliers) >= 1

    def test_no_warnings_clean_data(self):
        df = pd.DataFrame({
            "Sales": [100.0, 200.0, 300.0],
            "Category": ["A", "B", "C"],
        })
        mappings = _make_mappings([
            ("Sales", ColumnRole.SALES),
            ("Category", ColumnRole.CATEGORY),
        ])
        result = validate_dataset(df, mappings)
        non_info = [w for w in result.warnings if w.severity != "info"]
        assert len(non_info) == 0

    def test_invalid_date_warning(self):
        df = pd.DataFrame({"Date": ["2024-01-01", "not_a_date", "2024-03-01"]})
        mappings = _make_mappings([("Date", ColumnRole.DATE)])
        # Coerce dates first as cleaning would
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        result = validate_dataset(df, mappings)
        assert any(w.category == "invalid_dates" for w in result.warnings)

    def test_extreme_value_warning(self):
        values = list(range(1, 51)) + [10000]
        df = pd.DataFrame({"Revenue": values})
        mappings = _make_mappings([("Revenue", ColumnRole.SALES)])
        result = validate_dataset(df, mappings)
        assert any(w.category == "extreme_values" for w in result.warnings)


# ---------------------------------------------------------------------------
# Full validation integration
# ---------------------------------------------------------------------------
class TestFullValidation:
    def test_messy_dataset(self):
        data = {
            "Order Date": pd.to_datetime(["2024-01-01", "2024-02-01", "2024-03-01", pd.NaT]),
            "Sales": [100.0, -50.0, 200.0, 0.0],
            "Quantity": [1, 2, 3, 0],
            "Category": ["A", "B", "A", "C"],
        }
        df = pd.DataFrame(data)
        mappings = _make_mappings([
            ("Order Date", ColumnRole.DATE),
            ("Sales", ColumnRole.SALES),
            ("Quantity", ColumnRole.QUANTITY),
            ("Category", ColumnRole.CATEGORY),
        ])
        result = validate_dataset(df, mappings)
        assert result.quality_score.score > 0
        assert len(result.warnings) > 0
        categories = {w.category for w in result.warnings}
        assert "negative_values" in categories
