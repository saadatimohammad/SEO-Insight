import pandas as pd

from config.settings import validate_historical_windows


# Generate historical features for a specified rolling window.
def calculate_historical_features(
    data: pd.DataFrame,
    weeks: int,
) -> pd.DataFrame:

    suffix = f"{weeks}w"

    historical_columns = [
        "impressions",
        "clicks",
        "weighted_position",
        "active_week",
    ]

    historical = (
        data.groupby("landing_page")
        .rolling(
            window=f"{weeks * 7}D",
            on="week_start",
            closed="left",
            min_periods=1,
        )[historical_columns]
        .sum()
        .reset_index()
    )

    historical = historical.rename(columns={
        "impressions": f"historical_impressions_{suffix}",
        "clicks": f"historical_clicks_{suffix}",
        "weighted_position": f"historical_weighted_position_{suffix}",
        "active_week": f"historical_active_weeks_{suffix}",
    })

    impressions_column = f"historical_impressions_{suffix}"
    clicks_column = f"historical_clicks_{suffix}"
    position_column = f"historical_weighted_position_{suffix}"
    active_weeks_column = f"historical_active_weeks_{suffix}"

    historical[impressions_column] = (
        historical[impressions_column].fillna(0)
    )

    historical[active_weeks_column] = (
        historical[active_weeks_column]
        .fillna(0)
        .astype(int)
    )

    denominator = historical[impressions_column].where(
        historical[impressions_column] > 0
    )

    historical[f"historical_ctr_{suffix}"] = (
        historical[clicks_column] / denominator
    )

    historical[f"historical_position_{suffix}"] = (
        historical[position_column] / denominator
    )

    historical = historical.drop(columns=[
        clicks_column,
        position_column,
    ])

    return historical


# Generate temporal and configurable historical features.
def create_features(
    df: pd.DataFrame,
    historical_windows: tuple[int, ...],
) -> pd.DataFrame:

    required_columns = {
        "landing_page",
        "week_start",
        "impressions",
        "clicks",
        "CTR",
        "avg_position",
        "page_type",
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    historical_windows = validate_historical_windows(
        historical_windows,
        "historical_windows",
    )

    data = df.copy()

    data["week_start"] = pd.to_datetime(data["week_start"])

    data = data.sort_values(
        ["landing_page", "week_start"]
    ).reset_index(drop=True)

    if data.duplicated(["landing_page", "week_start"]).any():
        raise ValueError(
            "Duplicate page-week observations found."
        )

    data["month"] = data["week_start"].dt.month

    data["week_of_year"] = (
        data["week_start"]
        .dt.isocalendar()
        .week.astype(int)
    )

    data["weighted_position"] = (
        data["avg_position"] * data["impressions"]
    )

    data["active_week"] = (
        data["impressions"] > 0
    ).astype(int)

    for weeks in historical_windows:

        historical = calculate_historical_features(
            data=data,
            weeks=weeks,
        )

        data = data.merge(
            historical,
            on=["landing_page", "week_start"],
            how="left",
            validate="one_to_one",
        )

    data = data.drop(columns=[
        "weighted_position",
        "active_week",
    ])

    return data