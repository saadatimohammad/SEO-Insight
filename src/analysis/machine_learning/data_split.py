
import pandas as pd

from config.settings import (
    ML_TRAIN_RATIO,
    ML_VALIDATION_RATIO,
    validate_split_ratios,
)


# Split daily observations into chronological datasets.
def split_temporal_data(
    df: pd.DataFrame,
    train_ratio: float = ML_TRAIN_RATIO,
    validation_ratio: float = ML_VALIDATION_RATIO,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    # Validate the configured split ratios.
    train_ratio, validation_ratio, _ = validate_split_ratios(
        train_ratio,
        validation_ratio,
    )

    # Validate the required date column.
    if "date" not in df.columns:
        raise ValueError(
            "Missing required column: date"
        )

    if df.empty:
        raise ValueError(
            "Cannot split an empty dataset."
        )

    data = df.copy()

    # Convert and validate daily dates.
    data["date"] = pd.to_datetime(
        data["date"],
        format="mixed",
        errors="raise",
    ).dt.normalize()

    if data["date"].isna().any():
        raise ValueError(
            "Invalid date values found."
        )

    # Sort observations chronologically.
    data = data.sort_values(
        "date",
        kind="stable",
    ).reset_index(drop=True)

    # Identify unique chronological observation dates.
    dates = sorted(data["date"].unique())

    total_days = len(dates)

    # Calculate the number of days in each dataset.
    train_count = int(total_days * train_ratio)

    validation_count = int(
        total_days * validation_ratio
    )

    test_count = (
        total_days
        - train_count
        - validation_count
    )

    # Ensure that all datasets contain at least one day.
    if min(
        train_count,
        validation_count,
        test_count,
    ) < 1:
        raise ValueError(
            "Insufficient days for chronological splitting."
        )

    # Calculate chronological split boundaries.
    train_end = train_count

    validation_end = (
        train_count + validation_count
    )

    # Assign complete observation dates to independent datasets.
    train_dates = dates[:train_end]

    validation_dates = dates[
        train_end:validation_end
    ]

    test_dates = dates[validation_end:]

    # Create independent datasets without temporal overlap.
    train_data = data[
        data["date"].isin(train_dates)
    ].copy().reset_index(drop=True)

    validation_data = data[
        data["date"].isin(validation_dates)
    ].copy().reset_index(drop=True)

    test_data = data[
        data["date"].isin(test_dates)
    ].copy().reset_index(drop=True)

    return train_data, validation_data, test_data
