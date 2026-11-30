
import numpy as np
import pandas as pd

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)

from sklearn.pipeline import Pipeline


# Validate the actual CTR, predicted CTR, and impression values.
def validate_evaluation_inputs(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    impressions: np.ndarray,
) -> None:

    # Validate array dimensions.
    if any(
        values.ndim != 1
        for values in (y_true, y_pred, impressions)
    ):
        raise ValueError(
            "Evaluation inputs must be one-dimensional."
        )

    # Reject empty evaluation datasets.
    if len(y_true) == 0:
        raise ValueError(
            "Evaluation data must not be empty."
        )

    # Validate the number of observations.
    if not (
        len(y_true)
        == len(y_pred)
        == len(impressions)
    ):
        raise ValueError(
            "Evaluation inputs must have the same length."
        )

    # Reject missing and infinite values.
    if not all(
        np.isfinite(values).all()
        for values in (y_true, y_pred, impressions)
    ):
        raise ValueError(
            "Evaluation inputs must contain finite values."
        )

    # Validate the actual CTR range.
    if ((y_true < 0) | (y_true > 1)).any():
        raise ValueError(
            "Actual CTR must be between 0 and 1."
        )

    # Validate impression values.
    if (impressions <= 0).any():
        raise ValueError(
            "Impressions must contain positive values."
        )


# Generate raw CTR predictions from a trained model.
def generate_predictions(
    model: Pipeline,
    X: pd.DataFrame,
) -> np.ndarray:

    if not isinstance(X, pd.DataFrame):
        raise ValueError(
            "X must be a pandas DataFrame."
        )

    if X.empty:
        raise ValueError(
            "Prediction data must not be empty."
        )

    # Generate predictions without clipping.
    predictions = np.asarray(
        model.predict(X),
        dtype=float,
    )

    # Validate prediction dimensions.
    if predictions.ndim != 1:
        raise ValueError(
            "Model predictions must be one-dimensional."
        )

    if len(predictions) != len(X):
        raise ValueError(
            "Prediction count must match input observations."
        )

    # Reject invalid numerical predictions.
    if not np.isfinite(predictions).all():
        raise ValueError(
            "Model predictions must contain finite values."
        )

    return predictions


# Calculate regression metrics and diagnostic statistics.
def calculate_metrics(
    y_true: np.ndarray | pd.Series,
    y_pred: np.ndarray | pd.Series,
    impressions: np.ndarray | pd.Series,
) -> dict:

    # Convert evaluation inputs to numerical arrays.
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    impressions = np.asarray(impressions, dtype=float)

    # Validate evaluation inputs.
    validate_evaluation_inputs(
        y_true,
        y_pred,
        impressions,
    )

    # Identify predictions outside the valid CTR range.
    clipped_mask = (
        (y_pred < 0) | (y_pred > 1)
    )

    clipped_count = int(clipped_mask.sum())

    # Restrict predictions to the valid CTR range.
    predictions = np.clip(y_pred, 0, 1)

    # Calculate standard regression metrics.
    mae = mean_absolute_error(
        y_true,
        predictions,
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_true,
            predictions,
        )
    )

    # Calculate R-squared only when it is meaningful.
    if len(y_true) < 2 or np.all(y_true == y_true[0]):
        r2 = np.nan
    else:
        r2 = r2_score(
            y_true,
            predictions,
        )

    # Calculate impression-weighted regression metrics.
    weighted_mae = mean_absolute_error(
        y_true,
        predictions,
        sample_weight=impressions,
    )

    weighted_rmse = np.sqrt(
        mean_squared_error(
            y_true,
            predictions,
            sample_weight=impressions,
        )
    )

    # Calculate weighted CTR statistics.
    weighted_actual_ctr = np.average(
        y_true,
        weights=impressions,
    )

    weighted_predicted_ctr = np.average(
        predictions,
        weights=impressions,
    )

    # Calculate systematic prediction bias.
    weighted_bias = (
        weighted_predicted_ctr
        - weighted_actual_ctr
    )

    # Return evaluation metrics and diagnostic statistics.
    return {
        "observations": len(y_true),
        "total_impressions": float(impressions.sum()),
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
        "weighted_mae": float(weighted_mae),
        "weighted_rmse": float(weighted_rmse),
        "mean_actual_ctr": float(y_true.mean()),
        "mean_predicted_ctr": float(predictions.mean()),
        "weighted_actual_ctr": float(weighted_actual_ctr),
        "weighted_predicted_ctr": float(
            weighted_predicted_ctr
        ),
        "weighted_bias": float(weighted_bias),
        "clipped_predictions_count": clipped_count,
        "clipped_predictions_percentage": (
            clipped_count / len(y_true) * 100
        ),
    }


# Calculate evaluation metrics separately for each page type.
def evaluate_by_page_type(
    y_true: np.ndarray | pd.Series,
    y_pred: np.ndarray | pd.Series,
    impressions: np.ndarray | pd.Series,
    page_types: np.ndarray | pd.Series,
) -> pd.DataFrame:

    # Convert inputs to arrays.
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    impressions = np.asarray(impressions, dtype=float)
    page_types = np.asarray(page_types)

    # Validate numerical evaluation inputs.
    validate_evaluation_inputs(
        y_true,
        y_pred,
        impressions,
    )

    # Validate page type dimensions and length.
    if (
        page_types.ndim != 1
        or len(page_types) != len(y_true)
    ):
        raise ValueError(
            "Page types must match evaluation observations."
        )

    # Reject missing or invalid page type values.
    if not all(
        isinstance(value, str) and value.strip()
        for value in page_types
    ):
        raise ValueError(
            "Page types must contain non-empty strings."
        )

    results = []

    # Calculate metrics independently for each page type.
    for page_type in sorted(np.unique(page_types)):

        mask = page_types == page_type

        metrics = calculate_metrics(
            y_true=y_true[mask],
            y_pred=y_pred[mask],
            impressions=impressions[mask],
        )

        results.append({
            "page_type": page_type,
            **metrics,
        })

    return pd.DataFrame(results)


# Evaluate a trained model using overall and page-type metrics.
def evaluate_model(
    model: Pipeline,
    X: pd.DataFrame,
    y: pd.Series,
    metadata: pd.DataFrame,
) -> tuple[dict, pd.DataFrame]:

    # Validate evaluation input types.
    if not isinstance(X, pd.DataFrame):
        raise ValueError(
            "X must be a pandas DataFrame."
        )

    if not isinstance(y, pd.Series):
        raise ValueError(
            "y must be a pandas Series."
        )

    if not isinstance(metadata, pd.DataFrame):
        raise ValueError(
            "Metadata must be a pandas DataFrame."
        )

    # Validate the number of observations.
    if not len(X) == len(y) == len(metadata):
        raise ValueError(
            "Evaluation inputs must have the same length."
        )

    # Validate index alignment.
    if not (
        X.index.equals(y.index)
        and X.index.equals(metadata.index)
    ):
        raise ValueError(
            "Evaluation input indices must match."
        )

    # Validate required metadata columns.
    required_columns = {
        "impressions",
        "page_type",
    }

    missing_columns = (
        required_columns - set(metadata.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # Generate raw predictions once.
    predictions = generate_predictions(
        model,
        X,
    )

    # Extract evaluation metadata.
    impressions = metadata["impressions"]
    page_types = metadata["page_type"]

    # Calculate overall model performance.
    overall_metrics = calculate_metrics(
        y_true=y,
        y_pred=predictions,
        impressions=impressions,
    )

    # Calculate performance separately for each page type.
    page_type_metrics = evaluate_by_page_type(
        y_true=y,
        y_pred=predictions,
        impressions=impressions,
        page_types=page_types,
    )

    return overall_metrics, page_type_metrics
