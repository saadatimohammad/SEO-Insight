# CTR Performance Report

**English** | [فارسی](CTR_PERFORMANCE_REPORT.fa.md) | [Deutsch](CTR_PERFORMANCE_REPORT.de.md)

## 1. Purpose

The CTR Performance report provides a comprehensive view of page-level organic search performance.

Unlike the CTR Opportunities report, which identifies and prioritizes eligible optimization opportunities, the CTR Performance report includes all valid pages with positive impressions during the evaluation period.

The report helps SEO specialists and digital marketing teams answer questions such as:

- How is each page currently performing?
- How does current CTR compare with historical performance?
- How does a page perform relative to comparable pages?
- Is current CTR above or below statistical expectations?
- How does current performance compare with machine learning estimates?
- Is sufficient historical and comparative information available?

The report supports performance investigation rather than automatic opportunity selection.

## 2. Input Data

The analysis uses prepared daily page-level Google Search Console data.

```text
data/processed/pages_clean.csv
```

The primary input fields are:

| Field | Description |
|---|---|
| Landing page | Website page URL |
| Date | Observation date |
| Impressions | Search result impressions |
| Clicks | Organic search clicks |
| Average position | Average reported search position |

The analysis applies data validation and URL quality filtering before calculating page-level performance metrics.

## 3. Evaluation Period

The evaluation period is configured through:

```text
User_Inputs.xlsx
```

The supported analysis period ranges from 7 to 90 days.

The evaluation period ends on the latest available date in the eligible dataset.

Earlier observations are used for historical comparisons and statistical reference estimation.

Machine learning training uses observations preceding the evaluation period.

The same evaluation period is used by the CTR Opportunities and CTR Performance workflows during standard application execution.

## 4. Page Inclusion

The report includes valid pages with positive impressions during the evaluation period.

Pages are included regardless of whether their observed CTR is:

- Above the statistical reference.
- Below the statistical reference.
- Above historical performance.
- Below historical performance.
- Above the machine learning estimate.
- Below the machine learning estimate.

The report does not apply the combined opportunity eligibility thresholds. The three user-selectable thresholds (`minimum_potential_clicks_absolute`, `minimum_potential_clicks_ratio`, and `minimum_ctr_improvement`) affect the primary CTR Opportunities analysis, not the performance report. Changing them does not filter performance pages or alter their reference estimates.

Consequently, pages with insufficient potential additional clicks, small CTR gaps, or positions outside the opportunity selection range can still appear in the performance report.

Unavailable comparison estimates are represented by blank cells rather than zero values.

## 5. Current Performance Metrics

Daily observations are aggregated at page level.

### Total Impressions

```text
Total Impressions =
    Sum(Daily Impressions)
```

### Total Clicks

```text
Total Clicks =
    Sum(Daily Clicks)
```

### Observed CTR

```text
Observed CTR =
    Total Clicks / Total Impressions
```

CTR is calculated from aggregated clicks and impressions rather than by averaging daily CTR values.

### Average Search Position

```text
Average Position =
    Sum(Daily Position × Daily Impressions)
    / Total Impressions
```

Impression weighting ensures that observations with greater search exposure have greater influence on the aggregated position.

A lower numerical search position generally represents a higher ranking.

## 6. Page Classification

Pages are classified using configurable URL patterns.

The supported page types are:

- Product
- Category
- Article
- Other

Page classification enables comparisons between pages with potentially similar search behavior.

The classification rules are configured in:

```text
config/config.toml
```

Users should adapt the URL patterns to their website structure.

## 7. Historical Performance Analysis

Historical performance is evaluated using consecutive, non-overlapping historical windows.

Each historical window has the same calendar length as the selected evaluation period.

The windows are anchored backward from the beginning of the evaluation period.

For example, with a 30-day evaluation period:

```text
Older History
      |
      v
Historical Window 3
      |
Historical Window 2
      |
Historical Window 1
      |
Evaluation Period
```

The evaluation period does not overlap with these historical windows.

### 7.1 Complete Historical Windows

The oldest incomplete calendar window is excluded.

This prevents a shorter historical period from being treated as equivalent to a complete evaluation-length period.

A complete calendar window does not require every individual page to have observations on every day.

### 7.2 Minimum Historical Exposure

A page's historical window must satisfy the configured minimum impression requirement.

The default minimum is 10 impressions per historical window.

This requirement reduces the influence of historical observations with very limited exposure.

It does not guarantee statistical reliability.

### 7.3 Historical Window CTR

For each valid historical window:

```text
Historical Window CTR =
    Window Clicks / Window Impressions
```

The historical position is calculated using impression weighting.

### 7.4 Historical Minimum CTR

The lowest CTR among the page's valid historical windows.

```text
Historical Minimum CTR =
    Minimum(Valid Historical Window CTRs)
```

### 7.5 Historical Median CTR

The median CTR among the page's valid historical windows.

```text
Historical Median CTR =
    Median(Valid Historical Window CTRs)
```

This metric describes typical historical window performance.

It is not the impression-weighted CTR of all historical observations combined.

### 7.6 Historical Maximum CTR

The highest CTR among the page's valid historical windows.

```text
Historical Maximum CTR =
    Maximum(Valid Historical Window CTRs)
```

The historical maximum represents previously observed performance.

It does not establish that the same CTR can be achieved again.

### 7.7 Best Rank-Comparable Historical CTR

Historical windows are considered rank-comparable when their average search position differs from the current average position by no more than two positions.

```text
Absolute(
    Historical Position - Current Position
) <= 2
```

The highest CTR among these valid rank-comparable historical windows is reported.

This provides a historical reference that partially controls for differences in ranking position.

It does not control for changes in query composition, competition, or search result features.

### 7.8 Historical Window Counts

Two supporting fields describe the availability of historical evidence:

| Field | Description |
|---|---|
| Valid Historical Windows | Number of historical windows satisfying the minimum impression requirement |
| Rank-Comparable Windows | Number of valid historical windows within the rank similarity tolerance |

The rank-comparable windows are a subset of the valid historical windows.

## 8. Page Observation Dates

The report includes the first and last observed dates for each page.

### First Seen Date

The earliest date on which the page received positive impressions in the supplied eligible dataset.

### Last Seen Date

The latest date on which the page received positive impressions in the supplied eligible dataset.

These dates describe the available dataset.

They do not necessarily represent:

- Page publication date.
- First Google indexing date.
- Last Google indexing date.
- Page removal date.

## 9. Current Peer Comparisons

The report provides descriptive comparisons against other pages during the same evaluation period.

These comparisons are separate from the historical statistical CTR estimation method.

### 9.1 Same-Type CTR

The aggregate CTR of all analyzed pages belonging to the same page type.

```text
Same-Type CTR =
    Total Same-Type Clicks
    / Total Same-Type Impressions
```

The target page is included in this aggregate.

The calculation does not control for ranking position.

### 9.2 Same-Type Rank-Matched Peer CTR

This metric compares the target page with other pages of the same type and similar ranking positions.

The peer selection requirements are:

- Same page type.
- Average position within two positions of the target.
- Target page excluded.
- Minimum required number of peer pages.

The reference CTR is calculated as:

```text
Peer CTR =
    Total Peer Clicks
    / Total Peer Impressions
```

The default minimum number of peer pages is three.

When insufficient peers are available, the estimate remains unavailable.

### 9.3 Site Rank-Matched Peer CTR

This metric compares the target page with other analyzed pages across all page types.

The requirements are:

- Average position within two positions of the target.
- Target page excluded.
- Minimum required number of peer pages.

The CTR is calculated from aggregated peer clicks and impressions.

This broader comparison provides additional context when same-type comparisons are limited.

### 9.4 Overall Site CTR

The overall CTR reference is calculated from all analyzed pages.

```text
Site CTR =
    Total Analyzed Page Clicks
    / Total Analyzed Page Impressions
```

The target page is included.

This reference represents page-aggregated search performance and may differ from property-level Google Search Console CTR.

It is not adjusted for ranking position or page type.

## 10. CTR Estimation Methods

The report provides three separate reference CTR estimates.

| Method | Report Column |
|---|---|
| Statistical | Expected CTR (Historical Peers) |
| Historical | Historical Expected CTR |
| Machine Learning | ML Expected CTR |

These estimates are displayed independently.

Unlike the CTR Opportunities report, the performance report does not select the lowest eligible estimate as a final optimization target.

### 10.1 Statistical Expected CTR

The statistical method estimates reference CTR using other pages from the historical dataset.

The calculation uses:

- Historical peer CTR.
- Historical impression volume.
- Ranking position similarity.
- Gaussian kernel weighting.
- Effective peer sample size.

The target page is excluded from its own historical peer reference.

For product, category, and article pages, the system attempts to use a same-type historical reference.

A broader reference is used when the specialized reference does not provide a valid estimate with sufficient effective peer support.

The performance report does not require the statistical evidence-of-gap criterion used for opportunity eligibility.

A statistical estimate can therefore be displayed even when the page does not qualify as a statistical opportunity.

### 10.2 Reference Model

The Reference Model field identifies the statistical reference used.

| Value | Meaning |
|---|---|
| `same_type` | Historical reference based on comparable pages of the same type |
| `general` | Broader historical reference across page types |
| `insufficient` | Insufficient effective peer support |

The default minimum effective peer sample size is three.

Effective peer sample size accounts for the distribution of statistical weights and is not necessarily equal to the number of available peer pages.

### 10.3 Historical Expected CTR

The historical estimation method uses rolling page-level CTR from the preceding 84 calendar days.

For each daily evaluation observation:

```text
Historical CTR =
    Historical Clicks / Historical Impressions
```

The current observation is excluded from its own historical reference.

When page-specific historical CTR is unavailable, the method falls back to:

1. Historical CTR of the corresponding page type.
2. Overall historical CTR.

The fallback references use data preceding the evaluation period.

Daily historical estimates are aggregated using evaluation-period impressions as weights.

```text
Historical Expected CTR =
    Sum(Daily Historical CTR × Daily Impressions)
    / Sum(Daily Impressions)
```

This estimate is different from the historical minimum, median, maximum, and best rank-comparable CTR metrics.

Those descriptive metrics use separate non-overlapping evaluation-length windows.

### 10.4 Machine Learning Expected CTR

The machine learning method uses the selected production model:

```text
HistGradientBoostingRegressor
```

The model estimates daily CTR using current observation features and historical rolling features.

Historical feature windows:

- 28 calendar days.
- 84 calendar days.
- 182 calendar days.
- 364 calendar days.

Daily estimates are converted into expected clicks and aggregated at page level.

```text
ML Expected CTR =
    Sum(Daily Expected Clicks)
    / Covered Impressions
```

The model estimates CTR under observed conditions.

It does not predict the causal impact of a specific SEO intervention.

Detailed machine learning methodology is available in:

[Machine Learning](MACHINE_LEARNING.md)

## 11. Machine Learning Coverage

Machine learning coverage describes the proportion of evaluation-period impressions represented by available model estimates.

### 11.1 ML Impression Coverage

```text
ML Impression Coverage =
    ML Covered Impressions
    / Total Evaluation Impressions
```

Interpretation:

| Coverage | Meaning |
|---|---|
| 100% | All evaluation impressions are represented |
| Between 0% and 100% | Only part of the evaluation impressions is represented |
| 0% | No evaluation impressions are represented |

Coverage is not a measure of model accuracy.

### 11.2 ML Actual CTR

When machine learning coverage is incomplete, the observed CTR of the covered observations may differ from the observed CTR of the entire evaluation period.

The report therefore provides a separate ML Actual CTR field.

```text
ML Actual CTR =
    Covered Actual Clicks
    / Covered Impressions
```

This ensures that observed and estimated CTR are compared over the same observation scope.

### 11.3 CTR Difference vs ML

```text
CTR Difference vs ML =
    ML Actual CTR - ML Expected CTR
```

Using the covered observed CTR avoids comparing a partial model estimate with an incompatible full-period observed CTR.

## 12. CTR Difference Metrics

The performance report provides signed differences between observed CTR and reference CTR values.

The general calculation is:

```text
CTR Difference =
    Observed CTR - Reference CTR
```

Interpretation:

| Difference | Meaning |
|---|---|
| Positive | Observed CTR is above the reference |
| Zero | Observed CTR equals the reference |
| Negative | Observed CTR is below the reference |

For machine learning comparisons, ML Actual CTR is used instead of the full-period observed CTR.

### Percentage Points

CTR differences represent absolute differences between rates.

For example:

```text
Observed CTR = 2.0%
Reference CTR = 3.5%

CTR Difference = -1.5 percentage points
```

This is not a relative difference of -1.5%.

Although Excel displays these fields using percentage formatting, their analytical interpretation is in percentage points.

### Difference from Opportunity Gap

The performance report and opportunity report use different subtraction directions.

Performance report:

```text
Observed CTR - Reference CTR
```

Opportunity analysis:

```text
Expected CTR - Observed CTR
```

A negative performance difference can therefore correspond to a positive opportunity gap.

However, a negative performance difference alone does not establish opportunity eligibility.

## 13. Report Output

The generated Excel workbook is stored at:

```text
reports/ctr_performance/ctr_performance_analysis.xlsx
```

The workbook supports three report languages:

| Language Code | Language |
|---|---|
| `en` | English |
| `de` | German |
| `fa` | Persian |

The report language is selected using `report_language` in `User_Inputs.xlsx`, with the shared reporting configuration providing a fallback when the workbook parameter is absent or blank.

The output directory and workbook filename remain unchanged across languages.

Generating the report in another language replaces the existing workbook at the same output path.

The workbook contains two worksheets. The following table uses their English reference names:

| Worksheet | Purpose |
|---|---|
| All Pages | Page-level performance metrics and reference estimates |
| Methodology & Glossary | Field definitions, calculations, interpretation, and analytical context |

Worksheet names and user-facing report content are localized according to the selected language.

Localization does not change the analytical scope, report structure, or calculated results.

## 14. Complete Column Reference

The All Pages worksheet contains the following 28 columns.

The column names below are the English reference labels used throughout this technical documentation.

Displayed column titles are translated into the selected report language.

Column order, internal field identifiers, analytical definitions, and numerical values remain unchanged.

Categorical values in the Page Type and Reference Model columns are also localized. English reports preserve the original English categorical values.

| No. | Column | Description |
|---:|---|---|
| 1 | Pages | Landing page URL |
| 2 | Position | Impression-weighted evaluation-period position |
| 3 | Impressions | Total evaluation-period impressions |
| 4 | Clicks | Total evaluation-period clicks |
| 5 | CTR | Observed evaluation-period CTR |
| 6 | Expected CTR (Historical Peers) | Statistical reference CTR |
| 7 | Historical Expected CTR | Rolling historical reference CTR |
| 8 | ML Expected CTR | Machine learning reference CTR |
| 9 | Page Type | URL-based page classification |
| 10 | First Seen Date | Earliest observed date with positive impressions |
| 11 | Last Seen Date | Latest observed date with positive impressions |
| 12 | Historical Minimum CTR | Lowest valid historical window CTR |
| 13 | Historical Median CTR | Median valid historical window CTR |
| 14 | Historical Maximum CTR | Highest valid historical window CTR |
| 15 | Best Rank-Comparable Historical CTR | Highest valid historical CTR at a similar ranking position |
| 16 | Valid Historical Windows | Number of qualified historical windows |
| 17 | Rank-Comparable Windows | Number of qualified rank-comparable windows |
| 18 | Same-Type CTR | Aggregate CTR of all analyzed pages of the same type |
| 19 | CTR Difference vs Same-Type | Observed CTR minus same-type CTR |
| 20 | Same-Type Rank-Matched Peer CTR | CTR of other same-type pages with similar positions |
| 21 | Site Rank-Matched Peer CTR | CTR of other analyzed pages with similar positions |
| 22 | CTR Difference vs Site | Observed CTR minus overall analyzed page CTR |
| 23 | Reference Model | Statistical reference model used |
| 24 | CTR Difference vs Expected | Observed CTR minus statistical expected CTR |
| 25 | ML Actual CTR | Observed CTR of machine learning-covered observations |
| 26 | CTR Difference vs ML | ML Actual CTR minus ML Expected CTR |
| 27 | ML Impression Coverage | Share of impressions covered by ML estimates |
| 28 | CTR Difference vs Historical Median | Observed CTR minus historical median CTR |

The report is sorted by evaluation-period impressions in descending order.

This ordering provides an exposure-oriented overview rather than an optimization priority ranking.

## 15. Methodology and Glossary

The Methodology & Glossary worksheet provides information about:

- Evaluation start and end dates.
- Evaluation period length.
- Historical window construction.
- Minimum historical impression requirements.
- Ranking similarity tolerance.
- Minimum peer requirements.
- Analytical context.
- Report field definitions.
- Metric calculations.
- Interpretation and limitations.

The glossary allows users to interpret the report without reading the underlying Python implementation.

### 15.1 Localized Methodology and Glossary

The methodology worksheet is generated in the selected report language.

Localized content includes:

- Worksheet and section headings.
- Analysis overview labels.
- Descriptive overview values.
- Column dictionary titles.
- Metric definitions.
- Calculation descriptions.
- Interpretation guidance.
- Reading notes.
- Unavailable-value messages.

Stable internal section identifiers are retained during glossary preparation.

Evaluation dates displayed in the analytical overview use the language-specific date representation.

Numerical analytical values and metric definitions remain equivalent across languages.

## 16. Excel Formatting

The report uses the shared Excel reporting infrastructure.

Formatting includes:

- Clickable page URL hyperlinks.
- Integer display for clicks and impressions.
- One-decimal percentage display for CTR metrics.
- Percentage formatting for coverage and rate differences.
- Automatic column width calculation.
- Blank cells for unavailable comparison values.

### 16.1 Language-Specific Presentation

The shared reporting infrastructure applies language-specific presentation settings.

English and German reports use left-to-right worksheet direction.

Persian reports use right-to-left worksheet direction.

The reporting layer also supports language-specific date presentation.

First Seen Date and Last Seen Date values are preserved as native Excel-compatible dates. ISO date strings are converted into Python date objects before export.

Numerical values remain numerical rather than being converted into translated text.

Unavailable comparison estimates remain blank cells in every supported language.

Page URLs and hyperlink destinations remain unchanged.

Display rounding does not change the underlying analytical calculations.

The reporting layer is responsible for presentation rather than CTR model estimation.

Additional information is available in:

[Reporting Architecture](REPORTING_ARCHITECTURE.md)

## 17. Execution

### Standard Application Workflow

Run the main application from the project root:

```bash
python main.py
```

Enable the CTR Performance report and its Excel export in `User_Inputs.xlsx`.

Select the desired `report_language` in the `Input Parameters` worksheet of `User_Inputs.xlsx` and save the workbook before execution.

The same shared language configuration is used by the CTR Performance and CTR Opportunities reports.

During standard application execution:

1. The required page dataset is prepared.
2. A data validation report is generated.
3. Historical and machine learning estimates are calculated.
4. Page-level predictions are passed to the performance analysis.
5. Report definitions, categorical values, and glossary content are localized.
6. The Excel workbook is generated using the selected language.

When both CTR reports are selected, the historical and machine learning predictions are shared between the two workflows.

This avoids unnecessary duplicate model training.

### Independent Execution

The report can also be generated directly:

```bash
python run_ctr_performance.py
```

Independent execution requires an existing prepared page dataset.

The standalone runner reads `User_Inputs.xlsx` and resolves the report language using the same override and fallback rules as the standard application workflow.

No separate language argument is required.

If shared predictions are not supplied, the runner invokes the machine learning workflow to generate the required estimates.

The standalone runner does not replace the raw-data preparation workflow.

## 18. Configuration

The primary analytical settings are available in:

```text
config/config.toml
```

The performance analysis uses settings from the `ctr_opportunities` configuration section.

Relevant settings include:

| Setting | Default | Purpose |
|---|---:|---|
| `minimum_historical_impressions` | 10 | Minimum exposure for a valid historical window |
| `minimum_effective_peers` | 3 | Minimum peer support used by the performance runner |
| `page_type_patterns` | Website-specific | Page classification |
| `url_quality` | Configured policy | URL quality filtering |

The performance runner uses the peer-support setting as an integer minimum for descriptive peer counts and statistical effective peer support.

These two measures have different analytical meanings.

The rank similarity tolerance of two positions is implemented in the performance analysis.

The evaluation period is controlled through:

```text
User_Inputs.xlsx
```

The Excel appearance is configured through:

```text
config/reporting.toml
```

### 18.1 Report Language Configuration

Set `report_language` in column B of the `Input Parameters` worksheet in `User_Inputs.xlsx`.

| Value | Language |
|---|---|
| `en` | English |
| `de` | German |
| `fa` | Persian |

The supplied workbook defaults to English. Language codes are normalized to lowercase and validated against installed translation catalogs.

The effective configuration is created by `get_effective_config()` in `config/settings.py`, without modifying the original developer configuration. The language is then resolved by `get_report_language()`.

The resolution order is:

1. Valid, nonblank `report_language` in `User_Inputs.xlsx`.
2. `reporting.report_language` in `config/config.toml`.
3. Legacy `ctr_opportunities.report_language` in `config/config.toml`.
4. Default language (`en`).

For example, the developer fallback is:

```toml
[reporting]
report_language = "en"
```

A missing or blank workbook language parameter preserves the configuration fallback, including compatibility with older workbooks. A nonblank invalid or unavailable language raises a user input validation error rather than silently falling back.

The language setting controls report presentation only. It does not modify analytical configuration, page inclusion, historical windows, statistical estimates, or machine learning predictions.

The three opportunity thresholds exposed in the workbook are not used to filter the performance report. Technical peer-support, historical exposure, URL quality, and page classification settings remain in `config/config.toml`.

## 19. Example Interpretation

Consider a page with the following performance:

| Metric | Value |
|---|---:|
| Impressions | 10,000 |
| Clicks | 200 |
| Observed CTR | 2.0% |
| Historical Median CTR | 2.8% |
| Historical Expected CTR | 3.0% |
| Statistical Expected CTR | 3.5% |
| ML Expected CTR | 3.2% |
| ML Actual CTR | 2.0% |
| ML Impression Coverage | 100% |

The page currently performs below all three estimated reference CTR values.

Its difference from the statistical reference is:

```text
2.0% - 3.5% = -1.5 percentage points
```

Its difference from the machine learning reference is:

```text
2.0% - 3.2% = -1.2 percentage points
```

These results suggest that the page may deserve further investigation.

However, the performance report does not establish whether the page satisfies all opportunity eligibility requirements.

The CTR Opportunities report performs that additional assessment.

## 20. Business Applications

The CTR Performance report supports activities such as:

- Monitoring page-level search performance.
- Investigating declining CTR.
- Identifying pages performing above historical references.
- Comparing product, category, and article performance.
- Investigating differences between statistical and machine learning estimates.
- Reviewing the availability of historical evidence.
- Examining pages excluded from the opportunity report.
- Supporting broader SEO performance audits.

The report provides analytical context rather than prescribing specific SEO changes.

## 21. Relationship with the CTR Opportunities Report

The two reports serve complementary purposes.

| Characteristic | CTR Performance | CTR Opportunities |
|---|---|---|
| Primary purpose | Performance investigation | Opportunity identification |
| Main page scope | All valid evaluated pages | Eligible opportunities |
| Historical descriptive metrics | Comprehensive | Supporting analysis |
| Statistical reference | Yes | Yes |
| Rolling historical estimate | Yes | Yes |
| Machine learning estimate | Yes | Yes |
| Opportunity eligibility filtering | No | Yes |
| Combined minimum estimate selection | No | Yes |
| Additional click prioritization | No | Yes |
| Cumulative opportunity coverage | No | Yes |
| Primary sorting | Impressions | Potential additional clicks |

The CTR Performance report provides broader analytical context.

The CTR Opportunities report converts selected analytical estimates into an actionable prioritization of potential improvements.

Neither report guarantees that the estimated improvements will be achieved.

## 22. Limitations

- CTR comparisons are observational rather than causal.
- Historical performance may not be reproducible.
- Historical windows may contain different query compositions and search conditions.
- Rank matching does not control for every factor affecting CTR.
- Same-type and overall site aggregate CTR include the target page.
- Minimum peer requirements do not guarantee statistically reliable comparisons.
- Statistical estimates displayed in the performance report do not necessarily satisfy opportunity evidence requirements.
- Machine learning estimates may reproduce existing underperformance.
- Full impression coverage does not guarantee prediction accuracy.
- Page-level data does not fully represent query-level search intent.
- Search result features and competitor behavior are not explicitly modeled.
- Different Search Console aggregation levels may produce different totals.
- First and last observed dates do not establish publication or indexing dates.
- The report does not directly measure conversions, revenue, or profit.

A page performing below a reference should be investigated in its broader SEO and business context.

## 23. Implementation Reference

| File | Responsibility |
|---|---|
| `run_ctr_performance.py` | Performance analysis orchestration and Excel export |
| `src/analysis/ctr_performance/core.py` | Page aggregation, historical windows, and peer comparisons |
| `src/analysis/seo_opportunities/ctr/core.py` | Shared CTR aggregation and statistical estimation |
| `src/analysis/seo_opportunities/ctr/url_quality.py` | URL quality filtering |
| `src/analysis/machine_learning/prediction.py` | Historical and machine learning estimation |
| `run_ctr_ml.py` | Machine learning workflow orchestration |
| `src/reporting/definitions/ctr_performance.py` | Canonical report columns, formatting types, and glossary |
| `src/reporting/definitions/performance_localization.py` | Localized report definitions, categorical records, dates, and glossary content |
| `src/presentation/localization.py` | Shared translation lookup and language-specific presentation |
| `src/user_inputs/manager.py` | Workbook input parsing and validation |
| `config/settings.py` | Effective configuration overrides and shared report language resolution |
| `src/reporting/exporters/excel.py` | Excel workbook generation |
| `src/reporting/styles.py` | Shared Excel styling and column sizing |
| `config/config.toml` | Analytical configuration |
| `config/reporting.toml` | Reporting configuration |

## 24. Testing

The performance analysis and shared analytical infrastructure are covered by automated tests.

Relevant test areas include:

- Page-level aggregation.
- Historical window construction.
- Minimum historical exposure.
- Rank-comparable historical windows.
- Peer selection.
- Target page exclusion.
- Statistical reference estimation.
- Missing comparison values.
- Machine learning prediction integration.
- Impression coverage.
- Report column definitions.
- Excel formatting.
- Shared report language configuration.
- Legacy language configuration compatibility.
- Workbook language overrides and configuration fallback.
- Validation of optional workbook settings.
- Consistent settings propagation through standard and standalone execution.
- Language normalization and validation.
- Performance report localization.
- Localized report definitions and categorical values.
- Localized methodology and glossary content.
- Preservation of numerical values and native date values.
- Language-specific Excel presentation.

Dedicated localization test files include:

| Test File | Responsibility |
|---|---|
| `tests/test_localization.py` | Shared localization infrastructure |
| `tests/test_report_language_config.py` | Language configuration, precedence, and validation |
| `tests/test_performance_localization.py` | Performance report localization |
| `tests/test_excel_localization.py` | Localized Excel export and data preservation |
| `tests/test_user_input_overrides.py` | Workbook input validation, override precedence, and fallback |
| `tests/test_user_input_integration.py` | Settings propagation through standard and standalone runners |

Run the complete project test suite using:

```bash
python -m pytest -q
```

The latest recorded complete project test run reported 1,001 passed tests and 7 passed subtests.

### 24.1 User Input Configuration Validation

Three executions using the same real-world dataset and 30-day evaluation period were performed after implementing workbook overrides.

| Setting or result | Initial run | Modified settings | Restored settings |
|---|---:|---:|---:|
| Report language | `en` | `de` | `en` |
| Minimum absolute additional clicks | 25 | 75 | 25 |
| Minimum relative click potential | 0.1% | 0.3% | 0.1% |
| Minimum CTR improvement | 0.5 pp | 1.5 pp | 0.5 pp |
| Performance pages | 2,359 | 2,359 | 2,359 |
| Eligible opportunities in the separate opportunity report | 82 | 14 | 82 |

The modified settings generated a German performance workbook while retaining the same page count. After restoring the original settings, an exact comparison of worksheet names and cell values (loaded with `data_only=True`) confirmed that the performance workbook matched the initial workbook.

The initial run was performed after the override implementation. This comparison verifies reproducibility when restoring settings, not equivalence with a pre-change software version. It does not establish binary workbook identity, formula or formatting equivalence, or exact numerical equivalence between the modified German workbook and the initial English workbook.

Automated tests verify implementation behavior rather than the causal effectiveness of SEO recommendations.

## 25. Related Documentation

- [Architecture and Data Flow](ARCHITECTURE_AND_DATA_FLOW.md)
- [CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)
- [Machine Learning](MACHINE_LEARNING.md)
- [Reporting Architecture](REPORTING_ARCHITECTURE.md)
- [User Guide](USER_GUIDE.md)
