
from pathlib import Path
import tomllib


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
