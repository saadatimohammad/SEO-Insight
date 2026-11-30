
from copy import deepcopy

import pytest

from config.settings import (
    ML_EXPERIMENT_CONFIG,
    ML_EXPERIMENT_MODELS,
    ML_EXPERIMENT_WEIGHTING_OPTIONS,
    ML_EXPERIMENT_SCENARIOS,
    ML_EXPERIMENT_RANKING_METRIC,
    ML_EXPERIMENT_RANKING_ASCENDING,
    ML_RANKING_METRIC_DIRECTIONS,
    validate_experiment_models,
    validate_weighting_options,
    validate_ranking_metric,
    validate_experiment_scenario,
    validate_experiment_scenarios,
    validate_experiment_config,
)


# Create a valid experiment scenario.
@pytest.fixture
def valid_scenario():

    return {
        "default_min_impressions": 5,
        "min_impressions_by_page_type": {
            "article": 20,
            "category": 5,
            "product": 1,
            "other": 5,
        },
    }


# Create a valid experiment configuration.
@pytest.fixture
def valid_config(valid_scenario):

    return {
        "models": [
            "linear_regression",
            "ridge",
            "random_forest",
            "hist_gradient_boosting",
        ],
        "weighting_options": [False, True],
        "ranking_metric": "weighted_mae",
        "scenarios": {
            "A": {
                "default_min_impressions": 1,
                "min_impressions_by_page_type": {},
            },
            "B": deepcopy(valid_scenario),
            "C": {
                "default_min_impressions": 100,
                "min_impressions_by_page_type": {
                    "article": 100,
                    "category": 50,
                    "product": 10,
                    "other": 50,
                },
            },
        },
    }


# ============================================================
# 1. EXPERIMENT MODEL VALIDATION
# ============================================================


# Verify validation of all supported models.
def test_valid_experiment_models(valid_config):

    result = validate_experiment_models(
        valid_config["models"]
    )

    assert result == tuple(valid_config["models"])


# Verify that a subset of models is supported.
def test_experiment_model_subset():

    result = validate_experiment_models(
        ["ridge", "random_forest"]
    )

    assert result == ("ridge", "random_forest")


# Verify that tuple inputs are supported.
def test_experiment_models_tuple():

    result = validate_experiment_models(
        ("ridge",)
    )

    assert result == ("ridge",)


# Verify that invalid model collections are rejected.
@pytest.mark.parametrize(
    "value",
    [
        [],
        (),
        None,
        "ridge",
        {},
        123,
    ],
)
def test_invalid_model_collections(value):

    with pytest.raises(ValueError):
        validate_experiment_models(value)


# Verify that unsupported model names are rejected.
@pytest.mark.parametrize(
    "model_name",
    [
        "unknown_model",
        "Ridge",
        "",
        " ridge ",
    ],
)
def test_unsupported_experiment_models(model_name):

    with pytest.raises(
        ValueError,
        match="Unsupported experiment model",
    ):
        validate_experiment_models([model_name])


# Verify that non-string model names are rejected.
@pytest.mark.parametrize(
    "value",
    [None, 123, True, [], {}],
)
def test_invalid_model_name_types(value):

    with pytest.raises(
        ValueError,
        match="strings",
    ):
        validate_experiment_models([value])


# Verify that duplicate model names are rejected.
def test_duplicate_experiment_models():

    with pytest.raises(
        ValueError,
        match="unique",
    ):
        validate_experiment_models(
            ["ridge", "ridge"]
        )


# ============================================================
# 2. WEIGHTING OPTION VALIDATION
# ============================================================


# Verify supported weighting combinations.
@pytest.mark.parametrize(
    "value, expected",
    [
        ([False, True], (False, True)),
        ([True, False], (True, False)),
        ([False], (False,)),
        ([True], (True,)),
        ((False, True), (False, True)),
    ],
)
def test_valid_weighting_options(value, expected):

    assert validate_weighting_options(value) == expected


# Verify that invalid weighting collections are rejected.
@pytest.mark.parametrize(
    "value",
    [[], (), None, True, "false", {}],
)
def test_invalid_weighting_collections(value):

    with pytest.raises(ValueError):
        validate_weighting_options(value)


# Verify that weighting options must contain actual booleans.
@pytest.mark.parametrize(
    "value",
    [0, 1, "true", "false", None, 1.0],
)
def test_invalid_weighting_values(value):

    with pytest.raises(
        ValueError,
        match="boolean",
    ):
        validate_weighting_options([value])


# Verify that duplicate weighting options are rejected.
@pytest.mark.parametrize(
    "value",
    [
        [True, True],
        [False, False],
        [False, True, False],
    ],
)
def test_duplicate_weighting_options(value):

    with pytest.raises(
        ValueError,
        match="unique",
    ):
        validate_weighting_options(value)


# ============================================================
# 3. RANKING METRIC VALIDATION
# ============================================================


# Verify all supported ranking metrics.
@pytest.mark.parametrize(
    "metric",
    [
        "mae",
        "rmse",
        "r2",
        "weighted_mae",
        "weighted_rmse",
    ],
)
def test_valid_ranking_metrics(metric):

    assert validate_ranking_metric(metric) == metric


# Verify that unsupported ranking metrics are rejected.
@pytest.mark.parametrize(
    "value",
    [
        "accuracy",
        "precision",
        "weighted_bias",
        "MAE",
        "",
        None,
        123,
        [],
        {},
    ],
)
def test_invalid_ranking_metrics(value):

    with pytest.raises(
        ValueError,
        match="Unsupported experiment ranking metric",
    ):
        validate_ranking_metric(value)


# Verify the ranking direction of every supported metric.
@pytest.mark.parametrize(
    "metric, expected",
    [
        ("mae", "ascending"),
        ("rmse", "ascending"),
        ("r2", "descending"),
        ("weighted_mae", "ascending"),
        ("weighted_rmse", "ascending"),
    ],
)
def test_ranking_metric_directions(metric, expected):

    assert ML_RANKING_METRIC_DIRECTIONS[
        metric
    ] == expected


# ============================================================
# 4. INDIVIDUAL SCENARIO VALIDATION
# ============================================================


# Verify a valid experiment scenario.
def test_valid_experiment_scenario(valid_scenario):

    result = validate_experiment_scenario(
        "B",
        valid_scenario,
    )

    assert result == valid_scenario


# Verify that empty page-type thresholds are supported.
def test_empty_page_type_thresholds():

    scenario = {
        "default_min_impressions": 1,
        "min_impressions_by_page_type": {},
    }

    result = validate_experiment_scenario(
        "A",
        scenario,
    )

    assert result == scenario


# Verify that custom scenario names are supported.
@pytest.mark.parametrize(
    "name",
    ["D", "baseline", "strict_thresholds"],
)
def test_custom_scenario_names(
    valid_scenario,
    name,
):

    result = validate_experiment_scenario(
        name,
        valid_scenario,
    )

    assert result == valid_scenario


# Verify that invalid scenario names are rejected.
@pytest.mark.parametrize(
    "name",
    ["", "   ", " A", "A ", None, 123, True],
)
def test_invalid_scenario_names(
    valid_scenario,
    name,
):

    with pytest.raises(
        ValueError,
        match="scenario names",
    ):
        validate_experiment_scenario(
            name,
            valid_scenario,
        )


# Verify that invalid scenario structures are rejected.
@pytest.mark.parametrize(
    "value",
    [None, [], "scenario", 123, True],
)
def test_invalid_scenario_structure(value):

    with pytest.raises(
        ValueError,
        match="dictionary",
    ):
        validate_experiment_scenario("A", value)


# Verify that missing scenario keys are rejected.
@pytest.mark.parametrize(
    "key",
    [
        "default_min_impressions",
        "min_impressions_by_page_type",
    ],
)
def test_missing_scenario_keys(
    valid_scenario,
    key,
):

    del valid_scenario[key]

    with pytest.raises(
        ValueError,
        match="Missing configuration keys",
    ):
        validate_experiment_scenario(
            "A",
            valid_scenario,
        )


# Verify that unknown scenario keys are rejected.
def test_unknown_scenario_keys(valid_scenario):

    valid_scenario["unknown_key"] = 100

    with pytest.raises(
        ValueError,
        match="Unknown configuration keys",
    ):
        validate_experiment_scenario(
            "A",
            valid_scenario,
        )


# Verify that invalid default impression thresholds are rejected.
@pytest.mark.parametrize(
    "value",
    [0, -1, 1.5, "10", True, None],
)
def test_invalid_default_thresholds(
    valid_scenario,
    value,
):

    valid_scenario["default_min_impressions"] = value

    with pytest.raises(
        ValueError,
        match="positive integer",
    ):
        validate_experiment_scenario(
            "A",
            valid_scenario,
        )


# Verify that invalid page-type threshold values are rejected.
@pytest.mark.parametrize(
    "value",
    [0, -1, 1.5, "10", True, None],
)
def test_invalid_page_type_thresholds(
    valid_scenario,
    value,
):

    valid_scenario[
        "min_impressions_by_page_type"
    ]["article"] = value

    with pytest.raises(
        ValueError,
        match="positive integer",
    ):
        validate_experiment_scenario(
            "A",
            valid_scenario,
        )


# Verify that invalid page type names are rejected.
@pytest.mark.parametrize(
    "page_type",
    ["", "   ", None, 123],
)
def test_invalid_scenario_page_types(
    valid_scenario,
    page_type,
):

    valid_scenario[
        "min_impressions_by_page_type"
    ][page_type] = 10

    with pytest.raises(
        ValueError,
        match="invalid page type",
    ):
        validate_experiment_scenario(
            "A",
            valid_scenario,
        )


# Verify that page-type thresholds must be a dictionary.
@pytest.mark.parametrize(
    "value",
    [None, [], 123, "article"],
)
def test_invalid_threshold_structure(
    valid_scenario,
    value,
):

    valid_scenario[
        "min_impressions_by_page_type"
    ] = value

    with pytest.raises(
        ValueError,
        match="dictionary",
    ):
        validate_experiment_scenario(
            "A",
            valid_scenario,
        )


# Verify that scenario validation does not modify input data.
def test_scenario_input_unchanged(valid_scenario):

    original = deepcopy(valid_scenario)

    result = validate_experiment_scenario(
        "B",
        valid_scenario,
    )

    assert valid_scenario == original
    assert result is not valid_scenario

    assert result[
        "min_impressions_by_page_type"
    ] is not valid_scenario[
        "min_impressions_by_page_type"
    ]


# ============================================================
# 5. SCENARIO COLLECTION VALIDATION
# ============================================================


# Verify validation of multiple experiment scenarios.
def test_valid_experiment_scenarios(valid_config):

    scenarios = valid_config["scenarios"]

    result = validate_experiment_scenarios(
        scenarios
    )

    assert result == scenarios

    assert tuple(result) == ("A", "B", "C")


# Verify that a single scenario is supported.
def test_single_experiment_scenario(valid_scenario):

    result = validate_experiment_scenarios({
        "B": valid_scenario,
    })

    assert tuple(result) == ("B",)


# Verify that invalid scenario collections are rejected.
@pytest.mark.parametrize(
    "value",
    [{}, [], None, "A", 123],
)
def test_invalid_scenario_collections(value):

    with pytest.raises(
        ValueError,
        match="non-empty dictionary",
    ):
        validate_experiment_scenarios(value)


# Verify that one invalid scenario invalidates the collection.
def test_invalid_scenario_in_collection(valid_config):

    scenarios = valid_config["scenarios"]

    scenarios["B"]["default_min_impressions"] = 0

    with pytest.raises(
        ValueError,
        match="positive integer",
    ):
        validate_experiment_scenarios(scenarios)


# ============================================================
# 6. COMPLETE EXPERIMENT CONFIGURATION
# ============================================================


# Verify validation of the complete experiment configuration.
def test_valid_experiment_config(valid_config):

    result = validate_experiment_config(
        valid_config
    )

    assert result["models"] == tuple(
        valid_config["models"]
    )

    assert result["weighting_options"] == (
        False,
        True,
    )

    assert result["ranking_metric"] == (
        "weighted_mae"
    )

    assert result["scenarios"] == (
        valid_config["scenarios"]
    )


# Verify that the complete configuration produces 24 experiments.
def test_experiment_combination_count(valid_config):

    result = validate_experiment_config(
        valid_config
    )

    count = (
        len(result["models"])
        * len(result["weighting_options"])
        * len(result["scenarios"])
    )

    assert count == 24


# Verify that invalid configuration structures are rejected.
@pytest.mark.parametrize(
    "value",
    [None, [], "experiments", 123, True],
)
def test_invalid_experiment_config_structure(value):

    with pytest.raises(
        ValueError,
        match="dictionary",
    ):
        validate_experiment_config(value)


# Verify that missing configuration keys are rejected.
@pytest.mark.parametrize(
    "key",
    [
        "models",
        "weighting_options",
        "ranking_metric",
        "scenarios",
    ],
)
def test_missing_experiment_config_keys(
    valid_config,
    key,
):

    del valid_config[key]

    with pytest.raises(
        ValueError,
        match="Missing experiment configuration keys",
    ):
        validate_experiment_config(valid_config)


# Verify that unknown configuration keys are rejected.
def test_unknown_experiment_config_keys(valid_config):

    valid_config["unknown_key"] = True

    with pytest.raises(
        ValueError,
        match="Unknown experiment configuration keys",
    ):
        validate_experiment_config(valid_config)


# Verify that nested invalid configurations are rejected.
@pytest.mark.parametrize(
    "key, value",
    [
        ("models", ["unknown_model"]),
        ("weighting_options", [1]),
        ("ranking_metric", "accuracy"),
        ("scenarios", {}),
    ],
)
def test_invalid_nested_experiment_config(
    valid_config,
    key,
    value,
):

    valid_config[key] = value

    with pytest.raises(ValueError):
        validate_experiment_config(valid_config)


# Verify that complete configuration validation preserves inputs.
def test_experiment_config_input_unchanged(valid_config):

    original = deepcopy(valid_config)

    result = validate_experiment_config(
        valid_config
    )

    assert valid_config == original
    assert result is not valid_config

    assert result["scenarios"] is not (
        valid_config["scenarios"]
    )

    result["scenarios"]["B"][
        "default_min_impressions"
    ] = 999

    assert valid_config == original


# ============================================================
# 7. CONFIGURATION INTEGRATION
# ============================================================


# Verify that loaded experiment settings match validated values.
def test_loaded_experiment_settings():

    assert ML_EXPERIMENT_MODELS == (
        ML_EXPERIMENT_CONFIG["models"]
    )

    assert ML_EXPERIMENT_WEIGHTING_OPTIONS == (
        ML_EXPERIMENT_CONFIG["weighting_options"]
    )

    assert ML_EXPERIMENT_SCENARIOS == (
        ML_EXPERIMENT_CONFIG["scenarios"]
    )

    assert ML_EXPERIMENT_RANKING_METRIC == (
        ML_EXPERIMENT_CONFIG["ranking_metric"]
    )


# Verify that the loaded configuration is valid.
def test_loaded_config_validation():

    result = validate_experiment_config(
        ML_EXPERIMENT_CONFIG
    )

    assert result == ML_EXPERIMENT_CONFIG


# Verify the ranking direction of the configured metric.
def test_loaded_ranking_direction():

    expected = (
        ML_RANKING_METRIC_DIRECTIONS[
            ML_EXPERIMENT_RANKING_METRIC
        ] == "ascending"
    )

    assert ML_EXPERIMENT_RANKING_ASCENDING is expected
