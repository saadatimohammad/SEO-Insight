import pandas as pd
import pytest

from src.data.schemas import COLUMN_NAMES, col, get_dataset_schema
from src.data.preparation.data_cleaning import process_dataset, separate_invalid_numeric_records
from src.data.validation.validation import validate_metrics
from src.analysis.seo_performance.metrics import aggregate_metrics
from src.analysis.seo_performance.trends import daily_trends, monthly_trends, dimension_performance
from src.analysis.seo_performance.comparisons import compare_recent_periods


# Build representative site records using source export column names.
def raw_site_data():
    return pd.DataFrame({
        "Date": ["2026-01-01", "2026-01-02"],
        "Country": ["Germany", "Germany"],
        "Device Category": ["desktop", "mobile"],
        "Impressions": [100, 200],
        "Clicks": [10, 30],
        "Site CTR": [0.1, 0.15],
        "Average Position": [5.0, 8.0],
    })


# Verify the default schema contract and canonical column normalization.
def test_default_contract():
    result = process_dataset(raw_site_data(), "site")
    assert list(result.columns) == get_dataset_schema("site")["columns"]
    assert result[col("ctr")].tolist() == [0.1, 0.15]
    assert result[col("position")].tolist() == [5.0, 8.0]


# Verify changing the central names propagates through cleaning and analytics.
def test_renamed_columns_propagate(monkeypatch):
    monkeypatch.setitem(COLUMN_NAMES, "ctr", "click_through_rate")
    monkeypatch.setitem(COLUMN_NAMES, "position", "mean_rank")
    result = process_dataset(raw_site_data(), "site")
    assert "click_through_rate" in result.columns
    assert "mean_rank" in result.columns
    assert "CTR" not in result.columns
    assert "avg_position" not in result.columns
    assert list(result.columns) == get_dataset_schema("site")["columns"]
    totals = aggregate_metrics(result, [])
    assert totals["click_through_rate"].iloc[0] == pytest.approx(40 / 300)
    assert totals["mean_rank"].iloc[0] == pytest.approx(7.0)
    assert list(daily_trends(result)["click_through_rate"]) == pytest.approx([0.1, 0.15])
    assert len(monthly_trends(result)) == 1
    assert len(dimension_performance(result, "device_category")) == 2
    periods, changes = compare_recent_periods(result, 1)
    assert "click_through_rate" in periods.columns
    assert "mean_rank_change" in changes.columns
    bad = result.copy()
    bad.loc[0, "click_through_rate"] = 2
    with pytest.raises(ValueError, match="Business validation failed"):
        validate_metrics(bad)
    accepted, rejected = separate_invalid_numeric_records(bad)
    assert len(accepted) == 1
    assert len(rejected) == 1


# Verify duplicate aliases do not silently overwrite conflicting source columns.
def test_conflicting_source_aliases():
    data = raw_site_data()
    data["CTR"] = [0.1, 0.15]
    with pytest.raises(ValueError, match="Duplicate column names"):
        process_dataset(data, "site")
