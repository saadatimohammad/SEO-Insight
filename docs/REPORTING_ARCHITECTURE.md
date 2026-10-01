# Reporting architecture (13 October 2026)

## Purpose

SEO calculations and report presentation are separate. The CTR analysis produces numerical values. The reporting layer renders those values without recomputing the SEO model.

## Where to change things

| Change | File |
|---|---|
| Global Excel header, hyperlink, and sizing styles | `src/reporting/styles.py` |
| Default Excel appearance settings | `config/reporting.toml` |
| CTR sheet names, column order, and column types | `src/reporting/definitions/ctr_opportunities.py` |
| CTR-specific Summary, glossary text, and data-field mapping | `src/analysis/seo_opportunities/ctr/reporting.py` |
| Generic Excel workbook and section writing | `src/reporting/exporters/excel.py` |
| Shared display conversions, including readable Persian URLs | `src/reporting/formatters.py` |
| Data contracts for new reports | `src/reporting/schemas.py` |
| Actual CTR and historical window computations | `src/analysis/seo_opportunities/ctr/core.py` |

## Adding a new report

1. Keep its analytical calculations in `src/analysis/`.
2. Define its columns and sheets in a new `src/reporting/definitions/<report>.py`.
3. Map its analysis data to report records in a small adapter. Do not put calculations in the Excel exporter.
4. Use `excel_report()` from `src/reporting/engine.py` and the shared table/section writer.
5. Add a small contract test for sheet names, data formats, and links.

## Future outputs

`src/reporting/exporters/csv.py`, `parquet.py`, `database.py`, and `api.py` are placeholders only. They contain no functional export code and are not imported by the current execution path. Power BI, Tableau, and Looker Studio can consume appropriate future structured exports. The final styled Excel workbook is not intended as the authoritative BI data source.

## CTR report contract

- `Summary`: current clicks and aggregate CTR across the reported pages; identified potential extra clicks; illustrative clicks and opportunity-adjusted CTR; opportunity counts by page type, then the count of pages in this report.
- `Opportunities`: Pages, Expected CTR, Potential Extra Clicks, Clicks, Impressions, CTR, Position.
- `Opportunity Details`: Pages, CTR, SEO Benchmark CTR, Expected CTR, Historical Minimum CTR, Historical Peak CTR, Best Historical CTR Performance.
- Device sheets: independent, same action-table column contract; empty if no device data or insufficient evidence.
- `Methodology & Glossary`: definitions, methodology, data scope, coverage details and SISTRIX source, with five blank rows between sections.
- Excel exports are deliberately plain: no frozen panes, filters, or structured Excel Tables. Headers are bold and unfilled, and page URLs are clickable.
- The summary's `Opportunities in This Report` counts selected pages, not all eligible opportunities. The latter and the 80% selection rule are documented in methodology.
- `Opportunity-Adjusted CTR` is computed using the rounded selected extra-click total displayed in the summary. It is **not** the weighted average of the raw per-page expected CTRs. This is a retrospective scenario, not a forecast.

Historical minimum and peak use the same qualified, nonoverlapping, evaluation-length historical windows; neither requires comparable rank. The rank-comparable historical best retains its separate criterion. These fields are descriptive and do not change eligibility.

## Running

```powershell
python -m pytest -q
python run_ctr_opportunities.py
```

Prepared `data/processed` files must be present for full execution. If those inputs have not changed, there is no need to rerun `main.py` merely because reporting code changed.

## Limitations

- Excel width estimation is based on text length; Excel may display some fonts differently.
- URL text is decoded for readability while hyperlink targets preserve the source URL.
- Canonical-key collisions are audited but never silently aggregated.
- The source ZIP does not include the complete raw/processed site-specific datasets, so full-site totals must be verified locally.
