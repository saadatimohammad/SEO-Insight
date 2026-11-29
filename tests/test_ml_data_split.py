
import pandas as pd
import pytest

from config.settings import validate_split_ratios
from src.analysis.machine_learning.data_split import (
    split_temporal_data,
)


# Create a sample dataset with multiple pages per week.
@pytest.fixture
def weekly_data():

    weeks = pd.date_range(
        start="2025-01-06",
        periods=20,
        freq="W-MON",
    )

    return pd.DataFrame([
        {
            "landing_page": page,
            "week_start": week,
            "impressions": 100,
            "clicks": 10,
        }
        for week in weeks
        for page in ["/page-a/", "/page-b/"]
    ])


# Verify that weeks are allocated according to split ratios.
def test_split_week_counts(weekly_data):

    train, validation, test = split_temporal_data(
        weekly_data, 0.70, 0.15
    )

    assert train["week_start"].nunique() == 14
    assert validation["week_start"].nunique() == 3
    assert test["week_start"].nunique() == 3


# Verify that all observations are preserved.
def test_all_rows_preserved(weekly_data):

    train, validation, test = split_temporal_data(
        weekly_data, 0.70, 0.15
    )

    combined = pd.concat(
        [train, validation, test],
        ignore_index=True,
    )

    pd.testing.assert_frame_equal(
        combined,
        weekly_data.reset_index(drop=True),
    )


# Verify that datasets do not overlap chronologically.
def test_no_temporal_overlap(weekly_data):

    train, validation, test = split_temporal_data(
        weekly_data, 0.70, 0.15
    )

    assert (
        train["week_start"].max()
        < validation["week_start"].min()
    )

    assert (
        validation["week_start"].max()
        < test["week_start"].min()
    )


# Verify that observations from the same week stay together.
def test_complete_weeks_preserved(weekly_data):

    datasets = split_temporal_data(
        weekly_data, 0.70, 0.15
    )

    for dataset in datasets:
        assert (
            dataset.groupby("week_start").size() == 2
        ).all()


# Verify that unordered input is sorted chronologically.
def test_unsorted_input(weekly_data):

    shuffled = weekly_data.sample(
        frac=1,
        random_state=42,
    )

    datasets = split_temporal_data(
        shuffled, 0.70, 0.15
    )

    for dataset in datasets:
        assert dataset["week_start"].is_monotonic_increasing


# Verify that the original dataframe remains unchanged.
def test_original_dataframe_unchanged(weekly_data):

    original = weekly_data.copy(deep=True)

    split_temporal_data(
        weekly_data, 0.70, 0.15
    )

    pd.testing.assert_frame_equal(
        weekly_data,
        original,
    )


# Verify that valid custom split ratios are supported.
def test_custom_split_ratios(weekly_data):

    train, validation, test = split_temporal_data(
        weekly_data, 0.50, 0.25
    )

    assert train["week_start"].nunique() == 10
    assert validation["week_start"].nunique() == 5
    assert test["week_start"].nunique() == 5


# Verify that invalid split ratios are rejected.
@pytest.mark.parametrize(
    "train_ratio, validation_ratio",
    [
        (0.0, 0.15),
        (-0.1, 0.15),
        (1.0, 0.15),
        (0.70, 0.0),
        (0.70, -0.1),
        (0.80, 0.30),
        (0.80, 0.20),
        (True, 0.15),
        ("0.70", 0.15),
    ],
)
def test_invalid_split_ratios(
    weekly_data,
    train_ratio,
    validation_ratio,
):

    with pytest.raises(ValueError):
        split_temporal_data(
            weekly_data,
            train_ratio,
            validation_ratio,
        )


# Verify that empty datasets are rejected.
def test_empty_dataset():

    data = pd.DataFrame(columns=["week_start"])

    with pytest.raises(ValueError, match="empty dataset"):
        split_temporal_data(data)


# Verify that the required date column is validated.
def test_missing_week_start_column(weekly_data):

    data = weekly_data.drop(columns=["week_start"])

    with pytest.raises(ValueError, match="week_start"):
        split_temporal_data(data)


# Verify that invalid dates are rejected.
def test_invalid_dates(weekly_data):

    data = weekly_data.copy()
    data["week_start"] = data["week_start"].astype(str)
    data.loc[0, "week_start"] = "invalid-date"

    with pytest.raises(ValueError):
        split_temporal_data(data)


# Verify that missing dates are rejected.
def test_missing_dates(weekly_data):

    data = weekly_data.copy()
    data.loc[0, "week_start"] = pd.NaT

    with pytest.raises(ValueError, match="week_start"):
        split_temporal_data(data)


# Verify that insufficient historical weeks are rejected.
def test_insufficient_weeks(weekly_data):

    data = weekly_data.head(4)

    with pytest.raises(ValueError, match="Insufficient weeks"):
        split_temporal_data(data)


# Verify that string dates are converted correctly.
def test_string_dates(weekly_data):

    data = weekly_data.copy()
    data["week_start"] = data["week_start"].astype(str)

    datasets = split_temporal_data(data)

    for dataset in datasets:
        assert pd.api.types.is_datetime64_any_dtype(
            dataset["week_start"]
        )


# Verify that the test ratio is calculated correctly.
def test_calculated_test_ratio():

    train, validation, test = validate_split_ratios(
        0.70, 0.15
    )

    assert train == pytest.approx(0.70)
    assert validation == pytest.approx(0.15)
    assert test == pytest.approx(0.15)
    assert train + validation + test == pytest.approx(1.0)
