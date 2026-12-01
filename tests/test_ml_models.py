
import pytest

from sklearn.ensemble import (
    RandomForestRegressor,
    HistGradientBoostingRegressor,
)

from sklearn.linear_model import (
    LinearRegression,
    Ridge,
)

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler

from config.settings import (
    ML_MODEL_PARAMETERS,
    ML_RANDOM_STATE,
)

from src.analysis.machine_learning.models import (
    get_available_models,
    create_model,
)


# Verify that all supported regression models are available.
def test_available_models():

    assert get_available_models() == (
        "linear_regression",
        "ridge",
        "random_forest",
        "hist_gradient_boosting",
    )


# Verify that each model returns the correct regression estimator.
@pytest.mark.parametrize(
    "model_name, estimator_class",
    [
        ("linear_regression", LinearRegression),
        ("ridge", Ridge),
        ("random_forest", RandomForestRegressor),
        ("hist_gradient_boosting", HistGradientBoostingRegressor),
    ],
)
def test_estimator_type(model_name, estimator_class):

    model = create_model(model_name)

    assert isinstance(
        model.named_steps["regressor"],
        estimator_class,
    )


# Verify that every model includes a preprocessing pipeline.
@pytest.mark.parametrize(
    "model_name",
    get_available_models(),
)
def test_model_pipeline(model_name):

    model = create_model(model_name)

    assert isinstance(model, Pipeline)

    assert list(model.named_steps) == [
        "preprocessor",
        "regressor",
    ]

    assert isinstance(
        model.named_steps["preprocessor"],
        ColumnTransformer,
    )


# Verify that configured default hyperparameters are applied.
@pytest.mark.parametrize(
    "model_name",
    get_available_models(),
)
def test_default_model_parameters(model_name):

    model = create_model(model_name)

    estimator = model.named_steps["regressor"]

    actual_parameters = estimator.get_params()

    for name, value in ML_MODEL_PARAMETERS[model_name].items():

        assert actual_parameters[name] == value


# Verify that custom hyperparameters override configured defaults.
def test_custom_model_parameters():

    model = create_model(
        "random_forest",
        model_params={
            "n_estimators": 200,
            "max_depth": 20,
        },
    )

    estimator = model.named_steps["regressor"]

    assert estimator.n_estimators == 200
    assert estimator.max_depth == 20

    assert estimator.min_samples_leaf == (
        ML_MODEL_PARAMETERS["random_forest"]["min_samples_leaf"]
    )


# Verify that custom parameters do not modify global configuration.
def test_default_parameters_unchanged():

    original = ML_MODEL_PARAMETERS["random_forest"].copy()

    create_model(
        "random_forest",
        model_params={
            "n_estimators": 200,
            "max_depth": 20,
        },
    )

    assert ML_MODEL_PARAMETERS["random_forest"] == original


# Verify that custom parameter dictionaries remain unchanged.
def test_custom_parameters_unchanged():

    parameters = {
        "n_estimators": 200,
        "max_depth": 20,
    }

    original = parameters.copy()

    create_model(
        "random_forest",
        model_params=parameters,
    )

    assert parameters == original


# Verify that separately created models are independent.
def test_independent_models():

    first = create_model("random_forest")
    second = create_model("random_forest")

    assert first is not second

    assert (
        first.named_steps["regressor"]
        is not second.named_steps["regressor"]
    )

    assert (
        first.named_steps["preprocessor"]
        is not second.named_steps["preprocessor"]
    )

    first.named_steps["regressor"].set_params(
        n_estimators=999
    )

    assert second.named_steps["regressor"].n_estimators == (
        ML_MODEL_PARAMETERS["random_forest"]["n_estimators"]
    )


# Verify that the configured random seed is applied.
@pytest.mark.parametrize(
    "model_name",
    [
        "ridge",
        "random_forest",
        "hist_gradient_boosting",
    ],
)
def test_default_random_state(model_name):

    model = create_model(model_name)

    assert model.named_steps["regressor"].random_state == (
        ML_RANDOM_STATE
    )


# Verify that a custom random seed is supported.
@pytest.mark.parametrize(
    "model_name",
    [
        "ridge",
        "random_forest",
        "hist_gradient_boosting",
    ],
)
def test_custom_random_state(model_name):

    model = create_model(
        model_name,
        random_state=123,
    )

    assert model.named_steps["regressor"].random_state == 123


# Verify that Linear Regression does not receive a random seed.
def test_linear_regression_random_state():

    model = create_model("linear_regression")

    parameters = model.named_steps["regressor"].get_params()

    assert "random_state" not in parameters


# Verify that numerical scaling is enabled for Ridge.
def test_ridge_scaling():

    model = create_model("ridge")

    preprocessor = model.named_steps["preprocessor"]

    transformers = {
        name: transformer
        for name, transformer, columns
        in preprocessor.transformers
    }

    assert isinstance(
        transformers["numeric"],
        StandardScaler,
    )

    assert isinstance(
        transformers["historical"].named_steps["scaler"],
        StandardScaler,
    )


# Verify that other models do not use numerical scaling.
@pytest.mark.parametrize(
    "model_name",
    [
        "linear_regression",
        "random_forest",
        "hist_gradient_boosting",
    ],
)
def test_scaling_disabled(model_name):

    model = create_model(model_name)

    preprocessor = model.named_steps["preprocessor"]

    transformers = {
        name: transformer
        for name, transformer, columns
        in preprocessor.transformers
    }

    assert transformers["numeric"] == "passthrough"

    assert "scaler" not in (
        transformers["historical"].named_steps
    )


# Verify that custom historical windows are supported.
def test_custom_historical_windows():

    model = create_model(
        "ridge",
        historical_windows=(4, 12),
    )

    preprocessor = model.named_steps["preprocessor"]

    feature_columns = [
        column
        for _, _, columns in preprocessor.transformers
        for column in columns
    ]

    assert len(feature_columns) == 14

    assert "day_of_week" in feature_columns
    assert "historical_ctr_4d" in feature_columns
    assert "historical_ctr_12d" in feature_columns
    assert "historical_ctr_52d" not in feature_columns


# Verify that automatic random validation splitting is disabled.
def test_early_stopping_disabled():

    model = create_model("hist_gradient_boosting")

    assert model.named_steps["regressor"].early_stopping is False


# Verify that unsupported models are rejected.
@pytest.mark.parametrize(
    "model_name",
    ["unknown", "", None],
)
def test_unsupported_model(model_name):

    with pytest.raises(ValueError, match="Unsupported model"):
        create_model(model_name)


# Verify that invalid random seeds are rejected.
@pytest.mark.parametrize(
    "random_state",
    [-1, 2**32, True, 1.5, "42"],
)
def test_invalid_random_state(random_state):

    with pytest.raises(ValueError):
        create_model(
            "random_forest",
            random_state=random_state,
        )


# Verify that invalid parameter containers are rejected.
@pytest.mark.parametrize(
    "parameters",
    [[], "invalid", 123, True],
)
def test_invalid_parameter_container(parameters):

    with pytest.raises(ValueError):
        create_model(
            "random_forest",
            model_params=parameters,
        )


# Verify that unknown hyperparameters are rejected.
def test_unknown_hyperparameter():

    with pytest.raises(ValueError, match="Unknown parameters"):
        create_model(
            "random_forest",
            model_params={
                "unknown_parameter": 100,
            },
        )


# Verify that invalid hyperparameter values are rejected.
@pytest.mark.parametrize(
    "model_name, parameters",
    [
        ("linear_regression", {"fit_intercept": 1}),
        ("ridge", {"alpha": -1}),
        ("ridge", {"alpha": float("nan")}),
        ("random_forest", {"n_estimators": 0}),
        ("random_forest", {"max_depth": -1}),
        ("random_forest", {"min_samples_leaf": 0}),
        ("random_forest", {"n_jobs": 0}),
        ("hist_gradient_boosting", {"max_iter": 0}),
        ("hist_gradient_boosting", {"learning_rate": 0}),
        ("hist_gradient_boosting", {"max_leaf_nodes": 1}),
        ("hist_gradient_boosting", {"min_samples_leaf": 0}),
        ("hist_gradient_boosting", {"early_stopping": True}),
    ],
)
def test_invalid_hyperparameters(model_name, parameters):

    with pytest.raises(ValueError):
        create_model(
            model_name,
            model_params=parameters,
        )
