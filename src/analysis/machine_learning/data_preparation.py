import pandas as pd


# Convert daily page-level data into weekly observations.
def aggregate_weekly_data(df: pd.DataFrame) -> pd.DataFrame:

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

    data = df.copy()

    data["date"] = pd.to_datetime(data["date"])

    data["page_type"] = (
        data["landing_page"]
        .str.extract(r"https?://[^/]+/([^/?#]+)")[0]
        .fillna("homepage")
    )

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
            ["landing_page", "page_type", "week_start"],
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

    weekly_data = weekly_data.drop(
        columns=["weighted_position"]
    )

    return weekly_data.sort_values(
        ["landing_page", "week_start"]
    ).reset_index(drop=True)