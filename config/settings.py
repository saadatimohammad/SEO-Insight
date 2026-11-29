
from pathlib import Path
import tomllib
import math


# ============================================================
# 1. CONSTANTS AND DATASET REGISTRY
# ============================================================

# Define the project root directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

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


# Validate a positive integer configuration value.
def validate_positive_integer(value, name):
    if type(value) is not int or value <= 0:
        raise ValueError(
            f"{name} must be a positive integer."
        )

    return value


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
