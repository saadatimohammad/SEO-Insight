
import os
import tempfile
from pathlib import Path

import pandas as pd

from config.settings import DATASETS, DEFAULT_CHUNK_SIZE, PROJECT_ROOT

from src.data.preparation.combiner import (
    combine_dataset_files,
    find_dataset_files
)
from src.data.preparation.chunk_loader import read_file_chunks
from src.data.preparation.data_cleaning import (
    process_dataset,
    standardize_columns,
    separate_invalid_records,
    separate_invalid_numeric_records,
    handle_missing_values,
    collect_cleaning_statistics
)
from src.data.validation.structure_validation import (
    ChunkDuplicateValidator,
    validate_columns
)


# Load, combine, clean, validate, and optionally save one dataset.
def run_dataset_pipeline(dataset_type, save=False, overwrite=False):
    if dataset_type not in DATASETS:
        raise ValueError(
            f"Unknown dataset type: {dataset_type}"
        )

    print(f"\nProcessing dataset: {dataset_type}")

    raw_data = combine_dataset_files(dataset_type)

    print(f"Raw rows: {len(raw_data):,}")

    clean_data = process_dataset(
        raw_data,
        dataset_type
    )

    print(f"Validated rows: {len(clean_data):,}")

    if save:
        output_path = DATASETS[dataset_type]["cleaned_path"]

        if output_path.exists() and not overwrite:
            raise FileExistsError(
                f"Output file already exists: {output_path}. "
                "Set overwrite=True to replace it."
            )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        clean_data.to_csv(
            output_path,
            index=False
        )

        print(f"Saved to: {output_path}")

    return clean_data


# Run the complete pipeline for all registered datasets.
def run_all_pipelines(save=False, overwrite=False):
    results = {}

    for dataset_type in DATASETS:
        results[dataset_type] = run_dataset_pipeline(
            dataset_type,
            save=save,
            overwrite=overwrite
        )

    return results


# Process source files in chunks and quarantine invalid or duplicate records.
def run_chunked_pipeline(
    dataset_type,
    chunk_size=DEFAULT_CHUNK_SIZE,
    save=False,
    overwrite=False
):
    if dataset_type not in DATASETS:
        raise ValueError(
            f"Unknown dataset type: {dataset_type}"
        )

    if (
        not isinstance(chunk_size, int)
        or isinstance(chunk_size, bool)
        or chunk_size <= 0
    ):
        raise ValueError(
            "chunk_size must be a positive integer."
        )

    files = find_dataset_files(dataset_type)
    output_path = DATASETS[dataset_type]["cleaned_path"]

    # Store rejected records separately from validated output.
    rejected_path = (
        PROJECT_ROOT / "reports" / "rejected"
        / f"{dataset_type}_rejected.csv"
    )

    if save and output_path.exists() and not overwrite:
        raise FileExistsError(
            f"Output file already exists: {output_path}. "
            "Set overwrite=True to replace it."
        )

    print(f"\nChunked processing: {dataset_type}")

    total_raw_rows = 0
    total_validated_rows = 0
    total_rejected_rows = 0
    total_invalid_dates = 0
    total_invalid_numeric = 0
    total_duplicate_keys = 0

    expected_columns = None
    temporary_output = None
    temporary_rejected = None

    # Initialize accumulated cleaning statistics.
    total_missing_values = 0
    total_rows_with_missing = 0
    total_country_values_filled = 0

    source_files = []

    try:
        if save:
            output_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".csv",
                prefix=f".{dataset_type}_",
                dir=output_path.parent,
                delete=False
            ) as temp_file:
                temporary_output = temp_file.name

        rejected_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Keep rejected output temporary until processing succeeds.
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            prefix=f".{dataset_type}_rejected_",
            dir=rejected_path.parent,
            delete=False
        ) as temp_file:
            temporary_rejected = temp_file.name

        with ChunkDuplicateValidator(dataset_type) as validator:

            # Process source files in their discovered order.
            for file_path in files:
                print(f"Reading: {file_path.name}")

                file_raw_rows = 0
                file_validated_rows = 0
                file_rejected_rows = 0

                for chunk in read_file_chunks(
                    file_path,
                    chunk_size=chunk_size
                ):
                    chunk_rows = len(chunk)

                    total_raw_rows += chunk_rows
                    file_raw_rows += chunk_rows

                    # Standardize and check source columns.
                    standardized_chunk = standardize_columns(
                        chunk,
                        dataset_type
                    )

                    validate_columns(
                        standardized_chunk,
                        dataset_type
                    )

                    current_columns = set(standardized_chunk.columns)

                    if expected_columns is None:
                        expected_columns = current_columns

                    elif current_columns != expected_columns:
                        raise ValueError(
                            f"Inconsistent columns in file: "
                            f"{file_path.name}"
                        )

                    # Quarantine records containing invalid dates.
                    valid_dates, rejected_dates = separate_invalid_records(
                        standardized_chunk
                    )

                    # Quarantine records containing invalid numeric values.
                    valid_numeric, rejected_numeric = (
                        separate_invalid_numeric_records(
                            valid_dates
                        )
                    )

                    # Preserve missing-country information before normalization.
                    if "country" in valid_numeric.columns:
                        missing_country_mask = (
                            valid_numeric["country"].isna()
                        )
                    else:
                        missing_country_mask = pd.Series(
                            False,
                            index=valid_numeric.index
                        )

                    # Normalize countries before duplicate-key comparison.
                    normalized_chunk = handle_missing_values(
                        valid_numeric
                    )

                    # Keep the first occurrence of each composite key.
                    valid_chunk, rejected_duplicates = (
                        validator.separate_duplicates(
                            normalized_chunk
                        )
                    )

                    date_rejected_count = len(rejected_dates)
                    numeric_rejected_count = len(rejected_numeric)
                    duplicate_rejected_count = len(rejected_duplicates)

                    # Combine all rejection categories into one report.
                    rejected_chunk = pd.concat(
                        [
                            rejected_dates,
                            rejected_numeric,
                            rejected_duplicates
                        ],
                        ignore_index=True
                    )

                    rejected_count = len(rejected_chunk)

                    if rejected_count > 0:
                        rejected_chunk["source_file"] = file_path.name

                        rejected_chunk.to_csv(
                            temporary_rejected,
                            mode="a",
                            index=False,
                            header=(total_rejected_rows == 0)
                        )

                        total_rejected_rows += rejected_count
                        file_rejected_rows += rejected_count

                    total_invalid_dates += date_rejected_count
                    total_invalid_numeric += numeric_rejected_count
                    total_duplicate_keys += duplicate_rejected_count

                    # Skip cleaning when no unique valid records remain.
                    if valid_chunk.empty:
                        continue

                    # Recover accepted records before country normalization.
                    accepted_original = valid_numeric.loc[
                        valid_chunk.index
                    ].copy()

                    # Collect statistics before replacing missing values.
                    chunk_statistics = collect_cleaning_statistics(
                        accepted_original
                    )

                    # Count only missing countries in accepted records.
                    accepted_missing_countries = int(
                        missing_country_mask.loc[
                            valid_chunk.index
                        ].sum()
                    )

                    chunk_statistics["country_values_filled"] = (
                        accepted_missing_countries
                    )

                    # Apply final cleaning and validation.
                    clean_chunk = process_dataset(
                        valid_chunk,
                        dataset_type
                    )

                    # Accumulate statistics for accepted records only.
                    total_missing_values += chunk_statistics[
                        "missing_values_before"
                    ]

                    total_rows_with_missing += chunk_statistics[
                        "rows_with_missing_before"
                    ]

                    total_country_values_filled += chunk_statistics[
                        "country_values_filled"
                    ]

                    if save:
                        clean_chunk.to_csv(
                            temporary_output,
                            mode="a",
                            index=False,
                            header=(total_validated_rows == 0)
                        )

                    validated_count = len(clean_chunk)

                    total_validated_rows += validated_count
                    file_validated_rows += validated_count

                # Store processing results for each source file.
                source_files.append({
                    "file_name": file_path.name,
                    "raw_rows": file_raw_rows,
                    "validated_rows": file_validated_rows,
                    "rejected_rows": file_rejected_rows
                })

        # Verify that accepted and rejected records reconcile.
        if total_raw_rows != total_validated_rows + total_rejected_rows:
            raise ValueError(
                f"{dataset_type}: Row counts do not reconcile."
            )

        # Publish validated records only when requested.
        if save:
            os.replace(
                temporary_output,
                output_path
            )
            temporary_output = None

        # Publish rejected records after successful processing.
        if total_rejected_rows > 0:
            os.replace(
                temporary_rejected,
                rejected_path
            )

            temporary_rejected = None
            rejected_output = str(rejected_path)

        else:
            rejected_output = None

            # Remove obsolete rejected output from previous runs.
            rejected_path.unlink(missing_ok=True)

        print(f"Raw rows: {total_raw_rows:,}")
        print(f"Validated rows: {total_validated_rows:,}")
        print(f"Rejected rows: {total_rejected_rows:,}")
        print(f"Invalid dates: {total_invalid_dates:,}")
        print(f"Invalid numeric records: {total_invalid_numeric:,}")
        print(f"Duplicate keys: {total_duplicate_keys:,}")
        print(
            f"Country values filled: "
            f"{total_country_values_filled:,}"
        )

        return {
            "dataset_type": dataset_type,
            "files": len(files),
            "source_files": source_files,
            "raw_rows": total_raw_rows,
            "validated_rows": total_validated_rows,
            "rejected_rows": total_rejected_rows,
            "invalid_dates": total_invalid_dates,
            "invalid_numeric_records": total_invalid_numeric,
            "duplicate_keys": total_duplicate_keys,
            "rejected_output_path": rejected_output,
            "missing_values_before": total_missing_values,
            "rows_with_missing_before": total_rows_with_missing,
            "country_values_filled": total_country_values_filled,
            "saved": save,
            "output_path": str(output_path) if save else None
        }

    finally:
        # Remove temporary files when processing fails.
        if temporary_output is not None:
            Path(temporary_output).unlink(missing_ok=True)

        if temporary_rejected is not None:
            Path(temporary_rejected).unlink(missing_ok=True)
