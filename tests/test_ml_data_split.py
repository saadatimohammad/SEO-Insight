
import pandas as pd
import pytest

from config.settings import validate_split_ratios

from src.analysis.machine_learning.data_split import (
    split_temporal_data,
)


# Create a sample dataset with multiple pages per day.
@pytest.fixture
def daily_data():

    dates = pd.date_range(
        start="2025-01-06",
        periods=20,
        freq="D",
    )

    return pd.DataFrame([
        {
            "landing_page": page,
            "date": date,
            "impressions": 100,
            "clicks": 10,
        }
        for date in dates
        for page in ["/page-a/", "/page-b/"]
    ])


# Verify that days are allocated according to split ratios.
def test_split_day_counts(daily_data):

    train, validation, test = split_temporal_data(
        daily_data, 0.70, 0.15
    )

    assert train["date"].nunique() == 14
    assert validation["date"].nunique() == 3
    assert test["date"].nunique() == 3


# Verify that all observations are preserved.
def test_all_rows_preserved(daily_data):

    train, validation, test = split_temporal_data(
        daily_data, 0.70, 0.15
    )

    combined = pd.concat(
        [train, validation, test],
        ignore_index=True,
    )

    pd.testing.assert_frame_equal(
        combined,
        daily_data.reset_index(drop=True),
    )


# Verify that datasets do not overlap chronologically.
def test_no_temporal_overlap(daily_data):

    train, validation, test = split_temporal_data(
        daily_data, 0.70, 0.15
    )

    assert (
        train["date"].max()
        < validation["date"].min()
    )

    assert (
        validation["date"].max()
        < test["date"].min()
    )


# Verify that observations from the same day stay together.
def test_complete_days_preserved(daily_data):

    datasets = split_temporal_data(
        daily_data, 0.70, 0.15
    )

    for dataset in datasets:
        assert (
            dataset.groupby("date").size() == 2
        ).all()


# Verify that unordered input is sorted chronologically.
def test_unsorted_input(daily_data):

    shuffled = daily_data.sample(
        frac=1,
        random_state=42,
    )

    datasets = split_temporal_data(
        shuffled, 0.70, 0.15
    )

    for dataset in datasets:
        assert dataset["date"].is_monotonic_increasing


# Verify that the original dataframe remains unchanged.
def test_original_dataframe_unchanged(daily_data):

    original = daily_data.copy(deep=True)

    split_temporal_data(
        daily_data, 0.70, 0.15
    )

    pd.testing.assert_frame_equal(
        daily_data,
        original,
    )


# Verify that valid custom split ratios are supported.
def test_custom_split_ratios(daily_data):

    train, validation, test = split_temporal_data(
        daily_data, 0.50, 0.25
    )

    assert train["date"].nunique() == 10
    assert validation["date"].nunique() == 5
    assert test["date"].nunique() == 5


# Verify that missing calendar days do not affect observation preservation.
def test_nonconsecutive_dates(daily_data):

    data = daily_data.copy()

    data["date"] = (
        data["date"].min()
        + (data["date"] - data["date"].min()) * 3
    )

    train, validation, test = split_temporal_data(
        data, 0.70, 0.15
    )

    assert train["date"].nunique() == 14
    assert validation["date"].nunique() == 3
    assert test["date"].nunique() == 3

    combined = pd.concat(
        [train, validation, test],
        ignore_index=True,
    )

    pd.testing.assert_frame_equal(
        combined,
        data.reset_index(drop=True),
    )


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
    daily_data,
    train_ratio,
    validation_ratio,
):

    with pytest.raises(ValueError):
        split_temporal_data(
            daily_data,
            train_ratio,
            validation_ratio,
        )


# Verify that empty datasets are rejected.
def test_empty_dataset():

    data = pd.DataFrame(columns=["date"])

    with pytest.raises(ValueError):
        split_temporal_data(data)


# Verify that the required date column is validated.
def test_missing_date_column(daily_data):

    data = daily_data.drop(columns=["date"])

    with pytest.raises(ValueError, match="date"):
        split_temporal_data(data)


# Verify that invalid dates are rejected.
def test_invalid_dates(daily_data):

    data = daily_data.copy()

    data["date"] = data["date"].astype(str)
    data.loc[0, "date"] = "invalid-date"

    with pytest.raises(ValueError):
        split_temporal_data(data)


# Verify that missing dates are rejected.
def test_missing_dates(daily_data):

    data = daily_data.copy()
    data.loc[0, "date"] = pd.NaT

    with pytest.raises(ValueError):
        split_temporal_data(data)


# Verify that insufficient historical days are rejected.
def test_insufficient_days(daily_data):

    data = daily_data.head(4)

    with pytest.raises(ValueError):
        split_temporal_data(data)


# Verify that string dates are converted correctly.
def test_string_dates(daily_data):

    data = daily_data.copy()
    data["date"] = data["date"].astype(str)

    datasets = split_temporal_data(data)

    for dataset in datasets:
        assert pd.api.types.is_datetime64_any_dtype(
            dataset["date"]
        )


# Verify that timestamps from the same calendar day stay together.
def test_normalized_dates(daily_data):

    data = daily_data.copy()

    data.loc[
        data["landing_page"] == "/page-b/",
        "date",
    ] += pd.Timedelta(hours=12)

    datasets = split_temporal_data(
        data, 0.70, 0.15
    )

    for dataset in datasets:

        assert (
            dataset.groupby("date").size() == 2
        ).all()

        assert (
            dataset["date"]
            == dataset["date"].dt.normalize()
        ).all()


# Verify that the test ratio is calculated correctly.
def test_calculated_test_ratio():

    train, validation, test = validate_split_ratios(
        0.70, 0.15
    )

    assert train == pytest.approx(0.70)
    assert validation == pytest.approx(0.15)
    assert test == pytest.approx(0.15)
    assert train + validation + test == pytest.approx(1.0)
