
from copy import deepcopy

import pytest

from config.settings import (
    ML_MODEL_PARAMETERS,
    validate_positive_number,
    validate_non_negative_number,
    validate_n_jobs,
    validate_max_leaf_nodes,
    validate_early_stopping,
    validate_model_parameters,
    validate_model_configurations,
)


# Verify valid positive numeric values.
@pytest.mark.parametrize("value", [1, 0.1, 100])
def test_valid_positive_number(value):

    assert validate_positive_number(value, "test") == float(value)


# Verify that invalid positive numeric values are rejected.
@pytest.mark.parametrize(
    "value",
    [0, -1, True, "1", None, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_positive_number(value):

    with pytest.raises(ValueError):
        validate_positive_number(value, "test")


# Verify valid non-negative numeric values.
@pytest.mark.parametrize("value", [0, 1, 0.1])
def test_valid_non_negative_number(value):

    assert validate_non_negative_number(value, "test") == float(value)


# Verify that invalid non-negative numeric values are rejected.
@pytest.mark.parametrize(
    "value",
    [-1, True, "1", None, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_non_negative_number(value):

    with pytest.raises(ValueError):
        validate_non_negative_number(value, "test")


# Verify valid parallel processing configurations.
@pytest.mark.parametrize("value", [-2, -1, 1, 4])
def test_valid_n_jobs(value):

    assert validate_n_jobs(value, "test") == value


# Verify that invalid parallel processing configurations are rejected.
@pytest.mark.parametrize("value", [0, True, 1.5, "4", None])
def test_invalid_n_jobs(value):

    with pytest.raises(ValueError):
        validate_n_jobs(value, "test")


# Verify valid maximum leaf node configurations.
@pytest.mark.parametrize("value", [2, 31, 100])
def test_valid_max_leaf_nodes(value):

    assert validate_max_leaf_nodes(value, "test") == value


# Verify that invalid maximum leaf node configurations are rejected.
@pytest.mark.parametrize("value", [0, 1, -1, True, 2.5, None])
def test_invalid_max_leaf_nodes(value):

    with pytest.raises(ValueError):
        validate_max_leaf_nodes(value, "test")


# Verify that disabling automatic early stopping is accepted.
def test_valid_early_stopping():

    assert validate_early_stopping(False, "test") is False


# Verify that invalid early stopping configurations are rejected.
@pytest.mark.parametrize("value", [True, 0, 1, "false", None])
def test_invalid_early_stopping(value):

    with pytest.raises(ValueError):
        validate_early_stopping(value, "test")


# Verify that all configured model parameters are valid.
@pytest.mark.parametrize(
    "model_name",
    tuple(ML_MODEL_PARAMETERS),
)
def test_valid_model_parameters(model_name):

    parameters = ML_MODEL_PARAMETERS[model_name]

    assert validate_model_parameters(
        model_name,
        parameters,
    ) == parameters


# Verify that unsupported model names are rejected.
def test_unknown_model():

    with pytest.raises(ValueError, match="Unsupported model"):
        validate_model_parameters("unknown", {})


# Verify that invalid parameter containers are rejected.
@pytest.mark.parametrize("parameters", [[], None, "invalid", 123])
def test_invalid_model_parameter_container(parameters):

    with pytest.raises(ValueError, match="must be a dictionary"):
        validate_model_parameters("ridge", parameters)


# Verify that missing required model parameters are rejected.
def test_missing_model_parameter():

    parameters = ML_MODEL_PARAMETERS["ridge"].copy()

    del parameters["alpha"]

    with pytest.raises(ValueError, match="Missing parameters"):
        validate_model_parameters("ridge", parameters)


# Verify that unknown model parameters are rejected.
def test_unknown_model_parameter():

    parameters = ML_MODEL_PARAMETERS["ridge"].copy()

    parameters["unknown_parameter"] = 100

    with pytest.raises(ValueError, match="Unknown parameters"):
        validate_model_parameters("ridge", parameters)


# Verify that parameter validation does not modify the input.
def test_model_parameters_unchanged():

    parameters = ML_MODEL_PARAMETERS["ridge"].copy()

    original = parameters.copy()

    validated = validate_model_parameters(
        "ridge",
        parameters,
    )

    assert parameters == original
    assert validated is not parameters


# Verify that the complete model configuration is valid.
def test_valid_model_configurations():

    validated = validate_model_configurations(
        ML_MODEL_PARAMETERS
    )

    assert validated == ML_MODEL_PARAMETERS


# Verify that invalid model configuration containers are rejected.
@pytest.mark.parametrize("value", [[], None, "invalid", 123])
def test_invalid_model_configuration_container(value):

    with pytest.raises(ValueError, match="must be a dictionary"):
        validate_model_configurations(value)


# Verify that missing model configurations are rejected.
def test_missing_model_configuration():

    configurations = deepcopy(ML_MODEL_PARAMETERS)

    del configurations["ridge"]

    with pytest.raises(
        ValueError,
        match="Missing model configurations",
    ):
        validate_model_configurations(configurations)


# Verify that unknown model configurations are rejected.
def test_unknown_model_configuration():

    configurations = deepcopy(ML_MODEL_PARAMETERS)

    configurations["unknown_model"] = {}

    with pytest.raises(
        ValueError,
        match="Unknown model configurations",
    ):
        validate_model_configurations(configurations)


# Verify that invalid nested hyperparameters are rejected.
def test_invalid_nested_model_parameter():

    configurations = deepcopy(ML_MODEL_PARAMETERS)

    configurations["random_forest"]["n_estimators"] = 0

    with pytest.raises(ValueError, match="n_estimators"):
        validate_model_configurations(configurations)


# Verify that configuration validation does not modify the input.
def test_model_configurations_unchanged():

    configurations = deepcopy(ML_MODEL_PARAMETERS)

    original = deepcopy(configurations)

    validated = validate_model_configurations(configurations)

    assert configurations == original
    assert validated is not configurations

    for model_name in configurations:

        assert validated[model_name] is not configurations[model_name]
