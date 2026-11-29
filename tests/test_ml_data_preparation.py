import pandas as pd
import pytest

from src.analysis.machine_learning.data_preparation import (
    aggregate_weekly_data,
)


# Verify weekly aggregation and weighted metric calculations.
def test_weekly_aggregation():

    df = pd.DataFrame({
        "landing_page": [
            "https://example.com/blog/1",
            "https://example.com/blog/1",
        ],
        "date": ["2026-06-01", "2026-06-02"],
        "impressions": [100, 300],
        "clicks": [5, 3],
        "avg_position": [3.0, 7.0],
    })

    result = aggregate_weekly_data(df)

    assert len(result) == 1
    assert result.iloc[0]["impressions"] == 400
    assert result.iloc[0]["clicks"] == 8
    assert result.iloc[0]["CTR"] == pytest.approx(0.02)
    assert result.iloc[0]["avg_position"] == pytest.approx(6.0)
    assert result.iloc[0]["page_type"] == "blog"


# Verify that different weeks remain separate.
def test_week_separation():

    df = pd.DataFrame({
        "landing_page": [
            "https://example.com/item/1",
            "https://example.com/item/1",
        ],
        "date": ["2026-06-07", "2026-06-08"],
        "impressions": [100, 200],
        "clicks": [5, 10],
        "avg_position": [3.0, 4.0],
    })

    result = aggregate_weekly_data(df)

    assert len(result) == 2
    assert result["week_start"].nunique() == 2


# Verify that different pages remain separate.
def test_page_separation():

    df = pd.DataFrame({
        "landing_page": [
            "https://example.com/blog/1",
            "https://example.com/item/1",
        ],
        "date": ["2026-06-01", "2026-06-01"],
        "impressions": [100, 200],
        "clicks": [5, 10],
        "avg_position": [3.0, 4.0],
    })

    result = aggregate_weekly_data(df)

    assert len(result) == 2
    assert set(result["page_type"]) == {"blog", "item"}


# Verify that missing required columns raise an error.
def test_missing_required_columns():

    df = pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        aggregate_weekly_data(df)


# Verify that observations with zero impressions are excluded.
def test_zero_impressions():

    df = pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"],
        "date": ["2026-06-01"],
        "impressions": [0],
        "clicks": [0],
        "avg_position": [3.0],
    })

    result = aggregate_weekly_data(df)

    assert result.empty