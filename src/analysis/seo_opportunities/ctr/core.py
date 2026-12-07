import math
import re

import numpy as np
import pandas as pd

from src.data.schemas import col, get_dataset_schema
from src.analysis.seo_opportunities.ctr.url_quality import URLPolicy, filter_urls


# Validate the evaluation period without modifying other project settings.
def validate_evaluation_days(value):
    if type(value) is not int or not 7 <= value <= 90:
        raise ValueError("ctr_opportunities.evaluation_days must be an integer between 7 and 90.")
    return value


# Validate the prepared pages dataset and retain the original data.
def validate_pages(df):
    missing = set(get_dataset_schema("pages")["columns"]) - set(df.columns)
    if missing:
        raise ValueError(f"Missing pages columns: {sorted(missing)}")
    result = df.copy()
    date = col("date")
    result[date] = pd.to_datetime(result[date], errors="coerce")
    if result.empty or result[date].isna().any():
        raise ValueError("Pages data is empty or contains invalid dates.")
    for field in ("impressions", "clicks", "position"):
        result[col(field)] = pd.to_numeric(result[col(field)], errors="coerce")
    impressions, clicks, position = (col(f) for f in ("impressions", "clicks", "position"))
    invalid = (result[[impressions, clicks, position]].isna().any(axis=1)
               | (result[impressions] < 0) | (result[clicks] < 0)
               | (result[clicks] > result[impressions]) | (result[position] < 1))
    if invalid.any():
        raise ValueError("Pages data contains invalid metrics.")
    return result


# Split the available data into evaluation and strictly earlier training periods.
def split_periods(df, evaluation_days):
    validate_evaluation_days(evaluation_days)
    date = col("date")
    end = df[date].max().normalize()
    start = end - pd.Timedelta(days=evaluation_days - 1)
    return df.loc[df[date] < start].copy(), df.loc[df[date].between(start, end)].copy(), start, end


# Aggregate page-level impressions, clicks and impression-weighted positions.
def aggregate_pages(df):
    page, impressions, clicks, position = (col(f) for f in ("landing_page", "impressions", "clicks", "position"))
    if df.empty:
        return pd.DataFrame(columns=[page, impressions, clicks, position, col("ctr")])
    working = df.loc[df[impressions] > 0].copy()
    if working.empty:
        return pd.DataFrame(columns=[page, impressions, clicks, position, col("ctr")])
    working["_weighted_position"] = working[position] * working[impressions]
    result = working.groupby(page, as_index=False, dropna=False).agg(
        **{impressions: (impressions, "sum"), clicks: (clicks, "sum"),
           "_weighted_position": ("_weighted_position", "sum")})
    result[position] = result["_weighted_position"] / result[impressions]
    result[col("ctr")] = result[clicks] / result[impressions]
    return result.drop(columns="_weighted_position")


# Calculate an approximate Wilson interval for a click-through proportion.
def wilson_interval(clicks, impressions, z=1.96):
    if impressions <= 0:
        return (float("nan"), float("nan"))
    p = clicks / impressions
    denominator = 1 + z * z / impressions
    center = (p + z * z / (2 * impressions)) / denominator
    radius = z * math.sqrt(p * (1 - p) / impressions + z * z / (4 * impressions ** 2)) / denominator
    return max(0.0, center - radius), min(1.0, center + radius)


# Derive a data-dependent smoothing width from the training positions.
def estimate_bandwidth(positions):
    positions = np.asarray(positions, dtype=float)
    if len(positions) < 2:
        return None
    spread = float(np.std(positions, ddof=1))
    q75, q25 = np.percentile(positions, [75, 25])
    robust = float((q75 - q25) / 1.349)
    positive = [v for v in (spread, robust) if v > 0]
    if not positive:
        return None
    return 0.9 * min(positive) * len(positions) ** (-0.2)


# Estimate an internal benchmark using neighboring historic pages, excluding the target page.
def estimate_expected_ctr(target_page, target_position, history, bandwidth):
    page, position, impressions, clicks = (col(f) for f in ("landing_page", "position", "impressions", "clicks"))
    peers = history.loc[history[page] != target_page]
    if peers.empty or bandwidth is None or bandwidth <= 0:
        return {"expected_ctr": float("nan"), "benchmark_effective_pages": 0.0,
                "benchmark_ctr_low": float("nan"), "benchmark_ctr_high": float("nan")}
    distances = (peers[position].to_numpy(dtype=float) - target_position) / bandwidth
    kernels = np.exp(-0.5 * distances ** 2)
    if not np.any(kernels > 0):
        return {"expected_ctr": float("nan"), "benchmark_effective_pages": 0.0,
                "benchmark_ctr_low": float("nan"), "benchmark_ctr_high": float("nan")}
    weights = kernels * peers[impressions].to_numpy(dtype=float)
    total = weights.sum()
    if total <= 0:
        return {"expected_ctr": float("nan"), "benchmark_effective_pages": 0.0,
                "benchmark_ctr_low": float("nan"), "benchmark_ctr_high": float("nan")}
    rates = peers[clicks].to_numpy(dtype=float) / peers[impressions].to_numpy(dtype=float)
    expected = float(np.dot(weights, rates) / total)
    # Normalize weights to prevent numerical underflow.
    normalized_weights = weights / total
    effective_pages = float(1.0 / np.dot(normalized_weights, normalized_weights))
    # This variance describes dispersion between peer pages, not a formal confidence interval.
    variance = float(np.dot(weights, (rates - expected) ** 2) / total)
    standard_error = math.sqrt(variance / effective_pages) if effective_pages > 1 else float("nan")
    low = max(0.0, expected - 1.96 * standard_error) if math.isfinite(standard_error) else float("nan")
    high = min(1.0, expected + 1.96 * standard_error) if math.isfinite(standard_error) else float("nan")
    return {"expected_ctr": expected, "benchmark_effective_pages": effective_pages,
            "benchmark_ctr_low": low, "benchmark_ctr_high": high}


# Apply a separately maintained default position policy to computed opportunities.
def classify_opportunity(position, potential_clicks, evidence):
    if position <= 10:
        return "primary" if evidence else "review"
    if position <= 15:
        return "conditional" if evidence and potential_clicks > 0 else "review"
    return "outside_ctr_focus"


# Classify page intent from optional site-specific URL path patterns.
def classify_page_type(url, patterns=None):
    patterns = patterns or {"product": [r"/product/"], "category": [r"/category/"], "article": [r"/mag/"]}
    url = str(url).split("?", 1)[0].lower()
    for kind, expressions in patterns.items():
        if any(re.search(expression, url, re.IGNORECASE) for expression in expressions):
            return kind
    return "other"


def remove_fragment_urls(df, preserve_hash_routes=False):
    """Backward-compatible entry point for independent URL-quality filtering."""
    clean, _ = filter_urls(df, col("landing_page"), URLPolicy(preserve_hash_routes=preserve_hash_routes))
    return clean


def historical_ctr_columns(training, evaluation_days, min_exposure=10):
    """Compute historical peak and rank-comparable best in nonoverlapping windows.

    A window with fewer than min_exposure impressions is not considered reliable.
    Historical peak is descriptive only and does not influence opportunity status.
    """
    page, date, imp, clicks, pos = (col(x) for x in ("landing_page", "date", "impressions", "clicks", "position"))
    if training.empty:
        return {}
    end = training[date].max().normalize()
    earliest = training[date].min().normalize()
    anchor = (end - earliest).days // evaluation_days
    if anchor < 0:
        return {}
    working = training.copy()
    working["_window"] = ((end - working[date].dt.normalize()).dt.days // evaluation_days).astype(int)
    working["_weighted_position"] = working[pos] * working[imp]
    grouped = working.groupby([page, "_window"], as_index=False).agg(
        impressions=(imp, "sum"), clicks=(clicks, "sum"),
        weighted_position=("_weighted_position", "sum"))
    grouped = grouped[grouped.impressions >= min_exposure].copy()
    if grouped.empty:
        return {}
    grouped["historical_ctr"] = grouped.clicks / grouped.impressions
    grouped["historical_position"] = grouped.weighted_position / grouped.impressions
    return {url: rows.to_dict("records") for url, rows in grouped.groupby(page)}


# Calculate and rank CTR opportunities using only the selected evaluation window.
def analyze_ctr_opportunities(df, evaluation_days=30, page_type_patterns=None,
                              specialized_types=("product", "category", "article"),
                              minimum_effective_peers=3.0, minimum_historical_impressions=10,
                              preserve_hash_routes=False, url_policy=None):
    policy = url_policy if url_policy is not None else URLPolicy(preserve_hash_routes=preserve_hash_routes)
    validated, _ = filter_urls(validate_pages(df), col("landing_page"), policy)
    training, evaluation, start, end = split_periods(validated, evaluation_days)
    historic_pages = aggregate_pages(training)
    current_pages = aggregate_pages(evaluation)
    bandwidth = estimate_bandwidth(historic_pages[col("position")].to_numpy())
    historic_pages["page_type"] = historic_pages[col("landing_page")].map(
        lambda url: classify_page_type(url, page_type_patterns))
    historical_windows = historical_ctr_columns(training, evaluation_days, minimum_historical_impressions)
    # Site-relative exposure floor by page type; Wilson remains the evidence gate.
    current_pages["page_type"] = current_pages[col("landing_page")].map(
        lambda url: classify_page_type(url, page_type_patterns))
    exposure_floors = {}
    for kind, group in current_pages.groupby("page_type"):
        exposure_floors[kind] = max(1, int(np.floor(np.percentile(group[col("impressions")], 25))))
    rows = []
    for record in current_pages.to_dict("records"):
        page = record[col("landing_page")]
        actual = record[col("ctr")]
        position = record[col("position")]
        impressions = record[col("impressions")]
        clicks = record[col("clicks")]
        page_type = classify_page_type(page, page_type_patterns)
        benchmark = estimate_expected_ctr(page, position, historic_pages, bandwidth)
        reference_model = "general"
        if page_type in specialized_types:
            same_type = historic_pages.loc[historic_pages["page_type"] == page_type]
            # Reuse the original global rank bandwidth so comparisons change only peer composition.
            specialized = estimate_expected_ctr(page, position, same_type, bandwidth)
            if (specialized["benchmark_effective_pages"] >= minimum_effective_peers
                    and math.isfinite(specialized["benchmark_ctr_low"])):
                benchmark = specialized
                reference_model = "same_type"
        windows = historical_windows.get(page, [])
        historical_peak = max((w["historical_ctr"] for w in windows), default=float("nan"))
        historical_minimum = min((w["historical_ctr"] for w in windows), default=float("nan"))
        # Rank comparability is explicitly bounded, not inferred from high CTR alone.
        rank_matched = [w["historical_ctr"] for w in windows
                        if abs(w["historical_position"] - position) <= 2.0]
        historical_best = max(rank_matched, default=float("nan"))
        expected = benchmark["expected_ctr"]
        potential = max(0.0, impressions * expected - clicks) if math.isfinite(expected) else float("nan")
        observed_low, observed_high = wilson_interval(clicks, impressions)
        benchmark_low = benchmark["benchmark_ctr_low"]
        exposure_floor = exposure_floors.get(page_type, 1)
        evidence = (impressions >= exposure_floor and math.isfinite(benchmark_low)
                    and observed_high < benchmark_low)
        status = (classify_opportunity(position, potential, evidence)
                  if math.isfinite(expected) else "insufficient_data")
        rows.append({**record, **benchmark, "page_type": page_type,
                     "reference_model": reference_model,
                     "page_type_exposure_floor": exposure_floor,
                     "historical_peak_ctr": historical_peak,
                     "historical_minimum_ctr": historical_minimum,
                     "best_historical_ctr": historical_best,
                     "ctr_gap": expected - actual if math.isfinite(expected) else float("nan"),
                     "potential_clicks": potential, "observed_ctr_low": observed_low,
                     "observed_ctr_high": observed_high, "evidence_of_gap": evidence,
                     "opportunity_status": status, "evaluation_start": start.date().isoformat(),
                     "evaluation_end": end.date().isoformat(), "evaluation_days": evaluation_days,
                     "training_pages": len(historic_pages),
                     "historical_start": training[col("date")].min().date().isoformat() if not training.empty else None,
                     "historical_end": training[col("date")].max().date().isoformat() if not training.empty else None})
    result = pd.DataFrame(rows)
    if not result.empty:
        result = result.sort_values(["evidence_of_gap", "potential_clicks"], ascending=[False, False], na_position="last")
    return result
