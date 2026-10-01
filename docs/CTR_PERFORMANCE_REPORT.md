# CTR Performance Analysis (independent all-pages export)

Run `python run_ctr_performance.py` from the project root after preparing the cleaned pages dataset. Output: `reports/ctr_performance/ctr_performance_analysis.xlsx`. The original `run_ctr_opportunities.py` and its output are unchanged.

- All evaluation-period pages with impressions > 0 are included, whether above or below the historical peer estimate.
- CTRs are ratios of total clicks to total impressions; position is impression-weighted.
- Historical windows are consecutive, non-overlapping, and aligned to the evaluation start. The oldest incomplete calendar window is excluded. A page need not have impressions every day to be summarized; the historical exposure floor is retained.
- Peer comparison metrics on current pages exclude the target URL and require at least `min_peer_count` other pages. The overall same-type CTR and site CTR are descriptive aggregate rates and include the target page; do not treat these as independent causal benchmarks.
- Rank-matched current peer comparisons use +/-2 positions; percentile means percentage of matched peers with lower CTR (ties do not count as lower). These are descriptive, not significance tests.
- `Expected CTR (Historical Peers)` is the pre-existing peer estimator, using product/category-specific reference with general fallback, with an evidence-count requirement. It is not the proposed future model combining own-page history.
- `CTR vs ... (pp)` fields are percentage-point differences, not relative percentage changes.
- Unavailable estimates are blank. This release does not yet implement conservative minimum improvement or redesign the original opportunity engine.
- The first release uses the existing simple one-sheet Excel exporter. Future iterations may add documentation/summary sheets without altering the core analysis.

## Reporting glossary update

- `ctr_performance_analysis.xlsx` contains `All Pages` and `Methodology & Glossary`.
- The glossary enumerates every `All Pages` field with meaning, calculation, and interpretation/limitations.
- `ctr_opportunities.xlsx` contains `Summary`, `Opportunities`, `Mobile Opportunities`, `Desktop Opportunities`, and `Methodology & Glossary`; the redundant `Opportunity Details` sheet is removed.
- No expected-CTR model, eligibility, or prioritization formula was changed by this reporting-only update.
