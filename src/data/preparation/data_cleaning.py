import pandas as pd

from src.data.schemas import DATASET_SCHEMAS, col, numeric_columns, source_column_mapping
from src.data.validation.structure_validation import (
    validate_columns,
    validate_missing_values,
    validate_numeric_types,
    validate_duplicates,
)
from src.data.validation.validation import validate_metrics


# Standardize source column names to the canonical schema.
def standardize_columns(df, dataset_type):
    if dataset_type not in DATASET_SCHEMAS:
        raise ValueError(f"Unknown dataset type: {dataset_type}")
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_", regex=False)
    mapping = source_column_mapping()
    df = df.rename(columns=mapping)
    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names found after standardization.")
    return df


# Convert dates and reject datasets containing invalid dates.
def standardize_dates(df):
    df = df.copy()
    df[col("date")] = pd.to_datetime(df[col("date")], format="mixed", errors="coerce")
    invalid_count = df[col("date")].isna().sum()
    if invalid_count > 0:
        raise ValueError(f"Found {invalid_count} invalid or missing dates.")
    return df


# Replace missing country values with Unknown.
def handle_missing_values(df):
    df = df.copy()
    if col("country") in df.columns:
        df[col("country")] = df[col("country")].fillna("Unknown")
    return df


# Collect missing-value statistics before data cleaning.
def collect_cleaning_statistics(df):
    missing_values = int(df.isna().sum().sum())
    rows_with_missing_values = int(df.isna().any(axis=1).sum())
    missing_country_values = int(df[col("country")].isna().sum()) if col("country") in df.columns else 0
    return {
        "missing_values_before": missing_values,
        "rows_with_missing_before": rows_with_missing_values,
        "country_values_filled": missing_country_values,
    }


# Separate records with invalid dates while preserving their original values.
def separate_invalid_records(df):
    if col("date") not in df.columns:
        raise ValueError("Missing required column: date")
    parsed_dates = pd.to_datetime(df[col("date")], format="mixed", errors="coerce")
    invalid_mask = parsed_dates.isna()
    rejected_data = df.loc[invalid_mask].copy()
    rejected_data["rejection_reason"] = "Invalid or missing date"
    valid_data = df.loc[~invalid_mask].copy()
    valid_data[col("date")] = parsed_dates.loc[~invalid_mask]
    return valid_data, rejected_data


# Separate invalid numeric records and preserve their original metric values.
def separate_invalid_numeric_records(df):
    metric_columns = numeric_columns()
    missing_columns = [column for column in metric_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required metric columns: {missing_columns}")
    numeric_data = df.copy()
    for column in metric_columns:
        numeric_data[column] = pd.to_numeric(df[column], errors="coerce")
    reasons = pd.Series("", index=df.index, dtype="object")
    checks = {
        "Invalid or missing impressions": numeric_data[col("impressions")].isna(),
        "Invalid or missing clicks": numeric_data[col("clicks")].isna(),
        "Invalid or missing CTR": numeric_data[col("ctr")].isna(),
        "Invalid or missing average position": numeric_data[col("position")].isna(),
        "Negative impressions": numeric_data[col("impressions")] < 0,
        "Negative clicks": numeric_data[col("clicks")] < 0,
        "Non-integer impressions": numeric_data[col("impressions")].notna() & (numeric_data[col("impressions")] % 1 != 0),
        "Non-integer clicks": numeric_data[col("clicks")].notna() & (numeric_data[col("clicks")] % 1 != 0),
        "Clicks exceed impressions": numeric_data[col("clicks")] > numeric_data[col("impressions")],
        "Invalid CTR range": (numeric_data[col("ctr")] < 0) | (numeric_data[col("ctr")] > 1),
        "Invalid average position": numeric_data[col("position")] <= 0,
    }
    for reason, mask in checks.items():
        reasons.loc[mask] = reasons.loc[mask] + reason + "; "
    invalid_mask = reasons.ne("")
    rejected_data = df.loc[invalid_mask].copy()
    rejected_data["rejection_reason"] = reasons.loc[invalid_mask].str.rstrip("; ")
    valid_data = numeric_data.loc[~invalid_mask].copy()
    return valid_data, rejected_data


# Apply cleaning, structural validation, and business validation.
def process_dataset(df, dataset_type, statistics=None):
    df = standardize_columns(df, dataset_type)
    df = validate_columns(df, dataset_type)
    cleaning_statistics = collect_cleaning_statistics(df)
    df = standardize_dates(df)
    df = handle_missing_values(df)
    df = validate_numeric_types(df)
    df = validate_missing_values(df, dataset_type)
    df = validate_duplicates(df, dataset_type)
    df = validate_metrics(df)
    if statistics is not None:
        statistics.update(cleaning_statistics)
    return df
