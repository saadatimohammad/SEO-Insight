
import pandas as pd

from config.settings import validate_historical_windows


# Generate historical features for a specified calendar-day window.
def calculate_historical_features(
    data: pd.DataFrame,
    days: int,
) -> pd.DataFrame:

    suffix = f"{days}d"

    historical_columns = [
        "impressions",
        "clicks",
        "weighted_position",
        "active_day",
    ]

    historical = (
        data.groupby("landing_page")
        .rolling(
            window=f"{days}D",
            on="date",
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
        "active_day": f"historical_active_days_{suffix}",
    })

    impressions_column = f"historical_impressions_{suffix}"
    clicks_column = f"historical_clicks_{suffix}"
    position_column = f"historical_weighted_position_{suffix}"
    active_days_column = f"historical_active_days_{suffix}"

    historical[impressions_column] = (
        historical[impressions_column].fillna(0)
    )

    historical[active_days_column] = (
        historical[active_days_column]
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


# Generate temporal and configurable daily historical features.
def create_features(
    df: pd.DataFrame,
    historical_windows: tuple[int, ...],
) -> pd.DataFrame:

    required_columns = {
        "landing_page",
        "date",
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

    data["date"] = pd.to_datetime(
        data["date"],
        errors="raise",
    ).dt.normalize()

    if data["date"].isna().any():
        raise ValueError("Invalid dates found.")

    data = data.sort_values(
        ["landing_page", "date"]
    ).reset_index(drop=True)

    if data.duplicated(["landing_page", "date"]).any():
        raise ValueError(
            "Duplicate page-day observations found."
        )

    # Generate calendar-based features.
    data["month"] = data["date"].dt.month

    data["week_of_year"] = (
        data["date"]
        .dt.isocalendar()
        .week.astype(int)
    )

    data["day_of_week"] = data["date"].dt.dayofweek

    # Calculate impression-weighted positions.
    data["weighted_position"] = (
        data["avg_position"] * data["impressions"]
    )

    # Identify days with observed impressions.
    data["active_day"] = (
        data["impressions"] > 0
    ).astype(int)

    # Generate historical features without including the current day.
    for days in historical_windows:

        historical = calculate_historical_features(
            data=data,
            days=days,
        )

        data = data.merge(
            historical,
            on=["landing_page", "date"],
            how="left",
            validate="one_to_one",
        )

    data = data.drop(columns=[
        "weighted_position",
        "active_day",
    ])

    return data
