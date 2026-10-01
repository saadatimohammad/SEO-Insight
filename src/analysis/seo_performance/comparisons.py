import pandas as pd

from src.analysis.seo_performance.metrics import aggregate_metrics
from src.data.schemas import col


# Compare two equally sized periods ending at the latest available date.
def compare_recent_periods(df, period_days):
    if type(period_days) is not int or period_days <= 0:
        raise ValueError("period_days must be a positive integer.")
    if df.empty:
        raise ValueError("Cannot compare periods in an empty dataset.")
    last_date = pd.Timestamp(df[col("date")].max()).normalize()
    current_start = last_date - pd.Timedelta(days=period_days - 1)
    previous_end = current_start - pd.Timedelta(days=1)
    previous_start = previous_end - pd.Timedelta(days=period_days - 1)
    periods = [
        ("previous", previous_start, previous_end),
        ("current", current_start, last_date)
    ]
    output = []
    for label, start, end in periods:
        portion = df.loc[df[col("date")].between(start, end)]
        observed_days = portion[col("date")].dt.normalize().nunique()
        if observed_days != period_days:
            raise ValueError(
                f"Incomplete {label} period ({start.date()} to {end.date()}): "
                f"{observed_days}/{period_days} days."
            )
        metrics = aggregate_metrics(portion, []).iloc[0]
        output.append({"period": label, "start_date": start.date(),
                       "end_date": end.date(), **metrics.to_dict()})
    previous, current = output
    changes = {}
    for metric in (col("impressions"), col("clicks"), col("ctr"), col("position")):
        old, new = previous[metric], current[metric]
        changes[f"{metric}_change"] = new - old
        changes[f"{metric}_change_pct"] = (
            (new - old) / old * 100 if pd.notna(old) and old != 0 else float("nan")
        )
    return pd.DataFrame(output), pd.DataFrame([changes])
