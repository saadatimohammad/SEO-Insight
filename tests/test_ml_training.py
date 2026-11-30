
import numpy as np
import pandas as pd
import pytest

from sklearn.pipeline import Pipeline
from sklearn.utils.validation import check_is_fitted

from src.analysis.machine_learning.models import (
    get_available_models,
)

from src.analysis.machine_learning.training import (
    train_model,
    validate_training_inputs,
)


# Create a small training dataset with historical features.
@pytest.fixture
def training_data():

    X = pd.DataFrame({
        "impressions": [100, 200, 300, 400, 500, 600],
        "avg_position": [2, 4, 6, 8, 10, 12],
        "page_type": [
            "article",
            "product",
            "category",
            "article",
            "product",
            "other",
        ],
        "month": [1, 1, 2, 2, 3, 3],
        "week_of_year": [1, 2, 5, 6, 9, 10],
        "historical_impressions_4w": [
            0, 100, 200, 300, 400, 500
        ],
        "historical_active_weeks_4w": [
            0, 1, 2, 3, 4, 4
        ],
        "historical_ctr_4w": [
            np.nan, 0.15, 0.10, 0.08, 0.05, 0.03
        ],
        "historical_position_4w": [
            np.nan, 3, 5, 7, 9, 11
        ],
    })

    y = pd.Series(
        [0.20, 0.15, 0.10, 0.08, 0.05, 0.03],
        name="CTR",
    )

    weights = X["impressions"].astype(float)

    return X, y, weights


# Verify valid weighted training inputs.
def test_valid_weighted_inputs(training_data):

    X, y, weights = training_data

    validate_training_inputs(X, y, weights)


# Verify valid unweighted training inputs.
def test_valid_unweighted_inputs(training_data):

    X, y, _ = training_data

    validate_training_inputs(X, y)


# Verify that every supported model can be trained.
@pytest.mark.parametrize(
    "model_name",
    get_available_models(),
)
@pytest.mark.parametrize("weighted", [False, True])
def test_train_all_models(
    training_data,
    model_name,
    weighted,
):

    X, y, weights = training_data

    model, duration = train_model(
        model_name=model_name,
        X_train=X,
        y_train=y,
        sample_weights=weights if weighted else None,
        historical_windows=(4,),
    )

    assert isinstance(model, Pipeline)

    check_is_fitted(
        model.named_steps["preprocessor"]
    )

    check_is_fitted(
        model.named_steps["regressor"]
    )

    assert isinstance(duration, float)
    assert np.isfinite(duration)
    assert duration >= 0

    predictions = model.predict(X)

    assert predictions.shape == (len(X),)
    assert np.isfinite(predictions).all()


# Verify that sample weights affect model fitting.
def test_sample_weights_affect_training(training_data):

    X, y, weights = training_data

    weighted_model, _ = train_model(
        "linear_regression",
        X,
        y,
        sample_weights=weights,
        historical_windows=(4,),
        model_params={"fit_intercept": True},
    )

    unweighted_model, _ = train_model(
        "linear_regression",
        X,
        y,
        historical_windows=(4,),
        model_params={"fit_intercept": True},
    )

    # Use a constant-feature dataset to isolate weighting.
    constant_X = pd.concat(
        [X.iloc[[0]]] * len(X),
        ignore_index=True,
    )

    weighted_model.fit(
        constant_X,
        y,
        regressor__sample_weight=weights,
    )

    unweighted_model.fit(
        constant_X,
        y,
    )

    weighted_predictions = weighted_model.predict(
        constant_X
    )

    unweighted_predictions = unweighted_model.predict(
        constant_X
    )

    assert np.allclose(
        weighted_predictions,
        np.average(y, weights=weights),
    )

    assert np.allclose(
        unweighted_predictions,
        y.mean(),
    )

    assert not np.allclose(
        weighted_predictions,
        unweighted_predictions,
    )


# Verify that custom model parameters are applied.
def test_custom_model_parameters(training_data):

    X, y, _ = training_data

    model, _ = train_model(
        "ridge",
        X,
        y,
        historical_windows=(4,),
        model_params={"alpha": 2.5},
    )

    assert model.named_steps["regressor"].alpha == 2.5


# Verify that training does not modify input data.
def test_training_inputs_unchanged(training_data):

    X, y, weights = training_data

    original_X = X.copy(deep=True)
    original_y = y.copy(deep=True)
    original_weights = weights.copy(deep=True)

    train_model(
        "linear_regression",
        X,
        y,
        sample_weights=weights,
        historical_windows=(4,),
    )

    pd.testing.assert_frame_equal(X, original_X)
    pd.testing.assert_series_equal(y, original_y)
    pd.testing.assert_series_equal(
        weights,
        original_weights,
    )


# Verify that invalid feature input types are rejected.
@pytest.mark.parametrize("value", [[], {}, None])
def test_invalid_feature_type(training_data, value):

    _, y, _ = training_data

    with pytest.raises(ValueError, match="DataFrame"):
        validate_training_inputs(value, y)


# Verify that invalid target input types are rejected.
@pytest.mark.parametrize("value", [[], {}, None])
def test_invalid_target_type(training_data, value):

    X, _, _ = training_data

    with pytest.raises(ValueError, match="Series"):
        validate_training_inputs(X, value)


# Verify that empty training datasets are rejected.
def test_empty_training_data(training_data):

    X, y, _ = training_data

    with pytest.raises(ValueError, match="empty"):
        validate_training_inputs(
            X.iloc[:0],
            y.iloc[:0],
        )


# Verify that inconsistent training lengths are rejected.
def test_training_length_mismatch(training_data):

    X, y, _ = training_data

    with pytest.raises(ValueError, match="same length"):
        validate_training_inputs(X, y.iloc[:-1])


# Verify that inconsistent training indices are rejected.
def test_training_index_mismatch(training_data):

    X, y, _ = training_data

    y.index = y.index + 1

    with pytest.raises(ValueError, match="indices"):
        validate_training_inputs(X, y)


# Verify that non-numeric targets are rejected.
def test_non_numeric_target(training_data):

    X, y, _ = training_data

    with pytest.raises(ValueError, match="numeric"):
        validate_training_inputs(X, y.astype(str))


# Verify that invalid CTR target values are rejected.
@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, np.nan, np.inf, -np.inf],
)
def test_invalid_target_values(training_data, value):

    X, y, _ = training_data

    y.iloc[0] = value

    with pytest.raises(ValueError, match="between 0 and 1"):
        validate_training_inputs(X, y)


# Verify that invalid weight input types are rejected.
@pytest.mark.parametrize("value", [[], {}, 123])
def test_invalid_weight_type(training_data, value):

    X, y, _ = training_data

    with pytest.raises(ValueError, match="Series"):
        validate_training_inputs(X, y, value)


# Verify that inconsistent weight lengths are rejected.
def test_weight_length_mismatch(training_data):

    X, y, weights = training_data

    with pytest.raises(ValueError, match="length"):
        validate_training_inputs(
            X,
            y,
            weights.iloc[:-1],
        )


# Verify that inconsistent weight indices are rejected.
def test_weight_index_mismatch(training_data):

    X, y, weights = training_data

    weights.index = weights.index + 1

    with pytest.raises(ValueError, match="indices"):
        validate_training_inputs(X, y, weights)


# Verify that non-numeric weights are rejected.
def test_non_numeric_weights(training_data):

    X, y, weights = training_data

    with pytest.raises(ValueError, match="numeric"):
        validate_training_inputs(
            X,
            y,
            weights.astype(str),
        )


# Verify that invalid sample weight values are rejected.
@pytest.mark.parametrize(
    "value",
    [0, -1, np.nan, np.inf, -np.inf],
)
def test_invalid_weight_values(training_data, value):

    X, y, weights = training_data

    weights.iloc[0] = value

    with pytest.raises(ValueError, match="finite positive"):
        validate_training_inputs(X, y, weights)
