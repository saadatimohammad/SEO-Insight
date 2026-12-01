"""All-page descriptive CTR analysis. Independent of opportunity eligibility.

Rates are proportions (0..1). No current-page observations enter historical peers.
"""
import math
import numpy as np
import pandas as pd

from src.data.schemas import col
from src.analysis.seo_opportunities.ctr.core import (
    validate_pages, split_periods, aggregate_pages, classify_page_type,
    estimate_expected_ctr, estimate_bandwidth,
)
from src.analysis.seo_opportunities.ctr.url_quality import URLPolicy, filter_urls


def analyze_ctr_performance(df, evaluation_days=30, page_type_patterns=None,
                            min_historical_impressions=10, min_peer_count=3,
                            url_policy=None):
    """Return one record per page in the evaluation period, including above-peer pages.

    Historical windows are non-overlapping and aligned to the evaluation boundary.
    Peer rank matches use a +/-2 position tolerance and exclude the target page.
    Missing comparison evidence is represented by NaN, never zero.
    """
    policy = url_policy if url_policy is not None else URLPolicy()
    clean, _ = filter_urls(validate_pages(df), col('landing_page'), policy)
    history, evaluation, start, end = split_periods(clean, evaluation_days)
    current = aggregate_pages(evaluation)
    if current.empty:
        return pd.DataFrame()
    historical = aggregate_pages(history)
    page, imp, clicks, pos, ctr = (col(k) for k in ('landing_page','impressions','clicks','position','ctr'))
    current['page_type'] = current[page].map(lambda x: classify_page_type(x, page_type_patterns))
    historical['page_type'] = historical[page].map(lambda x: classify_page_type(x, page_type_patterns))
    # Anchor every window to the evaluation boundary, not the last observed history row.
    # Discard the oldest incomplete window; never count partial coverage as full length.
    windows = {}
    if not history.empty:
        h = history.copy()
        date = col('date')
        anchor = start - pd.Timedelta(days=1)
        earliest = h[date].min().normalize()
        full_windows = ((anchor - earliest).days + 1) // evaluation_days
        h['_window'] = ((anchor - h[date].dt.normalize()).dt.days // evaluation_days).astype(int)
        h = h.loc[h['_window'] < full_windows]
        if not h.empty:
            h['_weighted_position'] = h[pos] * h[imp]
            grouped = h.groupby([page, '_window'], as_index=False).agg(
                impressions=(imp, 'sum'), clicks=(clicks, 'sum'),
                weighted_position=('_weighted_position', 'sum'))
            grouped = grouped.loc[grouped['impressions'] >= min_historical_impressions].copy()
            if not grouped.empty:
                grouped['historical_ctr'] = grouped['clicks'] / grouped['impressions']
                grouped['historical_position'] = grouped['weighted_position'] / grouped['impressions']
                windows = {url: rows.to_dict('records') for url, rows in grouped.groupby(page)}
    site_imp = float(current[imp].sum())
    site_ctr = float(current[clicks].sum() / site_imp) if site_imp else math.nan
    type_stats = current.groupby('page_type')[[clicks, imp]].sum()
    bandwidth = estimate_bandwidth(historical[pos].to_numpy()) if not historical.empty else None
    # First/last observations in the supplied cleaned history, including evaluation.
    observed_dates = clean.loc[clean[imp] > 0].groupby(page)[col('date')].agg(['min', 'max'])
    records = []
    for row in current.to_dict('records'):
        url, kind, position, actual = row[page], row['page_type'], row[pos], row[ctr]
        historical_rows = windows.get(url, [])
        rates = [w['historical_ctr'] for w in historical_rows]
        rank_rates = [w['historical_ctr'] for w in historical_rows
                      if abs(w['historical_position'] - position) <= 2]
        same = current.loc[(current['page_type'] == kind) & (current[page] != url)]
        same_rank = same.loc[(same[pos] - position).abs() <= 2]
        site_rank = current.loc[(current[page] != url) & ((current[pos] - position).abs() <= 2)]
        same_historical = historical.loc[historical['page_type'] == kind]
        benchmark = estimate_expected_ctr(url, position, same_historical, bandwidth)
        if kind not in ('product', 'category', 'article') or not (math.isfinite(benchmark['expected_ctr']) and
                benchmark['benchmark_effective_pages'] >= min_peer_count):
            benchmark = estimate_expected_ctr(url, position, historical, bandwidth)
            model = 'general' if benchmark['benchmark_effective_pages'] >= min_peer_count else 'insufficient'
        else:
            model = 'same_type'
        expected = benchmark['expected_ctr'] if model != 'insufficient' else math.nan
        def peer_rate(group):
            total = float(group[imp].sum())
            return float(group[clicks].sum() / total) if len(group) >= min_peer_count and total > 0 else math.nan
        type_imp = float(type_stats.loc[kind, imp])
        type_ctr = float(type_stats.loc[kind, clicks] / type_imp) if type_imp else math.nan
        records.append({
            'Pages': url, 'Page Type': kind, 'Clicks': int(row[clicks]),
            'Impressions': int(row[imp]), 'CTR': float(actual), 'Position': float(position),
            'First Seen Date': observed_dates.loc[url, 'min'].date().isoformat(),
            'Last Seen Date': observed_dates.loc[url, 'max'].date().isoformat(),
            'Historical Minimum CTR': min(rates, default=math.nan),
            'Historical Median CTR': float(np.median(rates)) if rates else math.nan,
            'Historical Maximum CTR': max(rates, default=math.nan),
            'Best Rank-Comparable Historical CTR': max(rank_rates, default=math.nan),
            'Valid Historical Windows': len(rates), 'Rank-Comparable Windows': len(rank_rates),
            'CTR Difference vs Historical Median': (actual - float(np.median(rates))) if rates else math.nan,
            'Same-Type CTR': type_ctr, 'CTR Difference vs Same-Type': (actual - type_ctr),
            'Same-Type Rank-Matched Peer CTR': peer_rate(same_rank),
            'CTR Difference vs Site': (actual - site_ctr),
            'Site Rank-Matched Peer CTR': peer_rate(site_rank),
            'Expected CTR (Historical Peers)': expected,
            'CTR Difference vs Expected': (actual - expected) if math.isfinite(expected) else math.nan,
            'Reference Model': model,
        })
    result = pd.DataFrame.from_records(records).sort_values('Impressions', ascending=False).reset_index(drop=True)
    result.attrs.update(evaluation_start=start.date().isoformat(), evaluation_end=end.date().isoformat(),
                        site_ctr=site_ctr, min_historical_impressions=min_historical_impressions,
                        min_peer_count=min_peer_count)
    return result
