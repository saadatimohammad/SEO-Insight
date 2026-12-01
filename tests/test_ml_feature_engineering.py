
import pandas as pd
import pytest

from src.analysis.machine_learning.feature_engineering import (
    create_features,
)


# Create reusable daily sample data.
@pytest.fixture
def daily_data():

    return pd.DataFrame({
        "landing_page": ["https://example.com/blog/1"] * 3,
        "page_type": ["article"] * 3,
        "date": pd.to_datetime([
            "2026-06-01",
            "2026-06-02",
            "2026-06-03",
        ]),
        "impressions": [100, 300, 200],
        "clicks": [10, 15, 40],
        "CTR": [0.10, 0.05, 0.20],
        "avg_position": [3.0, 7.0, 5.0],
    })


# Verify that historical CTR and position are weighted correctly.
def test_weighted_historical_features(daily_data):

    result = create_features(
        daily_data,
        historical_windows=(28,),
    )

    row = result.iloc[2]

    assert row["historical_impressions_28d"] == 400
    assert row["historical_active_days_28d"] == 2
    assert row["historical_ctr_28d"] == pytest.approx(0.0625)
    assert row["historical_position_28d"] == pytest.approx(6.0)


# Verify that missing history is not treated as zero CTR.
def test_missing_history(daily_data):

    result = create_features(
        daily_data,
        historical_windows=(28,),
    )

    row = result.iloc[0]

    assert row["historical_impressions_28d"] == 0
    assert row["historical_active_days_28d"] == 0
    assert pd.isna(row["historical_ctr_28d"])
    assert pd.isna(row["historical_position_28d"])


# Verify that current and future observations cannot alter historical features.
def test_no_data_leakage(daily_data):

    windows = (28, 84, 182, 364)

    original = create_features(
        daily_data,
        historical_windows=windows,
    )

    modified = daily_data.copy(deep=True)

    modified.loc[1:, "impressions"] = 1000
    modified.loc[1:, "clicks"] = 100
    modified.loc[1:, "CTR"] = 0.10
    modified.loc[1:, "avg_position"] = 15.0

    result = create_features(
        modified,
        historical_windows=windows,
    )

    historical_columns = [
        column
        for column in original.columns
        if column.startswith("historical_")
    ]

    assert len(historical_columns) == 16

    pd.testing.assert_frame_equal(
        original.loc[:1, historical_columns],
        result.loc[:1, historical_columns],
    )

    # Earlier modified observations must affect subsequent history.
    assert (
        original.iloc[2]["historical_impressions_28d"]
        != result.iloc[2]["historical_impressions_28d"]
    )

    assert (
        original.iloc[2]["historical_ctr_28d"]
        != result.iloc[2]["historical_ctr_28d"]
    )


# Verify that rolling windows use calendar days.
def test_calendar_window(daily_data):

    daily_data["date"] = pd.to_datetime([
        "2026-06-01",
        "2026-06-29",
        "2026-07-06",
    ])

    result = create_features(
        daily_data,
        historical_windows=(28, 84),
    )

    assert result.iloc[2]["historical_impressions_28d"] == 300
    assert result.iloc[2]["historical_impressions_84d"] == 400

    assert result.iloc[2]["historical_active_days_28d"] == 1
    assert result.iloc[2]["historical_active_days_84d"] == 2


# Verify that the exact lower window boundary is included.
def test_calendar_window_boundary(daily_data):

    daily_data["date"] = pd.to_datetime([
        "2026-06-01",
        "2026-06-02",
        "2026-06-30",
    ])

    result = create_features(
        daily_data,
        historical_windows=(28,),
    )

    row = result.iloc[2]

    assert row["historical_impressions_28d"] == 300
    assert row["historical_active_days_28d"] == 1
    assert row["historical_ctr_28d"] == pytest.approx(0.05)
    assert row["historical_position_28d"] == pytest.approx(7.0)


# Verify that historical features remain isolated by page.
def test_page_isolation(daily_data):

    second_page = daily_data.copy()

    second_page["landing_page"] = (
        "https://example.com/blog/2"
    )

    second_page["impressions"] = 1000
    second_page["clicks"] = 500
    second_page["CTR"] = 0.50
    second_page["avg_position"] = 12.0

    combined = pd.concat(
        [daily_data, second_page],
        ignore_index=True,
    )

    result = create_features(
        combined,
        historical_windows=(28,),
    )

    first_rows = result.groupby("landing_page").head(1)

    assert (
        first_rows["historical_impressions_28d"] == 0
    ).all()

    first_page_result = result.loc[
        result["landing_page"]
        == "https://example.com/blog/1"
    ]

    second_page_result = result.loc[
        result["landing_page"]
        == "https://example.com/blog/2"
    ]

    assert (
        first_page_result.iloc[-1]["historical_ctr_28d"]
        == pytest.approx(0.0625)
    )

    assert (
        second_page_result.iloc[-1]["historical_ctr_28d"]
        == pytest.approx(0.50)
    )


# Verify that configurable windows generate the expected columns.
def test_multiple_historical_windows(daily_data):

    windows = (28, 84, 182, 364)

    result = create_features(
        daily_data,
        historical_windows=windows,
    )

    assert len(result) == len(daily_data)
    assert len(result.columns) == 26

    for days in windows:

        assert f"historical_ctr_{days}d" in result.columns
        assert f"historical_position_{days}d" in result.columns
        assert f"historical_impressions_{days}d" in result.columns
        assert f"historical_active_days_{days}d" in result.columns


# Verify that custom daily windows are supported.
def test_custom_daily_window(daily_data):

    result = create_features(
        daily_data,
        historical_windows=(1,),
    )

    row = result.iloc[2]

    assert row["historical_impressions_1d"] == 300
    assert row["historical_active_days_1d"] == 1
    assert row["historical_ctr_1d"] == pytest.approx(0.05)


# Verify that calendar features are calculated correctly.
def test_calendar_features(daily_data):

    result = create_features(
        daily_data,
        historical_windows=(28,),
    )

    assert result["month"].tolist() == [6, 6, 6]
    assert result["week_of_year"].tolist() == [23, 23, 23]
    assert result["day_of_week"].tolist() == [0, 1, 2]


# Verify that invalid historical windows are rejected.
@pytest.mark.parametrize(
    "windows",
    [
        (),
        (0,),
        (-28,),
        (28, 28),
        (28.5,),
        (True,),
    ],
)
def test_invalid_historical_windows(daily_data, windows):

    with pytest.raises(ValueError):

        create_features(
            daily_data,
            historical_windows=windows,
        )


# Verify that duplicate page-day observations are rejected.
def test_duplicate_observations(daily_data):

    duplicated = pd.concat(
        [daily_data, daily_data],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="Duplicate"):

        create_features(
            duplicated,
            historical_windows=(28,),
        )


# Verify that missing required columns are rejected.
def test_missing_required_columns(daily_data):

    data = daily_data.drop(columns=["date"])

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        create_features(
            data,
            historical_windows=(28,),
        )


# Verify that missing observation dates are rejected.
def test_missing_dates(daily_data):

    data = daily_data.copy()
    data.loc[0, "date"] = pd.NaT

    with pytest.raises(ValueError):
        create_features(
            data,
            historical_windows=(28,),
        )


# Verify that unordered input produces identical historical features.
def test_unsorted_input(daily_data):

    original = create_features(
        daily_data,
        historical_windows=(28,),
    )

    shuffled = daily_data.sample(
        frac=1,
        random_state=42,
    )

    result = create_features(
        shuffled,
        historical_windows=(28,),
    )

    pd.testing.assert_frame_equal(
        original,
        result,
    )


# Verify that all observations and performance metrics are preserved.
def test_observations_preserved(daily_data):

    result = create_features(
        daily_data,
        historical_windows=(28, 84, 182, 364),
    )

    pd.testing.assert_frame_equal(
        result[daily_data.columns],
        daily_data.reset_index(drop=True),
    )


# Verify that the original dataframe remains unchanged.
def test_original_dataframe_unchanged(daily_data):

    original = daily_data.copy(deep=True)

    create_features(
        daily_data,
        historical_windows=(28,),
    )

    pd.testing.assert_frame_equal(
        daily_data,
        original,
    )
