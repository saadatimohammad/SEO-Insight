import pandas as pd
import pytest

from src.analysis.machine_learning.data_preparation import (
    aggregate_weekly_data,
)


# Define independent page type patterns for testing.
@pytest.fixture
def page_type_patterns():

    return {
        "article": ["/blog/"],
        "category": ["/collection/"],
        "product": ["/item/"],
    }


# Verify weekly aggregation and weighted metric calculations.
def test_weekly_aggregation(page_type_patterns):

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

    result = aggregate_weekly_data(df, page_type_patterns)

    assert len(result) == 1
    assert result.iloc[0]["impressions"] == 400
    assert result.iloc[0]["clicks"] == 8
    assert result.iloc[0]["CTR"] == pytest.approx(0.02)
    assert result.iloc[0]["avg_position"] == pytest.approx(6.0)
    assert result.iloc[0]["page_type"] == "article"


# Verify that different weeks remain separate.
def test_week_separation(page_type_patterns):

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

    result = aggregate_weekly_data(df, page_type_patterns)

    assert len(result) == 2
    assert result["week_start"].nunique() == 2


# Verify that different pages remain separate.
def test_page_separation(page_type_patterns):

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

    result = aggregate_weekly_data(df, page_type_patterns)

    assert len(result) == 2
    assert set(result["page_type"]) == {
        "article",
        "product",
    }


# Verify that missing required columns raise an error.
def test_missing_required_columns(page_type_patterns):

    df = pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        aggregate_weekly_data(df, page_type_patterns)


# Verify that observations with zero impressions are excluded.
def test_zero_impressions(page_type_patterns):

    df = pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"],
        "date": ["2026-06-01"],
        "impressions": [0],
        "clicks": [0],
        "avg_position": [3.0],
    })

    result = aggregate_weekly_data(df, page_type_patterns)

    assert result.empty


# Verify that configured page type patterns are applied.
@pytest.mark.parametrize(
    "url, expected_type",
    [
        ("https://example.com/blog/1", "article"),
        ("https://example.com/item/1", "product"),
        ("https://example.com/collection/1", "category"),
        ("https://example.com/page/1", "other"),
        ("https://example.com/", "other"),
    ],
)
def test_page_type_classification(
    page_type_patterns,
    url,
    expected_type,
):

    df = pd.DataFrame({
        "landing_page": [url],
        "date": ["2026-06-01"],
        "impressions": [100],
        "clicks": [5],
        "avg_position": [3.0],
    })

    result = aggregate_weekly_data(df, page_type_patterns)

    assert result.iloc[0]["page_type"] == expected_type


# Verify that custom page type patterns are supported.
def test_custom_page_type_patterns():

    df = pd.DataFrame({
        "landing_page": ["https://example.com/news/1"],
        "date": ["2026-06-01"],
        "impressions": [100],
        "clicks": [5],
        "avg_position": [3.0],
    })

    result = aggregate_weekly_data(
        df,
        page_type_patterns={"news": ["/news/"]},
    )

    assert result.iloc[0]["page_type"] == "news"


# Verify that empty page type patterns are rejected.
def test_empty_page_type_patterns():

    df = pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"],
        "date": ["2026-06-01"],
        "impressions": [100],
        "clicks": [5],
        "avg_position": [3.0],
    })

    with pytest.raises(ValueError, match="Page type patterns"):
        aggregate_weekly_data(df, page_type_patterns={})