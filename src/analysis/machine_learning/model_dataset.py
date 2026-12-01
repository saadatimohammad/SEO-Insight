
import pandas as pd

from config.settings import (
    ML_DEFAULT_MIN_IMPRESSIONS,
    ML_MIN_IMPRESSIONS_BY_PAGE_TYPE,
    ML_HISTORICAL_WINDOWS,
    ML_USE_IMPRESSION_WEIGHTS,
    validate_positive_integer,
    validate_page_type_thresholds,
    validate_historical_windows,
    validate_boolean,
)


# Filter observations using page-type-specific impression thresholds.
def filter_eligible_observations(
    df: pd.DataFrame,
    default_min_impressions: int = ML_DEFAULT_MIN_IMPRESSIONS,
    min_impressions_by_page_type: dict | None = None,
) -> pd.DataFrame:

    # Validate the default impression threshold.
    default_min_impressions = validate_positive_integer(
        default_min_impressions,
        "default_min_impressions",
    )

    # Load configured thresholds when none are provided.
    if min_impressions_by_page_type is None:
        min_impressions_by_page_type = (
            ML_MIN_IMPRESSIONS_BY_PAGE_TYPE
        )

    # Validate page-type-specific thresholds.
    thresholds = validate_page_type_thresholds(
        min_impressions_by_page_type,
        "min_impressions_by_page_type",
    )

    # Validate required columns.
    required_columns = {"page_type", "impressions"}

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # Validate impression values.
    if not pd.api.types.is_numeric_dtype(df["impressions"]):
        raise ValueError("Impressions must be numeric.")

    if (
        df["impressions"].isna().any()
        or (df["impressions"] < 0).any()
        or df["impressions"].isin(
            [float("inf"), float("-inf")]
        ).any()
    ):
        raise ValueError(
            "Impressions must contain finite non-negative values."
        )

    # Assign the appropriate threshold to each observation.
    minimum_impressions = (
        df["page_type"]
        .map(thresholds)
        .fillna(default_min_impressions)
    )

    # Retain eligible observations without modifying the input.
    eligible_data = df.loc[
        df["impressions"] >= minimum_impressions
    ].copy()

    return eligible_data.reset_index(drop=True)


# Generate the model feature columns from configured daily windows.
def get_model_feature_columns(
    historical_windows: tuple[int, ...] = ML_HISTORICAL_WINDOWS,
) -> list[str]:

    historical_windows = validate_historical_windows(
        historical_windows,
        "historical_windows",
    )

    # Define current-day and calendar-based features.
    feature_columns = [
        "impressions",
        "avg_position",
        "page_type",
        "month",
        "week_of_year",
        "day_of_week",
    ]

    # Add historical features for every configured calendar-day window.
    for days in historical_windows:

        suffix = f"{days}d"

        feature_columns.extend([
            f"historical_impressions_{suffix}",
            f"historical_active_days_{suffix}",
            f"historical_ctr_{suffix}",
            f"historical_position_{suffix}",
        ])

    return feature_columns


# Prepare model features, target, sample weights, and metadata.
def prepare_model_dataset(
    df: pd.DataFrame,
    historical_windows: tuple[int, ...] = ML_HISTORICAL_WINDOWS,
    use_impression_weights: bool = ML_USE_IMPRESSION_WEIGHTS,
) -> tuple[
    pd.DataFrame,
    pd.Series,
    pd.Series | None,
    pd.DataFrame,
]:

    # Validate the sample weighting configuration.
    use_impression_weights = validate_boolean(
        use_impression_weights,
        "use_impression_weights",
    )

    # Generate the allowed model feature columns.
    feature_columns = get_model_feature_columns(
        historical_windows
    )

    # Define the target and reporting metadata.
    target_column = "CTR"

    metadata_columns = [
        "landing_page",
        "date",
        "page_type",
        "impressions",
        "clicks",
        "CTR",
        "avg_position",
    ]

    # Validate required dataset columns.
    required_columns = set(
        feature_columns
        + metadata_columns
        + [target_column]
    )

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df.empty:
        raise ValueError(
            "Cannot prepare an empty model dataset."
        )

    data = df.copy().reset_index(drop=True)

    # Validate the target variable.
    if not pd.api.types.is_numeric_dtype(data[target_column]):
        raise ValueError("CTR must be numeric.")

    if (
        data[target_column].isna().any()
        or not data[target_column].between(0, 1).all()
    ):
        raise ValueError(
            "CTR must contain finite values between 0 and 1."
        )

    # Validate impressions for eligible observations.
    if not pd.api.types.is_numeric_dtype(data["impressions"]):
        raise ValueError("Impressions must be numeric.")

    if (
        data["impressions"].isna().any()
        or (data["impressions"] <= 0).any()
        or data["impressions"].isin(
            [float("inf"), float("-inf")]
        ).any()
    ):
        raise ValueError(
            "Model observations must contain finite positive impressions."
        )

    # Extract model input features.
    X = data[feature_columns].copy()

    # Extract the observed daily CTR target.
    y = data[target_column].copy()

    # Prepare optional impression-based sample weights.
    if use_impression_weights:
        sample_weights = data["impressions"].astype(float).copy()
        sample_weights.name = "sample_weight"
    else:
        sample_weights = None

    # Preserve identifying and reporting information.
    metadata = data[metadata_columns].copy()

    return X, y, sample_weights, metadata
