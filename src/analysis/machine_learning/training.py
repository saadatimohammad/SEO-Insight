
from time import perf_counter

import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline

from config.settings import (
    ML_HISTORICAL_WINDOWS,
    ML_RANDOM_STATE,
)

from src.analysis.machine_learning.models import (
    create_model,
)


# Validate model training inputs.
def validate_training_inputs(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    sample_weights: pd.Series | None = None,
) -> None:

    # Validate input types.
    if not isinstance(X_train, pd.DataFrame):
        raise ValueError(
            "X_train must be a pandas DataFrame."
        )

    if not isinstance(y_train, pd.Series):
        raise ValueError(
            "y_train must be a pandas Series."
        )

    # Reject empty training datasets.
    if X_train.empty or y_train.empty:
        raise ValueError(
            "Training data must not be empty."
        )

    # Validate the number of training observations.
    if len(X_train) != len(y_train):
        raise ValueError(
            "X_train and y_train must have the same length."
        )

    # Validate feature and target index alignment.
    if not X_train.index.equals(y_train.index):
        raise ValueError(
            "X_train and y_train indices must match."
        )

    # Validate the observed CTR target.
    if not pd.api.types.is_numeric_dtype(y_train):
        raise ValueError(
            "Training targets must be numeric."
        )

    if (
        y_train.isna().any()
        or not y_train.between(0, 1).all()
    ):
        raise ValueError(
            "Training targets must be between 0 and 1."
        )

    # Skip weight validation for unweighted training.
    if sample_weights is None:
        return

    # Validate the sample weight type.
    if not isinstance(sample_weights, pd.Series):
        raise ValueError(
            "Sample weights must be a pandas Series."
        )

    # Validate sample weight length.
    if len(sample_weights) != len(X_train):
        raise ValueError(
            "Sample weights must match the training data length."
        )

    # Validate sample weight index alignment.
    if not sample_weights.index.equals(X_train.index):
        raise ValueError(
            "Sample weight indices must match training indices."
        )

    # Validate sample weight values.
    if not pd.api.types.is_numeric_dtype(sample_weights):
        raise ValueError(
            "Sample weights must be numeric."
        )

    if (
        sample_weights.isna().any()
        or not np.isfinite(sample_weights).all()
        or (sample_weights <= 0).any()
    ):
        raise ValueError(
            "Sample weights must contain finite positive values."
        )


# Train a regression model with its preprocessing pipeline.
def train_model(
    model_name: str,
    X_train: pd.DataFrame,
    y_train: pd.Series,
    sample_weights: pd.Series | None = None,
    historical_windows: tuple[int, ...] = ML_HISTORICAL_WINDOWS,
    random_state: int = ML_RANDOM_STATE,
    model_params: dict | None = None,
) -> tuple[Pipeline, float]:

    # Validate the training inputs.
    validate_training_inputs(
        X_train=X_train,
        y_train=y_train,
        sample_weights=sample_weights,
    )

    # Create an independent model pipeline.
    model = create_model(
        model_name=model_name,
        historical_windows=historical_windows,
        random_state=random_state,
        model_params=model_params,
    )

    # Start measuring training duration.
    start_time = perf_counter()

    # Train the model with optional impression-based weights.
    if sample_weights is not None:

        model.fit(
            X_train,
            y_train,
            regressor__sample_weight=sample_weights,
        )

    else:

        model.fit(
            X_train,
            y_train,
        )

    # Calculate the total fitting duration in seconds.
    training_duration = perf_counter() - start_time

    return model, training_duration
