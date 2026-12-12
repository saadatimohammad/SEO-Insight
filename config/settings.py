

import tomllib
import math

from config.paths import PROJECT_ROOT


# ============================================================
# 1. CONSTANTS AND DATASET REGISTRY
# ============================================================

# Define the main data directories.
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

# Define the project temporary files directory.
TEMP_DIR = PROJECT_ROOT / "temp"

# Define the Looker Studio raw data directory.
DATA_STUDIO_DIR = RAW_DIR / "data_studio"

# Define the developer configuration file path.
CONFIG_FILE = PROJECT_ROOT / "config" / "config.toml"

# Define the internal chunk size for data processing.
DEFAULT_CHUNK_SIZE = 50_000

# Register supported datasets and their input/output paths.
DATASETS = {
    "site": {
        "raw_dir": DATA_STUDIO_DIR / "site",
        "cleaned_path": PROCESSED_DIR / "site_clean.csv"
    },
    "pages": {
        "raw_dir": DATA_STUDIO_DIR / "pages",
        "cleaned_path": PROCESSED_DIR / "pages_clean.csv"
    },
    "queries": {
        "raw_dir": DATA_STUDIO_DIR / "queries",
        "cleaned_path": PROCESSED_DIR / "queries_clean.csv"
    }
}


# ============================================================
# 2. CONFIGURATION FUNCTIONS
# ============================================================

# Load user configuration from the TOML file.
def load_config():
    if not CONFIG_FILE.is_file():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_FILE}"
        )

    with CONFIG_FILE.open("rb") as file:
        return tomllib.load(file)

# Resolve end-user overrides without modifying developer configuration.
def get_effective_config(user_settings=None, config=None):

    from copy import deepcopy

    if config is None:
        config = load_config()

    effective = deepcopy(config)

    if user_settings is None:
        return effective

    language = user_settings.report_language

    if language is not None:

        effective.setdefault(
            "reporting",
            {},
        )["report_language"] = language

    opportunity_parameters = (
        "minimum_potential_clicks_absolute",
        "minimum_potential_clicks_ratio",
        "minimum_ctr_improvement",
    )

    for name in opportunity_parameters:

        value = getattr(user_settings, name)

        if value is not None:

            effective.setdefault(
                "ctr_opportunities",
                {},
            )[name] = value

    return effective

# Resolve the shared report language with legacy configuration support.
def get_report_language(config=None):

    from src.presentation.localization import (
        DEFAULT_LANGUAGE,
        normalize_language,
        available_languages,
    )

    if config is None:
        config = load_config()

    reporting = config.get("reporting", {})
    legacy = config.get("ctr_opportunities", {})

    language = reporting.get(
        "report_language",
        legacy.get("report_language", DEFAULT_LANGUAGE),
    )

    language = normalize_language(language)

    if language not in available_languages():
        raise ValueError(
            f"Report language is not installed: {language}"
        )

    return language

# Validate a positive integer configuration value.
def validate_positive_integer(value, name):
    if type(value) is not int or value <= 0:
        raise ValueError(
            f"{name} must be a positive integer."
        )

    return value


# Validate a finite positive numeric configuration value.
def validate_positive_number(value, name):

    if (
        type(value) not in (int, float)
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(
            f"{name} must be a finite positive number."
        )

    return float(value)


# Validate a finite non-negative numeric configuration value.
def validate_non_negative_number(value, name):

    if (
        type(value) not in (int, float)
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(
            f"{name} must be a finite non-negative number."
        )

    return float(value)


# Validate a numeric ratio between zero and one.
def validate_ratio(value, name):
    if type(value) not in (int, float) or not 0 <= value <= 1:
        raise ValueError(
            f"{name} must be between 0 and 1."
        )

    return value


# Validate a non-empty collection of unique historical windows.
def validate_historical_windows(value, name):

    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(
            f"{name} must be a non-empty list of positive integers."
        )

    windows = tuple(
        validate_positive_integer(window, name)
        for window in value
    )

    if len(set(windows)) != len(windows):
        raise ValueError(
            f"{name} must contain unique values."
        )

    return windows


# Validate a ratio strictly between zero and one.
def validate_split_ratio(value, name):

    value = validate_ratio(value, name)

    if not 0 < value < 1:
        raise ValueError(
            f"{name} must be greater than 0 and less than 1."
        )

    return float(value)


# Validate chronological split ratios and calculate the test ratio.
def validate_split_ratios(train_ratio, validation_ratio):

    train_ratio = validate_split_ratio(
        train_ratio,
        "machine_learning.train_ratio"
    )

    validation_ratio = validate_split_ratio(
        validation_ratio,
        "machine_learning.validation_ratio"
    )

    total_ratio = train_ratio + validation_ratio

    if total_ratio >= 1.0 or math.isclose(
        total_ratio,
        1.0,
        rel_tol=0.0,
        abs_tol=1e-12
    ):
        raise ValueError(
            "The sum of training and validation ratios "
            "must be less than 1."
        )

    test_ratio = 1.0 - total_ratio

    return train_ratio, validation_ratio, test_ratio


# Validate a random seed supported by scikit-learn.
def validate_random_state(value, name):

    if type(value) is not int or not 0 <= value <= 2**32 - 1:
        raise ValueError(
            f"{name} must be an integer between 0 and 2**32 - 1."
        )

    return value


# Validate a boolean configuration value.
def validate_boolean(value, name):

    if type(value) is not bool:
        raise ValueError(
            f"{name} must be a boolean."
        )

    return value


# Validate page-type-specific impression thresholds.
def validate_page_type_thresholds(value, name):

    if not isinstance(value, dict):
        raise ValueError(
            f"{name} must be a dictionary."
        )

    validated = {}

    for page_type, threshold in value.items():

        if not isinstance(page_type, str) or not page_type.strip():
            raise ValueError(
                f"{name} contains an invalid page type."
            )

        validated[page_type] = validate_positive_integer(
            threshold,
            f"{name}.{page_type}"
        )

    return validated


# Validate the number of parallel processing jobs.
def validate_n_jobs(value, name):

    if type(value) is not int or value == 0:
        raise ValueError(
            f"{name} must be a non-zero integer."
        )

    return value


# Validate the maximum number of leaf nodes.
def validate_max_leaf_nodes(value, name):

    value = validate_positive_integer(value, name)

    if value < 2:
        raise ValueError(
            f"{name} must be at least 2."
        )

    return value


# Validate that automatic random early stopping is disabled.
def validate_early_stopping(value, name):

    value = validate_boolean(value, name)

    if value:
        raise ValueError(
            f"{name} must be false for chronological training."
        )

    return value


# Define the supported hyperparameters and their validators.
ML_MODEL_PARAMETER_VALIDATORS = {
    "linear_regression": {
        "fit_intercept": validate_boolean,
    },
    "ridge": {
        "alpha": validate_non_negative_number,
        "fit_intercept": validate_boolean,
    },
    "random_forest": {
        "n_estimators": validate_positive_integer,
        "max_depth": validate_positive_integer,
        "min_samples_leaf": validate_positive_integer,
        "n_jobs": validate_n_jobs,
    },
    "hist_gradient_boosting": {
        "max_iter": validate_positive_integer,
        "learning_rate": validate_positive_number,
        "max_leaf_nodes": validate_max_leaf_nodes,
        "min_samples_leaf": validate_positive_integer,
        "early_stopping": validate_early_stopping,
    },
}


# Validate the complete hyperparameter configuration for one model.
def validate_model_parameters(model_name, parameters):

    if model_name not in ML_MODEL_PARAMETER_VALIDATORS:
        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    if not isinstance(parameters, dict):
        raise ValueError(
            f"Parameters for {model_name} must be a dictionary."
        )

    validators = ML_MODEL_PARAMETER_VALIDATORS[model_name]

    expected_parameters = set(validators)
    supplied_parameters = set(parameters)

    missing_parameters = (
        expected_parameters - supplied_parameters
    )

    unknown_parameters = (
        supplied_parameters - expected_parameters
    )

    if missing_parameters:
        raise ValueError(
            f"Missing parameters for {model_name}: "
            f"{sorted(missing_parameters)}"
        )

    if unknown_parameters:
        raise ValueError(
            f"Unknown parameters for {model_name}: "
            f"{sorted(unknown_parameters, key=str)}"
        )

    return {
        parameter: validator(
            parameters[parameter],
            f"machine_learning.models.{model_name}.{parameter}"
        )
        for parameter, validator in validators.items()
    }


# Validate the configuration of all supported regression models.
def validate_model_configurations(value):

    if not isinstance(value, dict):
        raise ValueError(
            "machine_learning.models must be a dictionary."
        )

    expected_models = set(ML_MODEL_PARAMETER_VALIDATORS)
    configured_models = set(value)

    missing_models = expected_models - configured_models
    unknown_models = configured_models - expected_models

    if missing_models:
        raise ValueError(
            f"Missing model configurations: {sorted(missing_models)}"
        )

    if unknown_models:
        raise ValueError(
            f"Unknown model configurations: "
            f"{sorted(unknown_models, key=str)}"
        )

    return {
        model_name: validate_model_parameters(
            model_name,
            value[model_name],
        )
        for model_name in ML_MODEL_PARAMETER_VALIDATORS
    }


# Define supported experiment ranking metrics and sort directions.
ML_RANKING_METRIC_DIRECTIONS = {
    "mae": "ascending",
    "rmse": "ascending",
    "r2": "descending",
    "weighted_mae": "ascending",
    "weighted_rmse": "ascending",
}


# Validate the models selected for experimentation.
def validate_experiment_models(value):

    name = "machine_learning.experiments.models"

    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(
            f"{name} must be a non-empty list of model names."
        )

    for model_name in value:

        if not isinstance(model_name, str):
            raise ValueError(
                f"{name} must contain model names as strings."
            )

        if model_name not in ML_MODEL_PARAMETER_VALIDATORS:
            raise ValueError(
                f"Unsupported experiment model: {model_name}"
            )

    if len(set(value)) != len(value):
        raise ValueError(
            f"{name} must contain unique model names."
        )

    return tuple(value)


# Validate the weighting options selected for experimentation.
def validate_weighting_options(value):

    name = "machine_learning.experiments.weighting_options"

    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(
            f"{name} must be a non-empty list of booleans."
        )

    options = tuple(
        validate_boolean(option, name)
        for option in value
    )

    if len(set(options)) != len(options):
        raise ValueError(
            f"{name} must contain unique values."
        )

    return options


# Validate the metric used to rank experiment results.
def validate_ranking_metric(value):

    if (
        not isinstance(value, str)
        or value not in ML_RANKING_METRIC_DIRECTIONS
    ):
        raise ValueError(
            "Unsupported experiment ranking metric: "
            f"{value}. Supported metrics: "
            f"{tuple(ML_RANKING_METRIC_DIRECTIONS)}"
        )

    return value


# Validate the configuration of an individual experiment scenario.
def validate_experiment_scenario(scenario_name, value):

    if (
        not isinstance(scenario_name, str)
        or not scenario_name.strip()
        or scenario_name != scenario_name.strip()
    ):
        raise ValueError(
            "Experiment scenario names must be non-empty "
            "strings without surrounding whitespace."
        )

    name = (
        f"machine_learning.experiments.scenarios."
        f"{scenario_name}"
    )

    if not isinstance(value, dict):
        raise ValueError(
            f"{name} must be a dictionary."
        )

    expected_keys = {
        "default_min_impressions",
        "min_impressions_by_page_type",
    }

    supplied_keys = set(value)

    missing_keys = expected_keys - supplied_keys
    unknown_keys = supplied_keys - expected_keys

    if missing_keys:
        raise ValueError(
            f"Missing configuration keys for {name}: "
            f"{sorted(missing_keys)}"
        )

    if unknown_keys:
        raise ValueError(
            f"Unknown configuration keys for {name}: "
            f"{sorted(unknown_keys, key=str)}"
        )

    return {
        "default_min_impressions": validate_positive_integer(
            value["default_min_impressions"],
            f"{name}.default_min_impressions",
        ),
        "min_impressions_by_page_type": (
            validate_page_type_thresholds(
                value["min_impressions_by_page_type"],
                f"{name}.min_impressions_by_page_type",
            )
        ),
    }


# Validate all configured experiment scenarios.
def validate_experiment_scenarios(value):

    name = "machine_learning.experiments.scenarios"

    if not isinstance(value, dict) or not value:
        raise ValueError(
            f"{name} must be a non-empty dictionary."
        )

    return {
        scenario_name: validate_experiment_scenario(
            scenario_name,
            scenario_config,
        )
        for scenario_name, scenario_config in value.items()
    }


# Validate the complete experiment configuration.
def validate_experiment_config(value):

    name = "machine_learning.experiments"

    if not isinstance(value, dict):
        raise ValueError(
            f"{name} must be a dictionary."
        )

    expected_keys = {
        "models",
        "weighting_options",
        "ranking_metric",
        "scenarios",
    }

    supplied_keys = set(value)

    missing_keys = expected_keys - supplied_keys
    unknown_keys = supplied_keys - expected_keys

    if missing_keys:
        raise ValueError(
            f"Missing experiment configuration keys: "
            f"{sorted(missing_keys)}"
        )

    if unknown_keys:
        raise ValueError(
            f"Unknown experiment configuration keys: "
            f"{sorted(unknown_keys, key=str)}"
        )

    return {
        "models": validate_experiment_models(
            value["models"]
        ),
        "weighting_options": validate_weighting_options(
            value["weighting_options"]
        ),
        "ranking_metric": validate_ranking_metric(
            value["ranking_metric"]
        ),
        "scenarios": validate_experiment_scenarios(
            value["scenarios"]
        ),
    }


# ============================================================
# 3. LOAD AND VALIDATE USER CONFIGURATION
# ============================================================

# Load user configuration.
CONFIG = load_config()

# Extract developer-owned database configuration.
DATABASE_CONFIG = CONFIG["database"]

# Expose database connection settings.
DB_ENGINE = DATABASE_CONFIG["engine"]
DB_HOST = DATABASE_CONFIG["host"]
DB_PORT = validate_positive_integer(
    DATABASE_CONFIG["port"],
    "database.port"
)
DB_NAME = DATABASE_CONFIG["database"]


# ============================================================
# 4. MACHINE LEARNING CONFIGURATION
# ============================================================

# Extract machine learning configuration.
ML_CONFIG = CONFIG["machine_learning"]

# Expose validated historical rolling windows.
ML_HISTORICAL_WINDOWS = validate_historical_windows(
    ML_CONFIG["historical_windows"],
    "machine_learning.historical_windows"
)

# Expose the default minimum weekly impressions.
ML_DEFAULT_MIN_IMPRESSIONS = validate_positive_integer(
    ML_CONFIG["default_min_impressions"],
    "machine_learning.default_min_impressions"
)

# Expose page-type-specific impression thresholds.
ML_MIN_IMPRESSIONS_BY_PAGE_TYPE = validate_page_type_thresholds(
    ML_CONFIG["min_impressions_by_page_type"],
    "machine_learning.min_impressions_by_page_type"
)

# Expose validated chronological dataset split ratios.
(
    ML_TRAIN_RATIO,
    ML_VALIDATION_RATIO,
    ML_TEST_RATIO
) = validate_split_ratios(
    ML_CONFIG["train_ratio"],
    ML_CONFIG["validation_ratio"]
)

# Expose the random seed for reproducible training.
ML_RANDOM_STATE = validate_random_state(
    ML_CONFIG["random_state"],
    "machine_learning.random_state"
)

# Expose the sample weighting configuration.
ML_USE_IMPRESSION_WEIGHTS = validate_boolean(
    ML_CONFIG["use_impression_weights"],
    "machine_learning.use_impression_weights"
)

# Expose validated regression model hyperparameters.
ML_MODEL_PARAMETERS = validate_model_configurations(
    ML_CONFIG["models"]
)


# ============================================================
# 5. MACHINE LEARNING EXPERIMENT CONFIGURATION
# ============================================================

# Load and validate the complete experiment configuration.
ML_EXPERIMENT_CONFIG = validate_experiment_config(
    ML_CONFIG["experiments"]
)

# Expose the selected experiment models.
ML_EXPERIMENT_MODELS = ML_EXPERIMENT_CONFIG["models"]

# Expose the selected weighting options.
ML_EXPERIMENT_WEIGHTING_OPTIONS = (
    ML_EXPERIMENT_CONFIG["weighting_options"]
)

# Expose the configured experiment scenarios.
ML_EXPERIMENT_SCENARIOS = (
    ML_EXPERIMENT_CONFIG["scenarios"]
)

# Expose the experiment ranking metric.
ML_EXPERIMENT_RANKING_METRIC = (
    ML_EXPERIMENT_CONFIG["ranking_metric"]
)

# Expose the ranking direction for the selected metric.
ML_EXPERIMENT_RANKING_ASCENDING = (
    ML_RANKING_METRIC_DIRECTIONS[
        ML_EXPERIMENT_RANKING_METRIC
    ] == "ascending"
)