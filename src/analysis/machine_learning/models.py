
from sklearn.ensemble import (
    RandomForestRegressor,
    HistGradientBoostingRegressor,
)

from sklearn.linear_model import (
    LinearRegression,
    Ridge,
)

from sklearn.pipeline import Pipeline

from config.settings import (
    ML_HISTORICAL_WINDOWS,
    ML_RANDOM_STATE,
    ML_MODEL_PARAMETERS,
    validate_random_state,
    validate_model_parameters,
)

from src.analysis.machine_learning.preprocessing import (
    create_preprocessor,
)


# Register regression estimators and preprocessing requirements.
MODEL_REGISTRY = {
    "linear_regression": {
        "estimator": LinearRegression,
        "scale_numeric": False,
        "supports_random_state": False,
    },
    "ridge": {
        "estimator": Ridge,
        "scale_numeric": True,
        "supports_random_state": True,
    },
    "random_forest": {
        "estimator": RandomForestRegressor,
        "scale_numeric": False,
        "supports_random_state": True,
    },
    "hist_gradient_boosting": {
        "estimator": HistGradientBoostingRegressor,
        "scale_numeric": False,
        "supports_random_state": True,
    },
}


# Define the supported regression models.
SUPPORTED_MODELS = tuple(MODEL_REGISTRY)


# Return the names of all supported regression models.
def get_available_models() -> tuple[str, ...]:

    return SUPPORTED_MODELS


# Create a regression model and its preprocessing pipeline.
def create_model(
    model_name: str,
    historical_windows: tuple[int, ...] = ML_HISTORICAL_WINDOWS,
    random_state: int = ML_RANDOM_STATE,
    model_params: dict | None = None,
) -> Pipeline:

    # Validate the requested model name.
    if model_name not in MODEL_REGISTRY:
        raise ValueError(
            f"Unsupported model: {model_name}. "
            f"Available models: {SUPPORTED_MODELS}"
        )

    # Validate the random seed.
    random_state = validate_random_state(
        random_state,
        "random_state",
    )

    # Load the model definition.
    model_definition = MODEL_REGISTRY[model_name]

    # Copy the configured default hyperparameters.
    parameters = ML_MODEL_PARAMETERS[model_name].copy()

    # Apply optional experiment-specific hyperparameters.
    if model_params is not None:

        if not isinstance(model_params, dict):
            raise ValueError(
                "model_params must be a dictionary."
            )

        parameters.update(model_params)

    # Validate the final hyperparameter configuration.
    parameters = validate_model_parameters(
        model_name,
        parameters,
    )

    # Apply the random seed to compatible estimators.
    if model_definition["supports_random_state"]:
        parameters["random_state"] = random_state

    # Create the selected regression estimator.
    estimator = model_definition["estimator"](
        **parameters
    )

    # Create model-specific preprocessing.
    preprocessor = create_preprocessor(
        historical_windows=historical_windows,
        scale_numeric=model_definition["scale_numeric"],
    )

    # Combine preprocessing and regression into one pipeline.
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", estimator),
        ]
    )

    return pipeline
