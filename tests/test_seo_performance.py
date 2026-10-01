import pandas as pd
import pytest

from src.data.schemas import col
from src.analysis.seo_performance.metrics import aggregate_metrics, filter_site_data
from src.analysis.seo_performance.trends import daily_trends, monthly_trends, dimension_performance
from src.analysis.seo_performance.comparisons import compare_recent_periods


# Build a small deterministic dataset for performance tests.
def sample_data():
    return pd.DataFrame({
        col("date"): pd.to_datetime(["2026-01-30", "2026-01-31", "2026-02-01", "2026-02-02"]),
        col("country"): ["DE", "DE", "FR", "DE"],
        col("device_category"): ["mobile", "desktop", "mobile", "mobile"],
        col("impressions"): [100, 300, 0, 100],
        col("clicks"): [10, 60, 0, 20],
        col("ctr"): [0.1, 0.2, 0.0, 0.2],
        col("position"): [2.0, 6.0, 3.0, 4.0]
    })


# Verify CTR and position use correct aggregation weights.
def test_weighted_metrics():
    result = aggregate_metrics(sample_data(), []).iloc[0]
    assert result[col("impressions")] == 500
    assert result[col("clicks")] == 90
    assert result[col("ctr")] == pytest.approx(0.18)
    assert result[col("position")] == pytest.approx(4.8)


# Verify daily trends retain chronological order.
def test_daily_trends():
    result = daily_trends(sample_data())
    assert len(result) == 4
    assert result.iloc[0][col("date")] == pd.Timestamp("2026-01-30")


# Verify monthly trends aggregate by calendar month.
def test_monthly_trends():
    result = monthly_trends(sample_data())
    assert result[col("clicks")].tolist() == [70, 20]
    assert result["month"].tolist() == [pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01")]


# Verify filters restrict the requested dimensions.
def test_filter_site_data():
    result = filter_site_data(sample_data(), country="DE", device="mobile")
    assert len(result) == 2


# Verify device breakdown uses the expected grouping.
def test_dimension_performance():
    result = dimension_performance(sample_data(), col("device_category"))
    assert set(result[col("device_category")]) == {"mobile", "desktop"}
    with pytest.raises(ValueError):
        dimension_performance(sample_data(), col("query"))


# Verify complete comparison windows and numeric changes.
def test_period_comparison():
    periods, changes = compare_recent_periods(sample_data(), 2)
    assert periods[col("clicks")].tolist() == [70, 20]
    assert changes.iloc[0]["clicks_change"] == -50
    assert changes.iloc[0]["clicks_change_pct"] == pytest.approx(-50 / 70 * 100)


# Reject comparisons where a calendar day is absent.
def test_incomplete_period():
    df = sample_data().loc[lambda data: data[col("date")] != pd.Timestamp("2026-01-31")]
    with pytest.raises(ValueError, match="Incomplete previous period"):
        compare_recent_periods(df, 2)


# Reject nonpositive comparison windows.
def test_invalid_period():
    with pytest.raises(ValueError):
        compare_recent_periods(sample_data(), 0)


# Handle zero impressions without inventing a position.
def test_zero_impressions():
    result = aggregate_metrics(sample_data().iloc[[2]], []).iloc[0]
    assert result[col("ctr")] == 0
    assert pd.isna(result[col("position")])
