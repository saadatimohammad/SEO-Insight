import sqlite3
import tempfile
from pathlib import Path

import pandas as pd

from src.data.schemas import DATASET_SCHEMAS, numeric_columns


# Check whether the dataset contains all required columns.
def validate_columns(df, dataset_type):
    if dataset_type not in DATASET_SCHEMAS:
        raise ValueError(f"Unknown dataset type: {dataset_type}")
    required_columns = DATASET_SCHEMAS[dataset_type]["columns"]
    missing_columns = [column for column in required_columns if column not in df.columns]
    if missing_columns:
        raise ValueError(f"{dataset_type}: Missing required columns: {missing_columns}")
    return df


# Check for missing values in required columns.
def validate_missing_values(df, dataset_type):
    required_columns = DATASET_SCHEMAS[dataset_type]["columns"]
    missing_counts = df[required_columns].isna().sum()
    errors = missing_counts[missing_counts > 0].to_dict()
    if errors:
        raise ValueError(f"{dataset_type}: Missing values found: {errors}")
    return df


# Check whether numeric columns contain valid numeric values.
def validate_numeric_types(df):
    df = df.copy()
    metrics = numeric_columns()
    for column in metrics:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    invalid_counts = df[metrics].isna().sum()
    invalid_counts = invalid_counts[invalid_counts > 0].to_dict()
    if invalid_counts:
        raise ValueError(f"Invalid numeric values: {invalid_counts}")
    return df


# Check whether dataset keys uniquely identify each record.
def validate_duplicates(df, dataset_type):
    key_columns = DATASET_SCHEMAS[dataset_type]["keys"]
    duplicate_count = int(df.duplicated(subset=key_columns).sum())
    if duplicate_count > 0:
        raise ValueError(f"{dataset_type}: Found {duplicate_count} duplicate records.")
    return df


# Track dataset keys across chunks using a temporary SQLite database.
class ChunkDuplicateValidator:

    # Initialize a disk-backed SQLite database for dataset keys.
    def __init__(self, dataset_type):
        if dataset_type not in DATASET_SCHEMAS:
            raise ValueError(f"Unknown dataset type: {dataset_type}")
        self.dataset_type = dataset_type
        self.key_columns = DATASET_SCHEMAS[dataset_type]["keys"]
        self.temp_dir = tempfile.TemporaryDirectory(prefix="seo_duplicate_")
        self.database_path = Path(self.temp_dir.name) / "seen_keys.sqlite"
        try:
            self.connection = sqlite3.connect(self.database_path)
            columns_sql = ", ".join(f"key_{index} TEXT NOT NULL" for index in range(len(self.key_columns)))
            unique_columns = ", ".join(f"key_{index}" for index in range(len(self.key_columns)))
            self.connection.execute(f"CREATE TABLE seen_keys ({columns_sql}, UNIQUE ({unique_columns}))")
        except Exception:
            if hasattr(self, "connection"):
                self.connection.close()
            self.temp_dir.cleanup()
            raise

    # Convert dataset keys into consistent SQLite-compatible values.
    def prepare_keys(self, df):
        key_data = df[self.key_columns].copy()
        for column in self.key_columns:
            if pd.api.types.is_datetime64_any_dtype(key_data[column]):
                key_data[column] = key_data[column].dt.strftime("%Y-%m-%d %H:%M:%S.%f")
            else:
                key_data[column] = key_data[column].astype(str)
        return key_data

    # Validate keys against all previously processed chunks.
    def validate_chunk(self, df):
        validate_columns(df, self.dataset_type)
        validate_missing_values(df, self.dataset_type)
        key_data = self.prepare_keys(df)
        placeholders = ", ".join("?" for _ in self.key_columns)
        insert_sql = f"INSERT INTO seen_keys VALUES ({placeholders})"
        try:
            with self.connection:
                self.connection.executemany(insert_sql, key_data.itertuples(index=False, name=None))
        except sqlite3.IntegrityError as error:
            raise ValueError(f"{self.dataset_type}: Duplicate keys detected within or across chunks.") from error
        return df

    # Separate duplicate records while preserving the first occurrence.
    def separate_duplicates(self, df):
        validate_columns(df, self.dataset_type)
        validate_missing_values(df, self.dataset_type)
        key_data = self.prepare_keys(df)
        placeholders = ", ".join("?" for _ in self.key_columns)
        insert_sql = f"INSERT OR IGNORE INTO seen_keys VALUES ({placeholders})"
        valid_positions = []
        rejected_positions = []
        # Process keys in their original row order.
        with self.connection:
            for position, key_values in enumerate(key_data.itertuples(index=False, name=None)):
                cursor = self.connection.execute(insert_sql, key_values)
                if cursor.rowcount == 1:
                    valid_positions.append(position)
                else:
                    rejected_positions.append(position)
        valid_data = df.iloc[valid_positions].copy()
        rejected_data = df.iloc[rejected_positions].copy()
        rejected_data["rejection_reason"] = "Duplicate key"
        return valid_data, rejected_data

    # Close the database and delete its temporary files.
    def close(self):
        try:
            self.connection.close()
        finally:
            self.temp_dir.cleanup()

    # Enter the validator context.
    def __enter__(self):
        return self

    # Close resources when leaving the validator context.
    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
