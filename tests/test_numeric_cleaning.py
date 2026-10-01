import pandas as pd

from src.data.schemas import col
from src.data.preparation.data_cleaning import (
    separate_invalid_numeric_records
)


# Verify that valid numeric strings are converted successfully.
def test_valid_numeric_strings():
    df = pd.DataFrame({
        col("impressions"): ["100", "200"],
        col("clicks"): ["10", "25"],
        col("ctr"): ["0.10", "0.125"],
        col("position"): ["5.5", "12.3"]
    })

    valid, rejected = separate_invalid_numeric_records(df)

    assert len(valid) == 2
    assert rejected.empty
    assert valid[col("impressions")].iloc[0] == 100
    assert valid[col("clicks")].iloc[1] == 25
    assert valid[col("ctr")].iloc[0] == 0.10


# Verify that missing and nonnumeric values are rejected.
def test_invalid_numeric_values():
    df = pd.DataFrame({
        col("impressions"): [100, "abc", 50],
        col("clicks"): [10, 5, None],
        col("ctr"): [0.1, 0.2, 0.3],
        col("position"): [5, 10, 15]
    })

    valid, rejected = separate_invalid_numeric_records(df)

    assert len(valid) == 1
    assert len(rejected) == 2

    assert "Invalid or missing impressions" in (
        rejected.iloc[0]["rejection_reason"]
    )

    assert "Invalid or missing clicks" in (
        rejected.iloc[1]["rejection_reason"]
    )


# Verify that invalid SEO metric ranges are rejected.
def test_invalid_metric_ranges():
    df = pd.DataFrame({
        col("impressions"): [-10, 100, 100, 100],
        col("clicks"): [0, 120, 10, 10],
        col("ctr"): [0.1, 0.2, 1.5, 0.1],
        col("position"): [5, 5, 5, 0]
    })

    valid, rejected = separate_invalid_numeric_records(df)

    assert valid.empty
    assert len(rejected) == 4

    reasons = rejected["rejection_reason"].tolist()

    assert "Negative impressions" in reasons[0]
    assert "Clicks exceed impressions" in reasons[1]
    assert "Invalid CTR range" in reasons[2]
    assert "Invalid average position" in reasons[3]


# Verify that fractional click and impression counts are rejected.
def test_fractional_counts():
    df = pd.DataFrame({
        col("impressions"): [100.5, 100],
        col("clicks"): [10, 10.5],
        col("ctr"): [0.1, 0.1],
        col("position"): [5, 5]
    })

    valid, rejected = separate_invalid_numeric_records(df)

    assert valid.empty
    assert len(rejected) == 2

    assert "Non-integer impressions" in (
        rejected.iloc[0]["rejection_reason"]
    )

    assert "Non-integer clicks" in (
        rejected.iloc[1]["rejection_reason"]
    )


# Verify that all rejection reasons are recorded for the same row.
def test_multiple_rejection_reasons():
    df = pd.DataFrame({
        col("impressions"): [-5],
        col("clicks"): [-2],
        col("ctr"): [1.5],
        col("position"): [0]
    })

    valid, rejected = separate_invalid_numeric_records(df)

    assert valid.empty
    assert len(rejected) == 1

    reason = rejected.iloc[0]["rejection_reason"]

    assert "Negative impressions" in reason
    assert "Negative clicks" in reason
    assert "Invalid CTR range" in reason
    assert "Invalid average position" in reason


# Verify that original invalid values remain unchanged.
def test_rejected_records_preserve_original_values():
    df = pd.DataFrame({
        col("impressions"): ["abc"],
        col("clicks"): ["10"],
        col("ctr"): ["0.1"],
        col("position"): ["5"]
    })

    valid, rejected = separate_invalid_numeric_records(df)

    assert valid.empty
    assert rejected.iloc[0][col("impressions")] == "abc"
    assert rejected.iloc[0][col("clicks")] == "10"


# Verify that missing required metric columns cause a structural error.
def test_missing_metric_columns():
    df = pd.DataFrame({
        col("impressions"): [100],
        col("clicks"): [10]
    })

    try:
        separate_invalid_numeric_records(df)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert "Missing required metric columns" in str(error)