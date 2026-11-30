import numpy as np
import pandas as pd

from config.settings import (
    ML_HISTORICAL_WINDOWS,
    ML_EXPERIMENT_SCENARIOS,
)

from src.analysis.machine_learning.data_preparation import (
    prepare_weekly_data,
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


# Train the selected model and estimate CTR for complete evaluation weeks.
def predict_weekly_ctr(
    df: pd.DataFrame,
    evaluation_start,
    evaluation_end,
    page_type_patterns: dict[str, list[str]],
) -> pd.DataFrame:

    evaluation_start = pd.Timestamp(evaluation_start).normalize()
    evaluation_end = pd.Timestamp(evaluation_end).normalize()

    if evaluation_start > evaluation_end:
        raise ValueError(
            "Evaluation start must not be after evaluation end."
        )

    data = df.copy()

    data["date"] = pd.to_datetime(
        data["date"],
        errors="raise",
    ).dt.normalize()

    data = data.loc[
        data["date"] <= evaluation_end
    ].copy()

    weekly_data = prepare_weekly_data(
        data,
        page_type_patterns,
    )

    features = create_features(
        weekly_data,
        ML_HISTORICAL_WINDOWS,
    )

    week_end = (
        features["week_start"]
        + pd.Timedelta(days=6)
    )

    training_data = features.loc[
        week_end < evaluation_start
    ].copy()

    evaluation_data = features.loc[
        (features["week_start"] >= evaluation_start)
        & (week_end <= evaluation_end)
    ].copy()

    if evaluation_data.empty:
        return pd.DataFrame(columns=[
            "landing_page",
            "week_start",
            "week_end",
            "page_type",
            "impressions",
            "clicks",
            "avg_position",
            "CTR",
            "historical_ctr_12w",
            "ml_expected_ctr",
            "ml_expected_clicks",
            "ml_ctr_gap",
            "ml_estimated_click_gap",
        ])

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

    X_train, y_train, _, _ = prepare_model_dataset(
        training_data,
        use_impression_weights=False,
    )

    X_evaluation, _, _, _ = prepare_model_dataset(
        evaluation_data,
        use_impression_weights=False,
    )

    model, training_duration = train_model(
        model_name="random_forest",
        X_train=X_train,
        y_train=y_train,
        sample_weights=None,
    )

    predictions = generate_predictions(
        model,
        X_evaluation,
    )

    predictions = np.clip(
        predictions,
        0.0,
        1.0,
    )

    result = evaluation_data[[
        "landing_page",
        "week_start",
        "page_type",
        "impressions",
        "clicks",
        "avg_position",
        "CTR",
        "historical_ctr_12w",
    ]].copy()

    result["week_end"] = (
        result["week_start"]
        + pd.Timedelta(days=6)
    )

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
        ["landing_page", "week_start"]
    ).reset_index(drop=True)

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


# Aggregate weekly predictions into page-level CTR estimates.
def aggregate_page_predictions(
    weekly_predictions: pd.DataFrame,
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

    predictions = (
        weekly_predictions
        .groupby("landing_page", as_index=False)
        .agg(
            ml_covered_impressions=("impressions", "sum"),
            ml_covered_clicks=("clicks", "sum"),
            ml_expected_clicks=("ml_expected_clicks", "sum"),
            ml_covered_weeks=("week_start", "nunique"),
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
        "ml_covered_weeks",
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

    # Compare actual and estimated CTR over identical covered observations.
    result["ml_ctr_difference"] = (
        result["ml_covered_actual_ctr"]
        - result["ml_expected_ctr"]
    ).where(has_coverage)

    # Calculate the signed click gap only over covered observations.
    result["ml_estimated_click_gap"] = (
        result["ml_expected_clicks"]
        - result["ml_covered_clicks"]
    ).where(has_coverage)

    return result