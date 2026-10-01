import tempfile
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from config.settings import DATASETS, TEMP_DIR
from src.data.preparation.pipeline import run_chunked_pipeline
from src.data.schemas import DATASET_SCHEMAS


# Load a processed CSV file with standardized date types.
def load_processed_file(file_path):
    return pd.read_csv(
        file_path,
        parse_dates=["date"]
    )


# Compare two datasets independently of their row order.
def compare_datasets(existing, new, dataset_type):
    keys = DATASET_SCHEMAS[dataset_type]["keys"]

    if set(existing.columns) != set(new.columns):
        raise AssertionError(
            f"{dataset_type}: Column mismatch. "
            f"Existing: {list(existing.columns)}, "
            f"New: {list(new.columns)}"
        )

    if len(existing) != len(new):
        raise AssertionError(
            f"{dataset_type}: Row count mismatch. "
            f"Existing: {len(existing)}, New: {len(new)}"
        )

    if existing.duplicated(subset=keys).any():
        raise AssertionError(
            f"{dataset_type}: Duplicate keys in existing data."
        )

    if new.duplicated(subset=keys).any():
        raise AssertionError(
            f"{dataset_type}: Duplicate keys in new data."
        )

    columns = list(existing.columns)

    existing = (
        existing[columns]
        .sort_values(by=keys)
        .reset_index(drop=True)
    )

    new = (
        new[columns]
        .sort_values(by=keys)
        .reset_index(drop=True)
    )

    pd.testing.assert_frame_equal(
        existing,
        new,
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-12
    )


# Generate temporary outputs and compare them with existing files.
def main():

    # Create the project temporary directory if needed.
    TEMP_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Create an isolated temporary folder inside the project.
    with tempfile.TemporaryDirectory(
        prefix="seo_pipeline_comparison_",
        dir=TEMP_DIR
    ) as temporary_directory:

        temporary_directory = Path(temporary_directory)

        for dataset_type, dataset_config in DATASETS.items():
            existing_path = dataset_config["cleaned_path"]

            print(f"\nComparing dataset: {dataset_type}")

            if not existing_path.is_file():
                raise FileNotFoundError(
                    f"Existing processed file not found: {existing_path}"
                )

            temporary_output = (
                temporary_directory / f"{dataset_type}_new.csv"
            )

            # Redirect the cleaned output path only during comparison.
            with patch.dict(
                DATASETS,
                {
                    dataset_type: {
                        **dataset_config,
                        "cleaned_path": temporary_output
                    }
                }
            ):
                run_chunked_pipeline(
                    dataset_type,
                    save=True,
                    overwrite=False
                )

            existing_data = load_processed_file(existing_path)
            new_data = load_processed_file(temporary_output)

            compare_datasets(
                existing_data,
                new_data,
                dataset_type
            )

            print(
                f"PASS: {dataset_type} - "
                f"{len(existing_data):,} matching rows"
            )

    print("\nSUCCESS: All three datasets match.")


# Run the comparison when executed as a script.
if __name__ == "__main__":
    main()