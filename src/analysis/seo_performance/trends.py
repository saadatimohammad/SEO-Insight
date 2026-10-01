import pandas as pd

from src.analysis.seo_performance.metrics import aggregate_metrics
from src.data.schemas import col


# Calculate daily search performance from prepared site records.
def daily_trends(df):
    result = aggregate_metrics(df, [col("date")])
    return result.sort_values(col("date")).reset_index(drop=True)


# Calculate calendar-month performance using impression-weighted position.
def monthly_trends(df):
    working = df.copy()
    working["month"] = working[col("date")].dt.to_period("M").dt.to_timestamp()
    result = aggregate_metrics(working, ["month"])
    return result.sort_values("month").reset_index(drop=True)


# Aggregate site performance by country or device category.
def dimension_performance(df, dimension):
    if dimension not in (col("country"), col("device_category")):
        raise ValueError("Dimension must be country or device_category.")
    result = aggregate_metrics(df, [dimension])
    return result.sort_values(
        [col("clicks"), col("impressions"), dimension],
        ascending=[False, False, True]
    ).reset_index(drop=True)
