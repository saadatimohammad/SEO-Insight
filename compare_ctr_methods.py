
import argparse
import logging
import math
from pathlib import Path

import numpy as np
import pandas as pd

from config.settings import (
    CONFIG,
    DATASETS,
    ML_HISTORICAL_WINDOWS,
    ML_EXPERIMENT_CONFIG,
)

from src.data.schemas import col

from src.analysis.machine_learning.data_preparation import (
    prepare_daily_data,
)

from src.analysis.machine_learning.feature_engineering import (
    create_features,
)

from src.analysis.machine_learning.data_split import (
    split_temporal_data,
)

from src.analysis.machine_learning.model_dataset import (
    filter_eligible_observations,
    prepare_model_dataset,
)

from src.analysis.machine_learning.training import train_model

from src.analysis.machine_learning.evaluation import (
    generate_predictions,
    calculate_metrics,
    evaluate_by_page_type,
)

from src.analysis.seo_opportunities.ctr.core import (
    aggregate_pages,
    classify_page_type,
    estimate_bandwidth,
    estimate_expected_ctr,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


# Parse the requested evaluation dataset.
def parse_arguments():

    parser = argparse.ArgumentParser(
        description="Compare daily CTR estimation methods."
    )

    parser.add_argument(
        "--dataset",
        choices=["validation", "test"],
        required=True,
        help="Dataset used for evaluation.",
    )

    return parser.parse_args()


# Load daily data and prepare chronological datasets.
def prepare_data(dataset):

    df = pd.read_csv(
        DATASETS["pages"]["cleaned_path"]
    )

    patterns = CONFIG["ctr_opportunities"]["page_type_patterns"]

    daily = prepare_daily_data(df, patterns)

    features = create_features(
        daily,
        ML_HISTORICAL_WINDOWS,
    )

    train, validation, test = split_temporal_data(features)

    if dataset == "validation":

        evaluation = validation.copy()

    elif dataset == "test":

        train = pd.concat(
            [train, validation],
            ignore_index=True,
        )

        evaluation = test.copy()

    else:

        raise ValueError(f"Unsupported dataset: {dataset}")

    evaluation = filter_eligible_observations(
        evaluation,
        default_min_impressions=1,
        min_impressions_by_page_type={},
    )

    return train, evaluation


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


# Aggregate training observations into historical page records.
def prepare_statistical_history(train):

    patterns = CONFIG["ctr_opportunities"]["page_type_patterns"]

    history = train.rename(
        columns={
            "landing_page": col("landing_page"),
            "impressions": col("impressions"),
            "clicks": col("clicks"),
            "avg_position": col("position"),
        }
    )

    history = aggregate_pages(history)

    history["page_type"] = history[
        col("landing_page")
    ].map(
        lambda url: classify_page_type(url, patterns)
    )

    return history


# Estimate daily CTR using the existing statistical peer model.
def predict_statistical_ctr(train, evaluation):

    history = prepare_statistical_history(train)

    bandwidth = estimate_bandwidth(
        history[col("position")].to_numpy()
    )

    minimum_effective_peers = CONFIG[
        "ctr_opportunities"
    ]["minimum_effective_peers"]

    specialized_types = (
        "product",
        "category",
        "article",
    )

    specialized_history = {
        page_type: history.loc[
            history["page_type"] == page_type
        ].copy()
        for page_type in specialized_types
    }

    predictions = []

    for row in evaluation.itertuples(index=False):

        benchmark = estimate_expected_ctr(
            row.landing_page,
            row.avg_position,
            history,
            bandwidth,
        )

        if row.page_type in specialized_types:

            specialized = estimate_expected_ctr(
                row.landing_page,
                row.avg_position,
                specialized_history[row.page_type],
                bandwidth,
            )

            if (
                specialized["benchmark_effective_pages"]
                >= minimum_effective_peers
                and math.isfinite(
                    specialized["benchmark_ctr_low"]
                )
            ):

                benchmark = specialized

        predictions.append(
            benchmark["expected_ctr"]
        )

    return np.asarray(predictions, dtype=float)


# Train and evaluate the selected HistGradientBoosting configuration.
def predict_hist_gradient_boosting(train, evaluation):

    scenario = ML_EXPERIMENT_CONFIG["scenarios"]["B"]

    eligible_train = filter_eligible_observations(
        train,
        default_min_impressions=scenario[
            "default_min_impressions"
        ],
        min_impressions_by_page_type=scenario[
            "min_impressions_by_page_type"
        ],
    )

    logging.info(
        "HistGradientBoosting eligible training observations: %s",
        len(eligible_train),
    )

    X_train, y_train, _, _ = prepare_model_dataset(
        eligible_train,
        historical_windows=ML_HISTORICAL_WINDOWS,
        use_impression_weights=False,
    )

    X_evaluation, _, _, _ = prepare_model_dataset(
        evaluation,
        historical_windows=ML_HISTORICAL_WINDOWS,
        use_impression_weights=False,
    )

    model, duration = train_model(
        model_name="hist_gradient_boosting",
        X_train=X_train,
        y_train=y_train,
        sample_weights=None,
        historical_windows=ML_HISTORICAL_WINDOWS,
    )

    logging.info(
        "HistGradientBoosting training completed in %.3f seconds.",
        duration,
    )

    return generate_predictions(
        model,
        X_evaluation,
    )


# Compare all methods on identical daily evaluation observations.
def compare_methods(dataset):

    train, evaluation = prepare_data(dataset)

    logging.info(
        "Evaluation dataset: %s",
        dataset,
    )

    logging.info(
        "Training observations: %s",
        len(train),
    )

    logging.info(
        "Evaluation observations: %s",
        len(evaluation),
    )

    logging.info("Evaluating Historical CTR.")

    historical_predictions = predict_historical_ctr(
        train,
        evaluation,
    )

    logging.info("Evaluating Statistical Model.")

    statistical_predictions = predict_statistical_ctr(
        train,
        evaluation,
    )

    logging.info("Evaluating HistGradientBoosting.")

    ml_predictions = predict_hist_gradient_boosting(
        train,
        evaluation,
    )

    predictions = {
        "Historical CTR": historical_predictions,
        "Statistical Model": statistical_predictions,
        "HistGradientBoosting": ml_predictions,
    }

    actual = evaluation["CTR"].to_numpy(dtype=float)

    impressions = evaluation[
        "impressions"
    ].to_numpy(dtype=float)

    page_types = evaluation["page_type"].to_numpy()

    common_mask = np.ones(
        len(evaluation),
        dtype=bool,
    )

    coverage_results = []

    for method, values in predictions.items():

        valid_mask = np.isfinite(values)

        common_mask &= valid_mask

        coverage_results.append({
            "method": method,
            "valid_predictions": int(valid_mask.sum()),
            "missing_predictions": int((~valid_mask).sum()),
            "observation_coverage_pct": (
                valid_mask.mean() * 100
            ),
            "impression_coverage_pct": (
                impressions[valid_mask].sum()
                / impressions.sum()
                * 100
            ),
        })

    if not common_mask.any():

        raise ValueError(
            "No common valid predictions are available."
        )

    overall_results = []
    page_type_results = []

    for method, values in predictions.items():

        metrics = calculate_metrics(
            actual[common_mask],
            values[common_mask],
            impressions[common_mask],
        )

        overall_results.append({
            "method": method,
            **metrics,
        })

        by_page_type = evaluate_by_page_type(
            actual[common_mask],
            values[common_mask],
            impressions[common_mask],
            page_types[common_mask],
        )

        by_page_type.insert(0, "method", method)

        page_type_results.append(by_page_type)

    coverage = pd.DataFrame(coverage_results)

    overall = (
        pd.DataFrame(overall_results)
        .sort_values("weighted_mae")
        .reset_index(drop=True)
    )

    by_page_type = pd.concat(
        page_type_results,
        ignore_index=True,
    )

    print("\nPREDICTION COVERAGE")

    print(coverage.to_string(index=False))

    print(f"\nCOMMON {dataset.upper()} DATA")

    print("Observations:", int(common_mask.sum()))

    print(
        "Impressions:",
        int(impressions[common_mask].sum()),
    )

    print("\nOVERALL COMPARISON")

    print(
        overall[
            [
                "method",
                "observations",
                "mae",
                "rmse",
                "r2",
                "weighted_mae",
                "weighted_rmse",
                "weighted_bias",
                "weighted_actual_ctr",
                "weighted_predicted_ctr",
            ]
        ].to_string(index=False)
    )

    print("\nPAGE TYPE COMPARISON")

    print(
        by_page_type[
            [
                "method",
                "page_type",
                "observations",
                "weighted_mae",
                "weighted_rmse",
                "weighted_bias",
            ]
        ].to_string(index=False)
    )

    output_directory = Path("temp")

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    coverage.to_csv(
        output_directory
        / f"ctr_daily_method_{dataset}_coverage.csv",
        index=False,
    )

    overall.to_csv(
        output_directory
        / f"ctr_daily_method_{dataset}_comparison.csv",
        index=False,
    )

    by_page_type.to_csv(
        output_directory
        / f"ctr_daily_method_{dataset}_page_type_comparison.csv",
        index=False,
    )

    logging.info(
        "Comparison results saved to %s.",
        output_directory,
    )


if __name__ == "__main__":

    args = parse_arguments()

    compare_methods(args.dataset)
