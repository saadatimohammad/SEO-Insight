
import pandas as pd

from config.settings import DATASETS
from src.data.preparation.loader import load_raw_file


# Standardize column names for consistent comparison.
def normalize_columns(df):
    df = df.copy()

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    if df.columns.duplicated().any():
        raise ValueError(
            "Duplicate column names found after normalization."
        )

    return df


# Find all supported data files in a dataset folder.
def find_dataset_files(dataset_type):
    if dataset_type not in DATASETS:
        raise ValueError(
            f"Unknown dataset type: {dataset_type}"
        )

    folder = DATASETS[dataset_type]["raw_dir"]

    if not folder.is_dir():
        raise FileNotFoundError(
            f"Dataset folder not found: {folder}"
        )

    files = sorted(
        file_path
        for file_path in folder.iterdir()
        if (
            file_path.is_file()
            and file_path.suffix.lower() in (".xlsx", ".csv")
            and not file_path.name.startswith("~$")
        )
    )

    if not files:
        raise ValueError(
            f"No Excel or CSV files found in: {folder}"
        )

    return files


# Load and combine all files belonging to one dataset type.
def combine_dataset_files(dataset_type):
    files = find_dataset_files(dataset_type)

    datasets = []
    expected_columns = None

    for file_path in files:
        try:
            df = load_raw_file(file_path)
            df = normalize_columns(df)

            current_columns = set(df.columns)

            if expected_columns is None:
                expected_columns = current_columns

            elif current_columns != expected_columns:
                missing = sorted(expected_columns - current_columns)
                extra = sorted(current_columns - expected_columns)

                raise ValueError(
                    f"Inconsistent columns. "
                    f"Missing: {missing}, Extra: {extra}"
                )

            datasets.append(df)

        except (ValueError, OSError, ImportError) as error:
            raise ValueError(
                f"Failed to load '{file_path.name}': {error}"
            ) from error

    combined = pd.concat(
        datasets,
        ignore_index=True
    )

    return combined
