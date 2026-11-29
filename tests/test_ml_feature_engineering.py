import pandas as pd
import pytest

from src.analysis.machine_learning.feature_engineering import (
    create_features,
)


# Create reusable weekly sample data.
@pytest.fixture
def weekly_data():

    return pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"] * 3,
        "page_type": ["blog"] * 3,
        "week_start": pd.to_datetime([
            "2026-06-01",
            "2026-06-08",
            "2026-06-15",
        ]),
        "impressions": [100, 300, 200],
        "clicks": [10, 15, 40],
        "CTR": [0.10, 0.05, 0.20],
        "avg_position": [3.0, 7.0, 5.0],
    })


# Verify that historical CTR and position are weighted correctly.
def test_weighted_historical_features(weekly_data):

    result = create_features(
        weekly_data,
        historical_windows=(4,),
    )

    row = result.iloc[2]

    assert row["historical_impressions_4w"] == 400
    assert row["historical_active_weeks_4w"] == 2
    assert row["historical_ctr_4w"] == pytest.approx(0.0625)
    assert row["historical_position_4w"] == pytest.approx(6.0)


# Verify that missing history is not treated as zero CTR.
def test_missing_history(weekly_data):

    result = create_features(
        weekly_data,
        historical_windows=(4,),
    )

    row = result.iloc[0]

    assert row["historical_impressions_4w"] == 0
    assert row["historical_active_weeks_4w"] == 0
    assert pd.isna(row["historical_ctr_4w"])
    assert pd.isna(row["historical_position_4w"])


# Verify that current and future clicks do not affect historical features.
def test_no_data_leakage(weekly_data):

    original = create_features(
        weekly_data,
        historical_windows=(4,),
    )

    modified = weekly_data.copy()

    modified.loc[1:, "clicks"] = 100

    modified.loc[1:, "CTR"] = (
        modified.loc[1:, "clicks"]
        / modified.loc[1:, "impressions"]
    )

    result = create_features(
        modified,
        historical_windows=(4,),
    )

    assert result.iloc[1]["historical_ctr_4w"] == (
        original.iloc[1]["historical_ctr_4w"]
    )


# Verify that rolling windows use calendar time.
def test_calendar_window(weekly_data):

    weekly_data["week_start"] = pd.to_datetime([
        "2026-06-01",
        "2026-06-29",
        "2026-07-06",
    ])

    result = create_features(
        weekly_data,
        historical_windows=(4, 12),
    )

    assert result.iloc[2]["historical_impressions_4w"] == 300
    assert result.iloc[2]["historical_impressions_12w"] == 400


# Verify that historical features remain isolated by page.
def test_page_isolation(weekly_data):

    second_page = weekly_data.copy()

    second_page["landing_page"] = (
        "https://example.com/blog/2"
    )

    combined = pd.concat(
        [weekly_data, second_page],
        ignore_index=True,
    )

    result = create_features(
        combined,
        historical_windows=(4,),
    )

    first_rows = result.groupby("landing_page").head(1)

    assert (
        first_rows["historical_impressions_4w"] == 0
    ).all()


# Verify that configurable windows generate the expected columns.
def test_multiple_historical_windows(weekly_data):

    windows = (4, 12, 26, 52)

    result = create_features(
        weekly_data,
        historical_windows=windows,
    )

    assert len(result) == len(weekly_data)
    assert len(result.columns) == 25

    for weeks in windows:

        assert f"historical_ctr_{weeks}w" in result.columns
        assert f"historical_position_{weeks}w" in result.columns
        assert f"historical_impressions_{weeks}w" in result.columns
        assert f"historical_active_weeks_{weeks}w" in result.columns


# Verify that invalid historical windows are rejected.
@pytest.mark.parametrize(
    "windows",
    [
        (),
        (0,),
        (-4,),
        (4, 4),
        (4.5,),
        (True,),
    ],
)
def test_invalid_historical_windows(weekly_data, windows):

    with pytest.raises(ValueError):

        create_features(
            weekly_data,
            historical_windows=windows,
        )


# Verify that duplicate page-week observations are rejected.
def test_duplicate_observations(weekly_data):

    duplicated = pd.concat(
        [weekly_data, weekly_data],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="Duplicate"):

        create_features(
            duplicated,
            historical_windows=(4,),
        )