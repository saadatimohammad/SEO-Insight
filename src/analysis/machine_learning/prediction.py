
import numpy as np
import pandas as pd

from config.settings import (
    ML_HISTORICAL_WINDOWS,
    ML_EXPERIMENT_SCENARIOS,
)

from src.analysis.machine_learning.data_preparation import (
    prepare_daily_data,
)

from src.analysis.machine_learning.feature_engineering import (
    create_features,
)

from src.analysis.machine_learning.model_dataset import (
    filter_eligible_observations,
    prepare_model_dataset,
)

from src.analysis.machine_learning.training import (
    train_model,
)

from src.analysis.machine_learning.evaluation import (
    generate_predictions,
)


# Estimate CTR using the previous 84 calendar days of page history.
def predict_historical_ctr(train, evaluation):

    grouped = train.groupby("page_type")[
        ["clicks", "impressions"]
    ].sum()

    page_type_ctr = (
        grouped["clicks"] / grouped["impressions"]
    )

    global_ctr = (
        train["clicks"].sum()
        / train["impressions"].sum()
        if train["impressions"].sum() > 0
        else float("nan")
    )

    fallback = (
        evaluation["page_type"]
        .map(page_type_ctr)
        .fillna(global_ctr)
    )

    predictions = (
        evaluation["historical_ctr_84d"]
        .fillna(fallback)
        .to_numpy(dtype=float)
    )

    return predictions


# Train the selected model and estimate CTR for all evaluation days.
def predict_daily_ctr(
    df: pd.DataFrame,
    evaluation_start,
    evaluation_end,
    page_type_patterns: dict[str, list[str]],
) -> pd.DataFrame:

    evaluation_start = pd.Timestamp(
        evaluation_start
    ).normalize()

    evaluation_end = pd.Timestamp(
        evaluation_end
    ).normalize()

    if (
        pd.isna(evaluation_start)
        or pd.isna(evaluation_end)
    ):
        raise ValueError(
            "Evaluation dates must not be missing."
        )

    if evaluation_start > evaluation_end:
        raise ValueError(
            "Evaluation start must not be after evaluation end."
        )

    result_columns = [
        "landing_page",
        "date",
        "page_type",
        "impressions",
        "clicks",
        "avg_position",
        "CTR",
        "historical_ctr_84d",
        "historical_expected_ctr",
        "historical_expected_clicks",
        "ml_expected_ctr",
        "ml_expected_clicks",
        "ml_ctr_gap",
        "ml_estimated_click_gap",
    ]

    data = df.copy()

    data["date"] = pd.to_datetime(
        data["date"],
        errors="raise",
    ).dt.normalize()

    if data["date"].isna().any():
        raise ValueError(
            "Observation dates must not be missing."
        )

    # Exclude observations after the evaluation period.
    data = data.loc[
        data["date"] <= evaluation_end
    ].copy()

    if data.empty:
        return pd.DataFrame(columns=result_columns)

    # Prepare daily observations without removing partial weeks.
    daily_data = prepare_daily_data(
        data,
        page_type_patterns,
    )

    if daily_data.empty:
        return pd.DataFrame(columns=result_columns)

    # Calculate historical features using preceding observations.
    features = create_features(
        daily_data,
        ML_HISTORICAL_WINDOWS,
    )

    # Use only observations preceding the evaluation period for training.
    training_data = features.loc[
        features["date"] < evaluation_start
    ].copy()

    # Preserve all available observations within the evaluation period.
    evaluation_data = features.loc[
        features["date"].between(
            evaluation_start,
            evaluation_end,
        )
    ].copy()

    if evaluation_data.empty:
        return pd.DataFrame(columns=result_columns)

    # Calculate historical estimates before filtering ML training data.
    historical_predictions = predict_historical_ctr(
        training_data,
        evaluation_data,
    )

    # Apply the selected training eligibility scenario.
    scenario = ML_EXPERIMENT_SCENARIOS["B"]

    training_data = filter_eligible_observations(
        training_data,
        default_min_impressions=(
            scenario["default_min_impressions"]
        ),
        min_impressions_by_page_type=(
            scenario["min_impressions_by_page_type"]
        ),
    )

    if training_data.empty:
        raise ValueError(
            "No eligible historical observations for ML training."
        )

    # Prepare the training dataset without impression weighting.
    X_train, y_train, _, _ = prepare_model_dataset(
        training_data,
        historical_windows=ML_HISTORICAL_WINDOWS,
        use_impression_weights=False,
    )

    # Prepare all evaluation observations.
    X_evaluation, _, _, _ = prepare_model_dataset(
        evaluation_data,
        historical_windows=ML_HISTORICAL_WINDOWS,
        use_impression_weights=False,
    )

    # Train the selected daily regression model.
    model, training_duration = train_model(
        model_name="hist_gradient_boosting",
        X_train=X_train,
        y_train=y_train,
        sample_weights=None,
        historical_windows=ML_HISTORICAL_WINDOWS,
    )

    predictions = generate_predictions(
        model,
        X_evaluation,
    )

    # Restrict predicted CTR to its valid numerical range.
    predictions = np.clip(
        predictions,
        0.0,
        1.0,
    )

    result = evaluation_data[[
        "landing_page",
        "date",
        "page_type",
        "impressions",
        "clicks",
        "avg_position",
        "CTR",
        "historical_ctr_84d",
    ]].copy()

    # Attach daily historical CTR estimates.
    result["historical_expected_ctr"] = (
        historical_predictions
    )

    result["historical_expected_clicks"] = (
        result["historical_expected_ctr"]
        * result["impressions"]
    )

    # Attach daily machine learning CTR estimates.
    result["ml_expected_ctr"] = predictions

    result["ml_expected_clicks"] = (
        result["ml_expected_ctr"]
        * result["impressions"]
    )

    result["ml_ctr_gap"] = (
        result["ml_expected_ctr"]
        - result["CTR"]
    )

    result["ml_estimated_click_gap"] = (
        result["ml_expected_clicks"]
        - result["clicks"]
    )

    result = result.sort_values(
        ["landing_page", "date"]
    ).reset_index(drop=True)

    # Store model training and evaluation metadata.
    result.attrs["training_observations"] = len(
        training_data
    )

    result.attrs["training_duration_seconds"] = (
        training_duration
    )

    result.attrs["evaluation_start"] = (
        evaluation_start.date().isoformat()
    )

    result.attrs["evaluation_end"] = (
        evaluation_end.date().isoformat()
    )

    return result


# Aggregate daily predictions into page-level CTR estimates.
def aggregate_page_predictions(
    daily_predictions: pd.DataFrame,
    evaluation_pages: pd.DataFrame,
) -> pd.DataFrame:

    required_columns = {
        "landing_page",
        "impressions",
    }

    missing_columns = (
        required_columns
        - set(evaluation_pages.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    pages = evaluation_pages[[
        "landing_page",
        "impressions",
    ]].copy()

    pages = pages.rename(columns={
        "impressions": "evaluation_impressions",
    })

    # Aggregate daily exposure, actual clicks, and expected ML clicks.
    predictions = (
        daily_predictions
        .groupby("landing_page", as_index=False)
        .agg(
            ml_covered_impressions=("impressions", "sum"),
            ml_covered_clicks=("clicks", "sum"),
            ml_expected_clicks=("ml_expected_clicks", "sum"),
            ml_covered_days=("date", "nunique"),
        )
    )

    result = pages.merge(
        predictions,
        on="landing_page",
        how="left",
        validate="one_to_one",
    )

    for column in [
        "ml_covered_impressions",
        "ml_covered_clicks",
        "ml_covered_days",
    ]:
        result[column] = (
            result[column].fillna(0).astype(int)
        )

    covered_impressions = (
        result["ml_covered_impressions"].where(
            result["ml_covered_impressions"] > 0
        )
    )

    evaluation_impressions = (
        result["evaluation_impressions"].where(
            result["evaluation_impressions"] > 0
        )
    )

    # Calculate impression-weighted expected ML CTR for each page.
    result["ml_expected_ctr"] = (
        result["ml_expected_clicks"]
        / covered_impressions
    )

    result["ml_covered_actual_ctr"] = (
        result["ml_covered_clicks"]
        / covered_impressions
    )

    result["ml_impression_coverage"] = (
        result["ml_covered_impressions"]
        / evaluation_impressions
    )

    if (
        result["ml_covered_impressions"]
        > result["evaluation_impressions"]
    ).any():
        raise ValueError(
            "ML impressions exceed evaluation impressions."
        )

    has_coverage = (
        result["ml_covered_impressions"] > 0
    )

    # Compare actual and estimated ML CTR over identical observations.
    result["ml_ctr_difference"] = (
        result["ml_covered_actual_ctr"]
        - result["ml_expected_ctr"]
    ).where(has_coverage)

    # Calculate the signed ML click gap over covered observations.
    result["ml_estimated_click_gap"] = (
        result["ml_expected_clicks"]
        - result["ml_covered_clicks"]
    ).where(has_coverage)

    # Retain only valid daily historical CTR estimates.
    historical_rates = pd.to_numeric(
        daily_predictions["historical_expected_ctr"],
        errors="coerce",
    )

    valid_historical = (
        np.isfinite(historical_rates)
        & historical_rates.between(0.0, 1.0)
    )

    historical_data = daily_predictions.loc[
        valid_historical
    ].copy()

    historical_data["historical_expected_clicks"] = (
        historical_rates.loc[valid_historical]
        * historical_data["impressions"]
    )

    # Aggregate historical estimates using identical covered observations.
    historical_predictions = (
        historical_data
        .groupby("landing_page", as_index=False)
        .agg(
            historical_covered_impressions=(
                "impressions", "sum"
            ),
            historical_covered_clicks=(
                "clicks", "sum"
            ),
            historical_expected_clicks=(
                "historical_expected_clicks", "sum"
            ),
        )
    )

    result = result.merge(
        historical_predictions,
        on="landing_page",
        how="left",
        validate="one_to_one",
    )

    for column in [
        "historical_covered_impressions",
        "historical_covered_clicks",
    ]:
        result[column] = (
            result[column].fillna(0).astype(int)
        )

    historical_covered_impressions = (
        result["historical_covered_impressions"].where(
            result["historical_covered_impressions"] > 0
        )
    )

    if (
        result["historical_covered_impressions"]
        > result["evaluation_impressions"]
    ).any():
        raise ValueError(
            "Historical impressions exceed evaluation impressions."
        )

    # Calculate impression-weighted historical expected CTR.
    result["historical_expected_ctr"] = (
        result["historical_expected_clicks"]
        / historical_covered_impressions
    )

    # Calculate historical impression coverage.
    result["historical_impression_coverage"] = (
        result["historical_covered_impressions"]
        / evaluation_impressions
    )

    # Calculate the signed historical click gap.
    result["historical_estimated_click_gap"] = (
        result["historical_expected_clicks"]
        - result["historical_covered_clicks"]
    ).where(
        result["historical_covered_impressions"] > 0
    )

    return result
