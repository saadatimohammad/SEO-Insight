import pandas as pd

from config.settings import DATASETS
from src.data.schemas import col, get_dataset_schema, numeric_columns



# Load and validate the prepared site dataset.
def load_site_data():
    path = DATASETS["site"]["cleaned_path"]
    if not path.is_file():
        raise FileNotFoundError(f"Prepared site dataset not found: {path}")
    df = pd.read_csv(path, encoding="utf-8", parse_dates=[col("date")])
    missing = set(get_dataset_schema("site")["columns"]) - set(df.columns)
    if missing:
        raise ValueError(f"Missing site columns: {sorted(missing)}")
    if df.empty or df[col("date")].isna().any():
        raise ValueError("Site dataset is empty or contains invalid dates.")
    if df[col("date")].dt.normalize().ne(df[col("date")]).any():
        raise ValueError("Site dates must not contain time components.")
    if df[list(numeric_columns())].isna().any().any():
        raise ValueError("Site dataset contains missing metrics.")
    return df


# Filter records by an optional country and device category.
def filter_site_data(df, country=None, device=None):
    result = df
    if country is not None:
        result = result.loc[result[col("country")] == country]
    if device is not None:
        result = result.loc[result[col("device_category")] == device]
    return result.copy()


# Aggregate additive metrics and calculate weighted SEO ratios.
def aggregate_metrics(df, group_columns):
    if isinstance(group_columns, str):
        group_columns = [group_columns]
    group_columns = list(group_columns)
    impressions, clicks, ctr, position = (col(key) for key in ("impressions", "clicks", "ctr", "position"))
    if df.empty:
        return pd.DataFrame(columns=group_columns + [impressions, clicks, ctr, position])
    working = df.copy()
    working["weighted_position"] = working[position] * working[impressions]
    if group_columns:
        result = working.groupby(group_columns, as_index=False, dropna=False).agg(
            **{impressions: (impressions, "sum"), clicks: (clicks, "sum"),
               "weighted_position": ("weighted_position", "sum")}
        )
    else:
        result = pd.DataFrame([{
            impressions: working[impressions].sum(),
            clicks: working[clicks].sum(),
            "weighted_position": working["weighted_position"].sum(),
        }])
    result[ctr] = (result[clicks] / result[impressions].replace(0, float("nan"))).fillna(0.0)
    result[position] = result["weighted_position"] / result[impressions].replace(0, float("nan"))
    return result.drop(columns="weighted_position")
