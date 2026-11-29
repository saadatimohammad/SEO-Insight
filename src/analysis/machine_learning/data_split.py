
import pandas as pd

from config.settings import (
    ML_TRAIN_RATIO,
    ML_VALIDATION_RATIO,
    validate_split_ratios,
)


# Split weekly observations into chronological datasets.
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
    if "week_start" not in df.columns:
        raise ValueError(
            "Missing required column: week_start"
        )

    if df.empty:
        raise ValueError(
            "Cannot split an empty dataset."
        )

    data = df.copy()

    # Convert and validate weekly dates.
    data["week_start"] = pd.to_datetime(
        data["week_start"],
        format="%Y-%m-%d",
        errors="raise",
    )

    if data["week_start"].isna().any():
        raise ValueError(
            "Invalid week_start values found."
        )

    # Sort observations chronologically.
    data = data.sort_values(
        "week_start",
        kind="stable",
    ).reset_index(drop=True)

    # Identify unique chronological weeks.
    weeks = sorted(data["week_start"].unique())

    total_weeks = len(weeks)

    # Calculate the number of weeks in each dataset.
    train_count = int(total_weeks * train_ratio)

    validation_count = int(
        total_weeks * validation_ratio
    )

    test_count = (
        total_weeks
        - train_count
        - validation_count
    )

    # Ensure that all datasets contain at least one week.
    if min(
        train_count,
        validation_count,
        test_count,
    ) < 1:
        raise ValueError(
            "Insufficient weeks for chronological splitting."
        )

    # Calculate chronological split boundaries.
    train_end = train_count

    validation_end = (
        train_count + validation_count
    )

    # Assign complete weeks to independent datasets.
    train_weeks = weeks[:train_end]

    validation_weeks = weeks[
        train_end:validation_end
    ]

    test_weeks = weeks[validation_end:]

    # Create independent datasets without temporal overlap.
    train_data = data[
        data["week_start"].isin(train_weeks)
    ].copy().reset_index(drop=True)

    validation_data = data[
        data["week_start"].isin(validation_weeks)
    ].copy().reset_index(drop=True)

    test_data = data[
        data["week_start"].isin(test_weeks)
    ].copy().reset_index(drop=True)

    return train_data, validation_data, test_data
