import pandas as pd
import pytest

from src.analysis.seo_opportunities.ctr.core import (
    analyze_ctr_opportunities, classify_opportunity, split_periods,
    validate_evaluation_days, wilson_interval,
)


# Reject invalid periods and accept any integer between seven and ninety days.
def test_period_validation():
    assert validate_evaluation_days(14) == 14
    assert validate_evaluation_days(45) == 45
    for value in (6, 91, 30.0, True):
        with pytest.raises(ValueError):
            validate_evaluation_days(value)


# Anchor the evaluation window to the latest available data date.
def test_historical_anchor():
    df = pd.DataFrame({"date": pd.to_datetime(["2026-01-01", "2026-03-01", "2026-03-30"])})
    training, evaluation, start, end = split_periods(df, 30)
    assert str(start.date()) == "2026-03-01"
    assert str(end.date()) == "2026-03-30"
    assert len(training) == 1
    assert len(evaluation) == 2


# Check the interval remains within valid CTR limits.
def test_wilson_interval():
    low, high = wilson_interval(20, 1000)
    assert 0 <= low < 0.02 < high <= 1


# Verify the ranking policy is independent of the benchmark model.
def test_position_policy():
    assert classify_opportunity(5, 100, True) == "primary"
    assert classify_opportunity(12, 100, True) == "conditional"
    assert classify_opportunity(12, 100, False) == "review"
    assert classify_opportunity(18, 100, True) == "outside_ctr_focus"


# Calculate opportunities using historical peers rather than the target page itself.
def test_opportunities():
    rows = []
    for day in pd.date_range("2026-01-01", periods=50):
        for page, clicks, position in (("https://example.com/a", 50, 5.0), ("https://example.com/b", 40, 5.5), ("https://example.com/c", 10, 5.2)):
            rows.append({"landing_page": page, "date": day, "impressions": 1000,
                         "clicks": clicks, "CTR": clicks / 1000, "avg_position": position})
    result = analyze_ctr_opportunities(pd.DataFrame(rows), 14)
    assert len(result) == 3
    assert set(result["evaluation_days"]) == {14}
    assert result["expected_ctr"].notna().all()
    assert result.loc[result["landing_page"] == "https://example.com/c", "potential_clicks"].iloc[0] > 0


# Return no fabricated expected CTR when historical peer data is unavailable.
def test_no_history():
    df = pd.DataFrame([{"landing_page": "https://example.com/a", "date": "2026-01-01", "impressions": 100,
                        "clicks": 2, "CTR": 0.02, "avg_position": 5}])
    result = analyze_ctr_opportunities(df, 30)
    assert pd.isna(result["expected_ctr"].iloc[0])
    assert result["opportunity_status"].iloc[0] == "insufficient_data"
