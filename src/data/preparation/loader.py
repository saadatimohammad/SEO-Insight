
from pathlib import Path

import pandas as pd

from config.settings import DATASETS


# Load the three cleaned Google Search Console datasets.
def load_clean_data():
    site = pd.read_csv(
        DATASETS["site"]["cleaned_path"],
        parse_dates=["date"]
    )

    pages = pd.read_csv(
        DATASETS["pages"]["cleaned_path"],
        parse_dates=["date"]
    )

    queries = pd.read_csv(
        DATASETS["queries"]["cleaned_path"],
        parse_dates=["date"]
    )

    return site, pages, queries


# Load a raw dataset from an Excel or CSV file.
def load_raw_file(file_path):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension == ".xlsx":
        df = pd.read_excel(file_path)

    elif extension == ".csv":
        df = pd.read_csv(file_path)

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if df.empty:
        raise ValueError(
            f"The file contains no data: {file_path.name}"
        )

    return df
