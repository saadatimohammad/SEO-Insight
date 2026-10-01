# Architecture and Data Lifecycle

## Data flow

```text
Google Search results
    |
    v
Google Search Console (performance measurements)
    |
    v
Looker Studio (connector, views, exports)
    |
    v
Data Anonymizer (separate utility, before public use)
    |      private URL / keyword mappings: NOT committed
    v
data/raw/data_studio/{site,pages,queries}/
    |
    v
src/data/preparation/pipeline.py
    |-- file discovery and chunked loading
    |-- column normalization and schema checks
    |-- date / numeric validation
    |-- missing-value handling
    |-- duplicate detection and rejected-row tracking
    v
data/processed/{site_clean,pages_clean,queries_clean}.csv
    |
    +--> validation report
    |
    +--> CTR Opportunities report  [pages_clean.csv]
    |
    +--> CTR Performance report    [pages_clean.csv]
```

## Dataset meaning

| Dataset | Typical analytical grain | Prepared artifact | Used by current CTR reports? |
|---|---|---|---|
| Site | Site-level metrics by exported dimensions | `site_clean.csv` | No |
| Pages | Landing-page metrics by exported dimensions | `pages_clean.csv` | Yes |
| Queries | Search-query metrics by exported dimensions | `queries_clean.csv` | No |

**Important:** The exact grain depends on dimensions included in each Looker Studio export. Query and page data are not necessarily directly joinable or additive. Do not sum across exported datasets to derive a single site total.

## Implementation map

- `main.py`: latest shared version reads user report selections, prepares pages, validates, runs selected reports.
- `config/settings.py`: root paths, dataset registry, default chunk size, TOML configuration loading.
- `src/data/preparation/combiner.py`: source file discovery.
- `src/data/preparation/chunk_loader.py`: chunked source reads.
- `src/data/preparation/data_cleaning.py`: standardization, invalid-row separation, missing-value processing.
- `src/data/preparation/pipeline.py`: orchestration, duplicate validation, CSV output and overwrite policy.
- `src/data/validation/validation_report.py`: validation report generation.
- `src/analysis/seo_opportunities/ctr/`: CTR opportunity model, URL filtering, peer benchmark and prioritization.
- `src/analysis/ctr_performance/`: descriptive CTR performance analysis.
- `src/reporting/`: report definitions, formatting and export infrastructure.
- `run_ctr_opportunities.py` and `run_ctr_performance.py`: report runners.

## Why only pages are refreshed by default

The current two CTR reports consume the prepared **pages** dataset. Preparing site and query datasets on every report run adds I/O without changing those reports. The current entry point therefore sets:

```python
required_datasets = ("pages",)
```

`SAVE_OUTPUT=True` and `OVERWRITE=True` mean that **selected** datasets are overwritten. They do **not** mean every file in `data/processed` is automatically refreshed.

This distinction explains why `pages_clean.csv` can have a newer modification date than `site_clean.csv` and `queries_clean.csv`.

## CSV size and memory

CSV does not inherit Excel's worksheet row limit. A 2-million-row CSV can be stored intact. Python can process it in chunks; memory limits still apply to analysis steps that load an entire prepared CSV into a DataFrame. Do not open and save a large processed CSV in Excel.

## Stable anonymization and analytic limitations

URL pseudonyms should remain stable across files and reruns. Keyword pseudonyms should likewise be consistent across all source files. Domain and path formatting should be driven by current anonymizer settings, not by stale mapping strings.

Changing `Query` values to `keyword_000001` preserves grouping and numerical metrics but prevents direct brand-term, search-intent, and lexical analysis. This is a deliberate privacy/analysis trade-off. URL path remapping requires corresponding `page_type_patterns` configuration updates.

## Known version boundaries

The inspected 14 October snapshot had a different `main.py` that refreshed all datasets. The user-shared 16 October `main.py` instead selects reports via `User_Inputs.xlsx` and prepares pages only. The latter is the documented current behavior.

Do not blindly copy `config.toml` keys or runner signatures from the snapshot into the live project. This documentation intentionally does not claim that every live module was inspected after the latest modifications.
