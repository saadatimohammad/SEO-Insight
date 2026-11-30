
import logging

from itertools import product
from copy import deepcopy
from time import perf_counter

import pandas as pd

from config.settings import (
    ML_EXPERIMENT_CONFIG,
    ML_HISTORICAL_WINDOWS,
    ML_RANDOM_STATE,
    ML_MODEL_PARAMETERS,
    validate_experiment_config,
    validate_experiment_scenario,
    validate_experiment_models,
    validate_boolean,
    validate_historical_windows,
    validate_random_state,
)

from src.analysis.machine_learning.model_dataset import (
    filter_eligible_observations,
    prepare_model_dataset,
)

from src.analysis.machine_learning.training import (
    train_model,
)

from src.analysis.machine_learning.evaluation import (
    evaluate_model,
)

import numpy as np

from config.settings import (
    ML_EXPERIMENT_RANKING_METRIC,
    ML_RANKING_METRIC_DIRECTIONS,
    validate_ranking_metric,
)


# Initialize the module logger.
logger = logging.getLogger(__name__)


# Generate all experiment combinations from validated configuration.
def generate_experiment_combinations(
    experiment_config: dict | None = None,
) -> list[dict]:

    # Use the default experiment configuration when not provided.
    if experiment_config is None:
        experiment_config = ML_EXPERIMENT_CONFIG

    # Validate the complete experiment configuration.
    config = validate_experiment_config(
        experiment_config
    )

    experiments = []

    # Generate every model, scenario, and weighting combination.
    combinations = product(
        config["models"],
        config["scenarios"].items(),
        config["weighting_options"],
    )

    # Build an independent configuration for each experiment.
    for index, combination in enumerate(
        combinations,
        start=1,
    ):

        model_name, scenario, use_impression_weights = (
            combination
        )

        scenario_name, scenario_config = scenario

        experiment = {
            "experiment_id": f"EXP_{index:03d}",
            "model_name": model_name,
            "scenario_name": scenario_name,
            "use_impression_weights": use_impression_weights,
            "default_min_impressions": (
                scenario_config["default_min_impressions"]
            ),
            "min_impressions_by_page_type": deepcopy(
                scenario_config[
                    "min_impressions_by_page_type"
                ]
            ),
        }

        experiments.append(experiment)

    return experiments


# Validate the configuration of an individual experiment.
def validate_experiment(experiment: dict) -> dict:

    if not isinstance(experiment, dict):
        raise ValueError(
            "Experiment must be a dictionary."
        )

    required_keys = {
        "experiment_id",
        "model_name",
        "scenario_name",
        "use_impression_weights",
        "default_min_impressions",
        "min_impressions_by_page_type",
    }

    supplied_keys = set(experiment)

    missing_keys = required_keys - supplied_keys
    unknown_keys = supplied_keys - required_keys

    if missing_keys:
        raise ValueError(
            f"Missing experiment keys: {sorted(missing_keys)}"
        )

    if unknown_keys:
        raise ValueError(
            f"Unknown experiment keys: "
            f"{sorted(unknown_keys, key=str)}"
        )

    experiment_id = experiment["experiment_id"]

    if (
        not isinstance(experiment_id, str)
        or not experiment_id.strip()
        or experiment_id != experiment_id.strip()
    ):
        raise ValueError(
            "Experiment ID must be a non-empty string "
            "without surrounding whitespace."
        )

    model_name = validate_experiment_models(
        [experiment["model_name"]]
    )[0]

    use_impression_weights = validate_boolean(
        experiment["use_impression_weights"],
        "use_impression_weights",
    )

    scenario_name = experiment["scenario_name"]

    scenario_config = validate_experiment_scenario(
        scenario_name,
        {
            "default_min_impressions": (
                experiment["default_min_impressions"]
            ),
            "min_impressions_by_page_type": (
                experiment["min_impressions_by_page_type"]
            ),
        },
    )

    return {
        "experiment_id": experiment_id,
        "model_name": model_name,
        "scenario_name": scenario_name,
        "use_impression_weights": use_impression_weights,
        **scenario_config,
    }


# Validate the datasets shared by all experiments.
def validate_experiment_datasets(
    train_data: pd.DataFrame,
    validation_data: pd.DataFrame,
) -> None:

    # Validate input dataset types.
    if not isinstance(train_data, pd.DataFrame):
        raise ValueError(
            "Training data must be a pandas DataFrame."
        )

    if not isinstance(validation_data, pd.DataFrame):
        raise ValueError(
            "Validation data must be a pandas DataFrame."
        )

    if train_data.empty:
        raise ValueError(
            "Training data must not be empty."
        )

    if validation_data.empty:
        raise ValueError(
            "Validation data must not be empty."
        )

    # Validate chronological separation.
    if (
        "week_start" not in train_data.columns
        or "week_start" not in validation_data.columns
    ):
        raise ValueError(
            "Both datasets must contain week_start."
        )

    train_weeks = pd.to_datetime(
        train_data["week_start"],
        errors="raise",
    )

    validation_weeks = pd.to_datetime(
        validation_data["week_start"],
        errors="raise",
    )

    if (
        train_weeks.isna().any()
        or validation_weeks.isna().any()
    ):
        raise ValueError(
            "Dataset weeks must not contain missing values."
        )

    if train_weeks.max() >= validation_weeks.min():
        raise ValueError(
            "Training weeks must precede validation weeks."
        )


# Run an independent model training and evaluation experiment.
def run_experiment(
    experiment: dict,
    train_data: pd.DataFrame,
    validation_data: pd.DataFrame,
    historical_windows: tuple = ML_HISTORICAL_WINDOWS,
    random_state: int = ML_RANDOM_STATE,
) -> tuple[dict, pd.DataFrame]:

    # Validate experiment configuration.
    experiment = validate_experiment(experiment)

    historical_windows = validate_historical_windows(
        historical_windows,
        "historical_windows",
    )

    random_state = validate_random_state(
        random_state,
        "random_state",
    )

    # Validate the training and validation datasets.
    validate_experiment_datasets(
        train_data,
        validation_data,
    )

    # Extract experiment settings.
    model_name = experiment["model_name"]

    use_impression_weights = (
        experiment["use_impression_weights"]
    )

    default_min_impressions = (
        experiment["default_min_impressions"]
    )

    min_impressions_by_page_type = (
        experiment["min_impressions_by_page_type"]
    )

    model_parameters = deepcopy(
        ML_MODEL_PARAMETERS[model_name]
    )

    # Filter training observations using scenario thresholds.
    train_eligible = filter_eligible_observations(
        train_data,
        default_min_impressions,
        min_impressions_by_page_type,
    )

    if train_eligible.empty:
        raise ValueError(
            "No eligible training observations remain "
            "after applying experiment thresholds."
        )

    # Use the same validation eligibility rule for all experiments.
    validation_eligible = filter_eligible_observations(
        validation_data,
        1,
        {},
    )

    if validation_eligible.empty:
        raise ValueError(
            "No eligible validation observations remain."
        )

    # Prepare the training dataset.
    (
        X_train,
        y_train,
        sample_weights,
        train_metadata,
    ) = prepare_model_dataset(
        train_eligible,
        historical_windows=historical_windows,
        use_impression_weights=use_impression_weights,
    )

    # Prepare the common validation dataset.
    (
        X_validation,
        y_validation,
        _,
        validation_metadata,
    ) = prepare_model_dataset(
        validation_eligible,
        historical_windows=historical_windows,
        use_impression_weights=False,
    )

    # Train an independent regression pipeline.
    model, training_duration = train_model(
        model_name=model_name,
        X_train=X_train,
        y_train=y_train,
        sample_weights=sample_weights,
        historical_windows=historical_windows,
        random_state=random_state,
        model_params=model_parameters,
    )

    # Measure model evaluation duration.
    evaluation_start = perf_counter()

    overall_metrics, page_type_metrics = evaluate_model(
        model,
        X_validation,
        y_validation,
        validation_metadata,
    )

    evaluation_duration = (
        perf_counter() - evaluation_start
    )

    # Store experiment identification and reproducibility information.
    experiment_metadata = {
        "experiment_id": experiment["experiment_id"],
        "model_name": model_name,
        "scenario_name": experiment["scenario_name"],
        "use_impression_weights": use_impression_weights,
        "training_observations": len(X_train),
        "training_impressions": float(
            train_metadata["impressions"].sum()
        ),
        "training_duration_seconds": training_duration,
        "evaluation_duration_seconds": evaluation_duration,
        "random_state": random_state,
        "model_parameters": deepcopy(model_parameters),
        "impression_thresholds": {
            "default_min_impressions": default_min_impressions,
            "min_impressions_by_page_type": deepcopy(
                min_impressions_by_page_type
            ),
        },
        "historical_windows": historical_windows,
        "status": "success",
        "error_message": None,
    }

    # Combine experiment metadata with overall evaluation metrics.
    overall_result = {
        **experiment_metadata,
        **overall_metrics,
    }

    # Attach experiment identifiers to page-type results.
    page_type_result = page_type_metrics.copy()

    page_type_result.insert(
        0,
        "use_impression_weights",
        use_impression_weights,
    )

    page_type_result.insert(
        0,
        "scenario_name",
        experiment["scenario_name"],
    )

    page_type_result.insert(
        0,
        "model_name",
        model_name,
    )

    page_type_result.insert(
        0,
        "experiment_id",
        experiment["experiment_id"],
    )

    return overall_result, page_type_result


# Create a structured result for a failed experiment.
def create_failed_experiment_result(
    experiment: dict,
    error: Exception,
    historical_windows: tuple,
    random_state: int,
) -> dict:

    model_name = experiment["model_name"]

    return {
        "experiment_id": experiment["experiment_id"],
        "model_name": model_name,
        "scenario_name": experiment["scenario_name"],
        "use_impression_weights": (
            experiment["use_impression_weights"]
        ),
        "training_observations": None,
        "training_impressions": None,
        "training_duration_seconds": None,
        "evaluation_duration_seconds": None,
        "random_state": random_state,
        "model_parameters": deepcopy(
            ML_MODEL_PARAMETERS[model_name]
        ),
        "impression_thresholds": {
            "default_min_impressions": (
                experiment["default_min_impressions"]
            ),
            "min_impressions_by_page_type": deepcopy(
                experiment["min_impressions_by_page_type"]
            ),
        },
        "historical_windows": historical_windows,
        "status": "failed",
        "error_message": (
            f"{type(error).__name__}: {error}"
        ),
        "observations": None,
        "total_impressions": None,
        "mae": None,
        "rmse": None,
        "r2": None,
        "weighted_mae": None,
        "weighted_rmse": None,
        "mean_actual_ctr": None,
        "mean_predicted_ctr": None,
        "weighted_actual_ctr": None,
        "weighted_predicted_ctr": None,
        "weighted_bias": None,
        "clipped_predictions_count": None,
        "clipped_predictions_percentage": None,
    }


# Run all configured experiments and collect their results.
def run_all_experiments(
    train_data: pd.DataFrame,
    validation_data: pd.DataFrame,
    experiment_config: dict | None = None,
    historical_windows: tuple = ML_HISTORICAL_WINDOWS,
    random_state: int = ML_RANDOM_STATE,
) -> tuple[pd.DataFrame, pd.DataFrame]:

    # Validate shared settings before starting any experiment.
    historical_windows = validate_historical_windows(
        historical_windows,
        "historical_windows",
    )

    random_state = validate_random_state(
        random_state,
        "random_state",
    )

    # Reject invalid shared datasets before starting the batch.
    validate_experiment_datasets(
        train_data,
        validation_data,
    )

    # Generate all configured experiment combinations.
    experiments = generate_experiment_combinations(
        experiment_config
    )

    total_experiments = len(experiments)

    overall_results = []
    page_type_results = []

    successful_experiments = 0
    failed_experiments = 0

    batch_start = perf_counter()

    logger.info(
        "Starting %d machine learning experiments.",
        total_experiments,
    )

    # Execute experiments sequentially.
    for index, experiment in enumerate(
        experiments,
        start=1,
    ):

        experiment_id = experiment["experiment_id"]

        logger.info(
            "[%d/%d] Starting %s | Model: %s | "
            "Scenario: %s | Weighted: %s",
            index,
            total_experiments,
            experiment_id,
            experiment["model_name"],
            experiment["scenario_name"],
            experiment["use_impression_weights"],
        )

        experiment_start = perf_counter()

        try:

            # Train and evaluate the current experiment.
            overall_result, page_type_result = run_experiment(
                experiment=experiment,
                train_data=train_data,
                validation_data=validation_data,
                historical_windows=historical_windows,
                random_state=random_state,
            )

        except Exception as error:

            # Record the failed experiment and continue the batch.
            failed_result = create_failed_experiment_result(
                experiment=experiment,
                error=error,
                historical_windows=historical_windows,
                random_state=random_state,
            )

            failed_result["experiment_duration_seconds"] = (
                perf_counter() - experiment_start
            )

            overall_results.append(failed_result)

            failed_experiments += 1

            logger.exception(
                "[%d/%d] Experiment %s failed: %s",
                index,
                total_experiments,
                experiment_id,
                error,
            )

            continue

        # Record the total duration of the successful experiment.
        overall_result["experiment_duration_seconds"] = (
            perf_counter() - experiment_start
        )

        overall_results.append(overall_result)
        page_type_results.append(page_type_result)

        successful_experiments += 1

        logger.info(
            "[%d/%d] Completed %s | "
            "Weighted MAE: %.8f | Duration: %.3f seconds",
            index,
            total_experiments,
            experiment_id,
            overall_result["weighted_mae"],
            overall_result["experiment_duration_seconds"],
        )

    # Convert overall experiment results into a DataFrame.
    overall_df = pd.DataFrame(overall_results)

    # Combine page-type results from successful experiments.
    if page_type_results:

        page_type_df = pd.concat(
            page_type_results,
            ignore_index=True,
        )

    else:

        page_type_df = pd.DataFrame(
            columns=[
                "experiment_id",
                "model_name",
                "scenario_name",
                "use_impression_weights",
                "page_type",
                "observations",
                "total_impressions",
                "mae",
                "rmse",
                "r2",
                "weighted_mae",
                "weighted_rmse",
                "mean_actual_ctr",
                "mean_predicted_ctr",
                "weighted_actual_ctr",
                "weighted_predicted_ctr",
                "weighted_bias",
                "clipped_predictions_count",
                "clipped_predictions_percentage",
            ]
        )

    # Calculate the total batch execution duration.
    batch_duration = perf_counter() - batch_start

    logger.info(
        "Experiment batch completed | Total: %d | "
        "Successful: %d | Failed: %d | "
        "Duration: %.3f seconds",
        total_experiments,
        successful_experiments,
        failed_experiments,
        batch_duration,
    )

    return overall_df, page_type_df


# Rank successful experiments using the selected evaluation metric.
def rank_experiment_results(
    overall_results: pd.DataFrame,
    ranking_metric: str = ML_EXPERIMENT_RANKING_METRIC,
) -> pd.DataFrame:

    # Validate the selected ranking metric.
    ranking_metric = validate_ranking_metric(
        ranking_metric
    )

    # Validate the input dataset type.
    if not isinstance(overall_results, pd.DataFrame):
        raise ValueError(
            "Overall results must be a pandas DataFrame."
        )

    # Validate required result columns.
    required_columns = {
        "experiment_id",
        "status",
        ranking_metric,
    }

    missing_columns = (
        required_columns - set(overall_results.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing required columns: "
            f"{sorted(missing_columns)}"
        )

    # Create an independent copy of the input data.
    results = overall_results.copy()

    # Reject duplicate or missing experiment identifiers.
    if (
        results["experiment_id"].isna().any()
        or not results["experiment_id"].is_unique
    ):
        raise ValueError(
            "Experiment IDs must be unique and non-missing."
        )

    # Keep only successful experiments.
    results = results.loc[
        results["status"] == "success"
    ].copy()

    # Convert ranking metric values to numerical values.
    metric_values = pd.to_numeric(
        results[ranking_metric],
        errors="coerce",
    )

    # Exclude missing and infinite metric values.
    valid_mask = np.isfinite(metric_values)

    results = results.loc[valid_mask].copy()

    results[ranking_metric] = metric_values.loc[
        valid_mask
    ]

    # Remove an existing rank column before recalculating ranks.
    if "rank" in results.columns:
        results = results.drop(columns=["rank"])

    # Determine the ranking direction.
    ascending = (
        ML_RANKING_METRIC_DIRECTIONS[
            ranking_metric
        ] == "ascending"
    )

    # Sort experiments by metric value and experiment ID.
    results = results.sort_values(
        by=[
            ranking_metric,
            "experiment_id",
        ],
        ascending=[
            ascending,
            True,
        ],
    ).reset_index(drop=True)

    # Calculate dense ranks for valid experiments.
    ranks = results[ranking_metric].rank(
        method="dense",
        ascending=ascending,
    ).astype(int)

    # Insert the rank column at the beginning.
    results.insert(
        0,
        "rank",
        ranks,
    )

    return results

