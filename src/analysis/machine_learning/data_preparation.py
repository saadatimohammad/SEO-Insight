
import pandas as pd

from src.analysis.seo_opportunities.ctr.core import (
    classify_page_type,
)


# Prepare daily page-level observations without removing calendar days.
def prepare_daily_data(
    df: pd.DataFrame,
    page_type_patterns: dict[str, list[str]],
) -> pd.DataFrame:

    required_columns = {
        "landing_page",
        "date",
        "impressions",
        "clicks",
        "avg_position",
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if not page_type_patterns:
        raise ValueError("Page type patterns must not be empty.")

    data = df[[
        "landing_page",
        "date",
        "impressions",
        "clicks",
        "avg_position",
    ]].copy()

    # Normalize and validate observation dates.
    data["date"] = pd.to_datetime(
        data["date"],
        format="mixed",
        errors="raise",
    ).dt.normalize()

    if data["date"].isna().any():
        raise ValueError("Invalid dates found.")

    # Ensure that every page has at most one observation per day.
    if data.duplicated(["landing_page", "date"]).any():
        raise ValueError(
            "Duplicate page-day observations found."
        )

    # Validate numerical performance metrics.
    for column in ["impressions", "clicks", "avg_position"]:

        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(f"{column} must be numeric.")

        if (
            data[column].isna().any()
            or data[column].isin(
                [float("inf"), float("-inf")]
            ).any()
        ):
            raise ValueError(
                f"{column} must contain finite values."
            )

    if (data["impressions"] < 0).any():
        raise ValueError("Impressions must be non-negative.")

    if (data["clicks"] < 0).any():
        raise ValueError("Clicks must be non-negative.")

    if (data["clicks"] > data["impressions"]).any():
        raise ValueError("Clicks must not exceed impressions.")

    # Exclude observations for which CTR is undefined.
    data = data.loc[
        data["impressions"] > 0
    ].copy()

    if (data["avg_position"] < 1).any():
        raise ValueError(
            "Average position must be at least 1."
        )

    # Calculate daily CTR from observed clicks and impressions.
    data["CTR"] = (
        data["clicks"] / data["impressions"]
    )

    # Classify each unique URL only once.
    page_types = {
        url: classify_page_type(url, page_type_patterns)
        for url in data["landing_page"].unique()
    }

    data["page_type"] = (
        data["landing_page"].map(page_types)
    )

    return data.sort_values(
        ["landing_page", "date"]
    ).reset_index(drop=True)
