import pandas as pd

from src.analysis.seo_opportunities.ctr.core import (
    classify_page_type,
)


# Convert daily page-level data into weekly observations.
def aggregate_weekly_data(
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

    data = df.copy()

    data["date"] = pd.to_datetime(data["date"])

    data["week_start"] = (
        data["date"]
        .dt.to_period("W-SUN")
        .dt.start_time
    )

    data["weighted_position"] = (
        data["avg_position"] * data["impressions"]
    )

    weekly_data = (
        data.groupby(
            ["landing_page", "week_start"],
            as_index=False,
        )
        .agg(
            impressions=("impressions", "sum"),
            clicks=("clicks", "sum"),
            weighted_position=("weighted_position", "sum"),
        )
    )

    weekly_data = weekly_data[
        weekly_data["impressions"] > 0
    ].copy()

    weekly_data["CTR"] = (
        weekly_data["clicks"]
        / weekly_data["impressions"]
    )

    weekly_data["avg_position"] = (
        weekly_data["weighted_position"]
        / weekly_data["impressions"]
    )

    # Classify each unique URL only once.
    page_types = {
        url: classify_page_type(url, page_type_patterns)
        for url in weekly_data["landing_page"].unique()
    }

    weekly_data["page_type"] = (
        weekly_data["landing_page"].map(page_types)
    )

    weekly_data = weekly_data.drop(
        columns=["weighted_position"]
    )

    return weekly_data.sort_values(
        ["landing_page", "week_start"]
    ).reset_index(drop=True)