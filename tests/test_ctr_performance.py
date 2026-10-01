import math
import pandas as pd
from src.analysis.ctr_performance.core import analyze_ctr_performance


def test_all_pages_including_above_expected():
    rows = []
    for day in pd.date_range('2026-01-01', periods=21):
        for index in range(5):
            rows.append({'landing_page': f'https://example.com/product/{index}', 'date': day,
                         'impressions': 100, 'clicks': 15 if index == 0 else 4,
                         'CTR': .15 if index == 0 else .04, 'avg_position': 3 + index * .1})
    result = analyze_ctr_performance(pd.DataFrame(rows), 7, min_peer_count=1)
    assert len(result) == 5
    high = result.loc[result['Pages'].str.endswith('/0')].iloc[0]
    assert high['CTR'] == .15
    assert high['CTR Difference vs Expected'] > 0
    assert high['Valid Historical Windows'] == 2
    assert math.isclose(high['Historical Median CTR'], .15)
    assert 'Same-Type Rank-Matched Peer Percentile' not in result.columns
    assert high['First Seen Date'] == '2026-01-01'
    assert high['Last Seen Date'] == '2026-01-21'


def test_no_historical_evidence_does_not_create_zero():
    days = pd.date_range('2026-02-01', periods=7)
    data = pd.DataFrame([{'landing_page': 'https://example.com/a', 'date': d,
                          'impressions': 100, 'clicks': 2, 'CTR': .02,
                          'avg_position': 3} for d in days])
    result = analyze_ctr_performance(data, 7)
    assert len(result) == 1
    assert result.iloc[0]['Valid Historical Windows'] == 0
    assert math.isnan(result.iloc[0]['Historical Median CTR'])
    assert math.isnan(result.iloc[0]['Expected CTR (Historical Peers)'])
