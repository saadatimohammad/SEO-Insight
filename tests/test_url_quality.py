import pandas as pd
from src.analysis.seo_opportunities.ctr.url_quality import URLPolicy, inspect_url, filter_urls


def test_fragment_and_invalid_urls_removed_without_metric_merging():
    frame = pd.DataFrame({'landing_page': ['https://a.com/x', 'https://a.com/x#heading', 'not-a-url'],
                          'impressions': [10, 1000, 999]})
    cleaned, audit = filter_urls(frame)
    assert cleaned.impressions.sum() == 10
    assert audit['excluded_by_reason'] == {'fragment_url': 1, 'invalid_url': 1}


def test_normalization_only_creates_keys_not_merges():
    policy = URLPolicy(normalize_www=True, normalize_scheme=True, normalize_trailing_slash=True)
    frame = pd.DataFrame({'landing_page': ['http://www.a.com/X/', 'https://a.com/X'],
                          'impressions': [10, 20]})
    cleaned, audit = filter_urls(frame, policy=policy)
    assert len(cleaned) == 2
    assert audit['canonical_key_collisions'] == 1
    assert inspect_url('https://a.com/X', policy)[0] != inspect_url('https://a.com/x', policy)[0]


def test_tracking_and_content_params_are_distinct():
    policy = URLPolicy(strip_tracking_params=True)
    assert inspect_url('https://a.com/p?utm_source=x&page=2', policy)[0] == 'https://a.com/p?page=2'
    assert inspect_url('https://a.com/p?page=3', policy)[0] != 'https://a.com/p?page=2'


def test_hash_route_opt_in():
    assert inspect_url('https://a.com/#/products')[1] == 'fragment_url'
    assert inspect_url('https://a.com/#/products', URLPolicy(preserve_hash_routes=True))[1] is None
