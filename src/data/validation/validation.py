from src.data.schemas import col

import pandas as pd


# Validate the logical consistency of Google Search Console metrics.
def validate_metrics(df):
    checks = {
        "Negative impressions": (df[col("impressions")] < 0).sum(),
        "Negative clicks": (df[col("clicks")] < 0).sum(),
        "Clicks exceed impressions": (df[col("clicks")] > df[col("impressions")]).sum(),
        "Invalid CTR": ((df[col("ctr")] < 0) | (df[col("ctr")] > 1)).sum(),
        "Invalid average position": (df[col("position")] <= 0).sum(),
    }
    errors = {name: int(count) for name, count in checks.items() if count > 0}
    if errors:
        raise ValueError(f"Business validation failed: {errors}")
    return df
