import pandas as pd
from src.analysis.seo_opportunities.ctr.core import (
    analyze_ctr_opportunities, classify_page_type, remove_fragment_urls,
)


def test_fragments_removed_without_aggregation():
    df = pd.DataFrame({"landing_page": ["https://x.com/mag/a/", "https://x.com/mag/a/#h"],
                       "date": ["2026-01-01"] * 2, "impressions": [100, 1000],
                       "clicks": [10, 0], "avg_position": [3, 3], "CTR": [.1, 0]})
    result = remove_fragment_urls(df)
    assert len(result) == 1 and result.iloc[0]["impressions"] == 100


def test_hash_routes_optional():
    df = pd.DataFrame({"landing_page": ["https://x.com/#/product/1", "https://x.com/a/#h"]})
    assert len(remove_fragment_urls(df)) == 0
    assert len(remove_fragment_urls(df, preserve_hash_routes=True)) == 1


def test_page_types():
    assert classify_page_type("https://x.com/product/123") == "product"
    assert classify_page_type("https://x.com/category/abc") == "category"
    assert classify_page_type("https://x.com/mag/article") == "article"
    assert classify_page_type("https://x.com/") == "other"


def test_no_same_type_peers_falls_back_to_general():
    rows = []
    for url, day, imp, click in [("https://x.com/product/a", "2026-01-01", 100, 5),
                                  ("https://x.com/mag/a", "2026-01-01", 100, 10),
                                  ("https://x.com/mag/b", "2026-01-01", 100, 10),
                                  ("https://x.com/product/a", "2026-02-01", 100, 1)]:
        rows.append({"landing_page": url, "date": day, "impressions": imp,
                     "clicks": click, "CTR": click / imp, "avg_position": 4.0})
    result = analyze_ctr_opportunities(pd.DataFrame(rows), 7)
    assert result.iloc[0]["reference_model"] == "general"
