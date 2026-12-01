
import pandas as pd
import pytest

from src.analysis.machine_learning.data_preparation import (
    prepare_daily_data,
)


# Define independent page type patterns for testing.
@pytest.fixture
def page_type_patterns():

    return {
        "article": ["/blog/"],
        "category": ["/collection/"],
        "product": ["/item/"],
    }


# Create reusable daily sample data.
@pytest.fixture
def daily_data():

    return pd.DataFrame({
        "landing_page": [
            "https://example.com/blog/1",
            "https://example.com/blog/1",
        ],
        "date": ["2026-06-03", "2026-06-04"],
        "impressions": [100, 300],
        "clicks": [5, 3],
        "avg_position": [3.0, 7.0],
    })


# Verify that daily observations are not aggregated.
def test_daily_observations_preserved(
    daily_data,
    page_type_patterns,
):

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert len(result) == 2
    assert result["date"].nunique() == 2
    assert result["impressions"].tolist() == [100, 300]
    assert result["clicks"].tolist() == [5, 3]
    assert result["CTR"].tolist() == pytest.approx(
        [0.05, 0.01]
    )
    assert result["avg_position"].tolist() == [3.0, 7.0]


# Verify that different pages remain separate.
def test_page_separation(
    daily_data,
    page_type_patterns,
):

    daily_data["landing_page"] = [
        "https://example.com/blog/1",
        "https://example.com/item/1",
    ]

    daily_data["date"] = "2026-06-03"

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert len(result) == 2
    assert result["date"].nunique() == 1
    assert set(result["page_type"]) == {
        "article",
        "product",
    }


# Verify that all required columns are validated.
@pytest.mark.parametrize(
    "column",
    [
        "landing_page",
        "date",
        "impressions",
        "clicks",
        "avg_position",
    ],
)
def test_missing_required_columns(
    daily_data,
    page_type_patterns,
    column,
):

    data = daily_data.drop(columns=[column])

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        prepare_daily_data(
            data,
            page_type_patterns,
        )


# Verify that observations with zero impressions are excluded.
def test_zero_impressions(
    daily_data,
    page_type_patterns,
):

    daily_data.loc[0, "impressions"] = 0
    daily_data.loc[0, "clicks"] = 0

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert len(result) == 1
    assert result.iloc[0]["impressions"] == 300


# Verify that zero-click observations remain available.
def test_zero_clicks(
    daily_data,
    page_type_patterns,
):

    daily_data.loc[0, "clicks"] = 0

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert len(result) == 2
    assert result.iloc[0]["CTR"] == 0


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
    daily_data,
    page_type_patterns,
    url,
    expected_type,
):

    daily_data["landing_page"] = url

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert (
        result["page_type"] == expected_type
    ).all()


# Verify that custom page type patterns are supported.
def test_custom_page_type_patterns(daily_data):

    daily_data["landing_page"] = (
        "https://example.com/news/1"
    )

    result = prepare_daily_data(
        daily_data,
        page_type_patterns={"news": ["/news/"]},
    )

    assert (result["page_type"] == "news").all()


# Verify that empty page type patterns are rejected.
def test_empty_page_type_patterns(daily_data):

    with pytest.raises(
        ValueError,
        match="Page type patterns",
    ):
        prepare_daily_data(
            daily_data,
            page_type_patterns={},
        )


# Verify that incomplete calendar weeks are preserved.
@pytest.mark.parametrize(
    "start, end",
    [
        ("2026-06-03", "2026-06-14"),
        ("2026-06-01", "2026-06-10"),
        ("2026-06-03", "2026-06-17"),
        ("2026-06-01", "2026-06-14"),
        ("2026-06-03", "2026-06-05"),
        ("2026-06-03", "2026-06-03"),
    ],
)
def test_all_calendar_days_preserved(
    page_type_patterns,
    start,
    end,
):

    dates = pd.date_range(start, end)

    data = pd.DataFrame({
        "landing_page": "https://example.com/blog/1",
        "date": dates,
        "impressions": 100,
        "clicks": 5,
        "avg_position": 3.0,
    })

    result = prepare_daily_data(
        data,
        page_type_patterns,
    )

    assert len(result) == len(dates)
    assert result["date"].tolist() == dates.tolist()
    assert result["impressions"].sum() == 100 * len(dates)
    assert result["clicks"].sum() == 5 * len(dates)


# Verify that missing calendar days are not artificially generated.
def test_missing_calendar_days(
    daily_data,
    page_type_patterns,
):

    daily_data["date"] = [
        "2026-06-03",
        "2026-06-15",
    ]

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert len(result) == 2

    assert result["date"].tolist() == [
        pd.Timestamp("2026-06-03"),
        pd.Timestamp("2026-06-15"),
    ]


# Verify that empty input is handled safely.
def test_empty_input(
    daily_data,
    page_type_patterns,
):

    result = prepare_daily_data(
        daily_data.iloc[0:0],
        page_type_patterns,
    )

    assert result.empty
    assert "CTR" in result.columns
    assert "page_type" in result.columns


# Verify that invalid dates are rejected.
@pytest.mark.parametrize(
    "invalid_date",
    [None, "not-a-date"],
)
def test_invalid_dates(
    daily_data,
    page_type_patterns,
    invalid_date,
):

    daily_data.loc[0, "date"] = invalid_date

    with pytest.raises(ValueError):
        prepare_daily_data(
            daily_data,
            page_type_patterns,
        )


# Verify that timestamps are normalized to calendar dates.
def test_date_normalization(
    daily_data,
    page_type_patterns,
):

    daily_data["date"] = [
        "2026-06-03 14:30:00",
        "2026-06-04 09:15:00",
    ]

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert result["date"].tolist() == [
        pd.Timestamp("2026-06-03"),
        pd.Timestamp("2026-06-04"),
    ]


# Verify that duplicate page-day observations are rejected.
def test_duplicate_observations(
    daily_data,
    page_type_patterns,
):

    duplicated = pd.concat(
        [daily_data, daily_data],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate page-day",
    ):
        prepare_daily_data(
            duplicated,
            page_type_patterns,
        )


# Verify that duplicate dates are detected after normalization.
def test_duplicate_normalized_dates(
    daily_data,
    page_type_patterns,
):

    daily_data["date"] = [
        "2026-06-03 09:00:00",
        "2026-06-03 15:00:00",
    ]

    with pytest.raises(
        ValueError,
        match="Duplicate page-day",
    ):
        prepare_daily_data(
            daily_data,
            page_type_patterns,
        )


# Verify that invalid numerical metrics are rejected.
@pytest.mark.parametrize(
    "column, value",
    [
        ("impressions", -1),
        ("clicks", -1),
        ("clicks", 101),
        ("avg_position", 0.5),
        ("impressions", float("nan")),
        ("clicks", float("nan")),
        ("avg_position", float("nan")),
        ("impressions", float("inf")),
        ("clicks", float("inf")),
        ("avg_position", float("-inf")),
        ("impressions", "invalid"),
        ("clicks", "invalid"),
        ("avg_position", "invalid"),
    ],
)
def test_invalid_metrics(
    daily_data,
    page_type_patterns,
    column,
    value,
):

    daily_data[column] = [
        value,
        daily_data.iloc[1][column],
    ]

    with pytest.raises(ValueError):
        prepare_daily_data(
            daily_data,
            page_type_patterns,
        )


# Verify that CTR is recalculated from clicks and impressions.
def test_ctr_recalculation(
    daily_data,
    page_type_patterns,
):

    daily_data["CTR"] = 0.99

    result = prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    assert result["CTR"].tolist() == pytest.approx(
        [0.05, 0.01]
    )


# Verify that observations are sorted chronologically by page.
def test_sorted_output(
    daily_data,
    page_type_patterns,
):

    shuffled = daily_data.iloc[::-1]

    result = prepare_daily_data(
        shuffled,
        page_type_patterns,
    )

    assert result["date"].is_monotonic_increasing
    assert result.index.tolist() == [0, 1]


# Verify that the original dataframe remains unchanged.
def test_original_dataframe_unchanged(
    daily_data,
    page_type_patterns,
):

    original = daily_data.copy(deep=True)

    prepare_daily_data(
        daily_data,
        page_type_patterns,
    )

    pd.testing.assert_frame_equal(
        daily_data,
        original,
    )
