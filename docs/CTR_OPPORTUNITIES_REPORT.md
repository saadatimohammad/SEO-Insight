# CTR Opportunities Report

**English** | [فارسی](CTR_OPPORTUNITIES_REPORT.fa.md) | [Deutsch](CTR_OPPORTUNITIES_REPORT.de.md)

## 1. Purpose

The CTR Opportunities report identifies and prioritizes website pages that may attract additional organic search clicks by improving their click-through rate (CTR).

The report helps SEO specialists and digital marketing teams answer four questions:

- Which pages have potential for CTR improvement?
- What reference CTR can reasonably be estimated for each page?
- How many additional clicks could each page receive?
- Which opportunities should be investigated first?

The report supports data-driven decision-making. It does not guarantee that a specific SEO intervention will produce the estimated improvement.

## 2. Input Data

The analysis uses daily page-level Google Search Console data.

The prepared input dataset is:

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

CTR is calculated from clicks and impressions rather than by averaging individual CTR values.

## 3. Evaluation Period

The evaluation period is configured through `User_Inputs.xlsx`.

The supported analysis period ranges from 7 to 90 days.

The system separates the selected evaluation period from earlier historical data.

Historical data supports statistical benchmarking, historical comparisons, and machine learning training.

The evaluation period is not used as training target data for the production machine learning model.

## 4. Page-Level Aggregation

Daily observations are aggregated at page level for the selected evaluation period.

Total impressions:

```text
Total Impressions = Sum of Daily Impressions
```

Total clicks:

```text
Total Clicks = Sum of Daily Clicks
```

Observed CTR:

```text
Observed CTR = Total Clicks / Total Impressions
```

Average search position:

```text
Average Position =
    Sum(Daily Position × Daily Impressions)
    / Total Impressions
```

Impression weighting prevents low-exposure observations from having disproportionate influence on aggregate metrics.

## 5. Page-Type Classification

Pages are classified using configurable URL patterns.

The default configuration supports:

| Page Type | Default URL Pattern |
|---|---|
| Product | `/item/` |
| Category | `/collection/` |
| Article | `/blog/` |
| Other | Unmatched URLs |

Page-type classification is important because different types of pages may exhibit different CTR behavior, even at similar search positions.

The URL patterns are configured in:

```text
config/config.toml
```

Users should adapt these patterns to the structure of their own websites.

URL quality diagnostics also help identify suspicious or inconsistent URL variants. Canonical-key diagnostics do not automatically merge separate page records.

## 6. CTR Estimation Methods

SEO Insight combines three complementary analytical methods.

Each method estimates reference CTR from a different perspective.

| Method | Reference |
|---|---|
| Statistical | Comparable pages and search positions |
| Historical | Recent historical CTR performance |
| Machine Learning | Relationships between page features and CTR |

Each method is evaluated independently before its estimate can contribute to the final opportunity selection.

### 6.1 Statistical Method

The statistical method estimates reference CTR using historical performance data from comparable website pages.

The target page is excluded from its own peer benchmark.

Pages with similar average search positions receive greater influence through Gaussian kernel weighting.

The peer weight combines ranking similarity and historical impression volume.

```text
Position Distance =
    (Peer Position - Target Position) / Bandwidth

Kernel Weight =
    exp(-0.5 × Position Distance²)

Peer Weight =
    Kernel Weight × Peer Impressions
```

The reference CTR is calculated as:

```text
Statistical Expected CTR =
    Sum(Peer Weight × Peer CTR)
    / Sum(Peer Weight)
```

The bandwidth controls how strongly differences in search position affect peer weights.

The method estimates its reference from website-specific data rather than relying on a universal external CTR curve.

#### Page-Type-Specific Benchmarks

For product, category, and article pages, the system attempts to use peers from the same page type.

A broader peer benchmark is retained when the specialized benchmark does not provide sufficient effective peer evidence or a valid lower uncertainty bound.

#### Effective Peer Sample Size

The effective peer sample size measures how widely the benchmark weights are distributed across peer pages.

```text
Effective Peer Sample Size =
    Sum(Peer Weights)² / Sum(Peer Weights²)
```

A large number of available peers does not necessarily imply a reliable benchmark if most of the weight is concentrated in only a few pages.

The default minimum effective peer sample size is 3.0.

#### Statistical Evidence

The statistical method uses:

- Wilson score intervals for observed CTR.
- Approximate benchmark uncertainty bounds.
- Page-type-specific exposure requirements.
- Effective peer sample size requirements.

Evidence of underperformance requires the upper bound of observed CTR to be below the lower benchmark bound, together with the applicable exposure requirements.

This conservative rule helps reduce the influence of noisy observations.

The statistical evidence rule is an operational screening criterion, not proof of causal improvement or a formally calibrated guarantee.

### 6.2 Historical Method

The historical method estimates CTR using the recent historical performance of each page.

For each daily observation, the system calculates impression-weighted CTR from the preceding 84 calendar days.

```text
Historical CTR =
    Historical Clicks / Historical Impressions
```

The current observation is excluded from its own historical reference.

When page-specific historical CTR is unavailable, the system uses a broader reference based on the historical CTR of the corresponding page type.

A global historical reference is available when the page-type reference cannot be calculated.

Daily historical CTR estimates are aggregated using evaluation-period impressions as weights.

```text
Historical Expected CTR =
    Sum(Daily Historical CTR × Daily Impressions)
    / Sum(Daily Impressions)
```

This method helps identify pages whose current CTR is below their recent historical performance.

Historical performance is not necessarily reproducible because search demand, query composition, competition, and search result features may change over time.

### 6.3 Machine Learning Method

The machine learning method estimates CTR from relationships learned across historical website observations.

The selected production model is:

```text
HistGradientBoostingRegressor
```

The model uses daily page-level observations.

Its input features include:

- Daily impressions
- Average search position
- Page type
- Calendar features
- Historical CTR
- Historical impressions
- Historical average position
- Historical activity

Historical features are calculated using rolling windows of 28, 84, 182, and 364 calendar days.

The model is trained on observations preceding the selected evaluation period.

The selected production training scenario uses moderate impression filtering and does not apply impression-based sample weights during model fitting.

Daily CTR predictions are aggregated at page level using impressions as weights.

```text
ML Expected CTR =
    Sum(Daily Predicted CTR × Daily Impressions)
    / Sum(Daily Impressions)
```

Machine learning predictions represent estimated CTR under observed conditions, not the causal effect of an SEO optimization.

Detailed model development and evaluation are documented in [Machine Learning](MACHINE_LEARNING.md).

## 7. CTR Gap and Potential Additional Clicks

For each analytical method, the system calculates the difference between expected and observed CTR.

```text
CTR Gap = Expected CTR - Observed CTR
```

Potential additional clicks are calculated as:

```text
Potential Additional Clicks =
    Impressions × Expected CTR - Actual Clicks
```

When observed CTR equals clicks divided by impressions, this is equivalent to:

```text
Potential Additional Clicks =
    Impressions × CTR Gap
```

CTR values are represented as proportions in these calculations.

### Example

Consider a page with the following performance:

| Metric | Value |
|---|---:|
| Impressions | 10,000 |
| Actual clicks | 200 |
| Observed CTR | 2.0% |
| Expected CTR | 3.5% |
| CTR gap | 1.5 percentage points |
| Potential additional clicks | 150 |

The estimated additional clicks assume that impressions remain unchanged.

## 8. Opportunity Eligibility

A low observed CTR alone is not sufficient to identify a valuable optimization opportunity.

Each estimation method must independently satisfy the shared eligibility requirements and its own method-specific requirements.

### 8.1 Shared Eligibility Requirements

The current default requirements are:

| Criterion | Requirement |
|---|---|
| Observed CTR | Valid value between 0 and 1 |
| Expected CTR | Valid value between 0 and 1 |
| Impressions | Greater than zero |
| Clicks | Between zero and impressions |
| Average position | Between 1 and 15 |
| Expected CTR improvement | Positive |
| Minimum CTR improvement | 0.5 percentage points |
| Minimum additional clicks | Dynamic page-type threshold |

The minimum CTR improvement is configurable through `minimum_ctr_improvement` in `User_Inputs.xlsx`. Enter `0.5%` for the supplied default, or its numeric proportion `0.005`. Accepted values range from 0% to 100%, inclusive. A positive CTR gap is still required even when this threshold is zero.

This threshold represents an absolute CTR difference of 0.5 percentage points, not a relative improvement of 0.5%.

### 8.2 Dynamic Minimum Click Potential

The minimum required additional click potential is calculated separately for each page type.

```text
Minimum Potential Clicks =
    Max(
        Absolute Threshold,
        Ceiling(Page-Type Total Clicks × Relative Threshold)
    )
```

The supplied user workbook contains the following defaults:

| Parameter | Excel Value | Numeric Value |
|---|---:|---:|
| `minimum_potential_clicks_ratio` | 0.1% | 0.001 |
| `minimum_potential_clicks_absolute` | 25 | 25 |

The relative threshold must be greater than 0% and no greater than 100%. The absolute threshold must be a positive integer. Both parameters are configurable in `User_Inputs.xlsx`.

The relative threshold represents 0.1% of the actual clicks received by all analyzed pages of the corresponding page type during the evaluation period.

The absolute threshold prevents very small estimated opportunities from being selected.

#### Example

| Page Type | Total Clicks | Relative Threshold | Effective Minimum |
|---|---:|---:|---:|
| Article | 27,598 | 28 | 28 |
| Category | 4,706 | 5 | 25 |
| Product | 236 | 1 | 25 |
| Other | 2,119 | 3 | 25 |

The thresholds are operational prioritization settings. They are not universal SEO standards or independently validated measures of economic value.

### 8.3 Method-Specific Requirements

| Requirement | Statistical | Historical | Machine Learning |
|---|---|---|---|
| Shared eligibility requirements | Yes | Yes | Yes |
| Statistical evidence of CTR gap | Yes | No | No |
| Minimum effective peer sample size | Yes | No | No |
| Full impression coverage | Not applicable | Yes | Yes |

Full impression coverage means that the reference estimates cover all impressions included in the evaluated page-level result.

It does not mean that the estimate is perfectly accurate.

Historical and machine learning opportunities do not require the statistical method's evidence-of-gap criterion.

This allows each method to identify opportunities independently.

## 9. Combining the Three Methods

The system first evaluates each estimation method independently.

Estimates that do not satisfy all applicable eligibility requirements are excluded from the final selection.

When multiple methods identify an eligible opportunity for the same page, the system selects the lowest eligible expected CTR.

```text
Final Expected CTR =
    Minimum of Eligible Expected CTR Estimates
```

The selected estimation method is recorded in the report.

### Example

Suppose a page has:

- 10,000 impressions
- 200 clicks
- 2.0% observed CTR
- An eligible average search position
- A minimum click potential requirement of 25 clicks

The three methods produce the following results:

| Method | Expected CTR | Additional Clicks | Eligible |
|---|---:|---:|---|
| Statistical | 4.0% | 200 | Yes |
| Historical | 2.2% | 20 | No |
| Machine Learning | 3.2% | 120 | Yes |

The historical estimate is excluded because it does not meet the minimum CTR improvement or minimum additional click requirements.

The final expected CTR is 3.2%, corresponding to the machine learning estimate.

The selected potential is 120 additional clicks.

This approach avoids selecting the most optimistic eligible estimate while ensuring that an ineligible estimate cannot suppress an otherwise eligible opportunity.

The minimum-selection strategy is a conservative prioritization heuristic. It is not a statistical confidence bound.

## 10. Opportunity Prioritization

All eligible opportunities are retained in the report.

Pages are sorted by estimated potential additional clicks in descending order.

When multiple pages have the same estimated potential, the landing page URL provides a deterministic secondary sorting criterion.

The report does not automatically discard opportunities outside an 80% cumulative coverage threshold.

Instead, cumulative coverage is provided to support flexible resource allocation.

```text
Cumulative Coverage =
    Cumulative Potential Additional Clicks
    / Total Potential Additional Clicks
```

### Example

| Priority | Page | Potential Extra Clicks | Cumulative Coverage |
|---:|---|---:|---:|
| 1 | Page A | 500 | 50% |
| 2 | Page B | 300 | 80% |
| 3 | Page C | 150 | 95% |
| 4 | Page D | 50 | 100% |

All four pages remain available in the report.

A business with limited resources may initially investigate only the first two pages, representing 80% of the estimated click potential.

## 11. Report Outputs

The analysis supports Excel and CSV outputs.

The analytical Excel workbook supports English, Persian, and German.

The worksheet names, column titles, and categorical labels used throughout this document refer to the English report. Their localized equivalents are displayed when another supported language is selected.

The CSV output remains language-independent.

```text
reports/seo_opportunities/
├── ctr_opportunities.xlsx
└── ctr_opportunities.csv
```

The generated outputs depend on the export options selected in `User_Inputs.xlsx`.

### 11.1 Summary Worksheet

The Summary worksheet provides an overview of:

- Evaluation and historical date ranges
- Number of analyzed pages
- Current search performance
- Identified opportunities
- Estimated additional clicks
- Illustrative opportunity-adjusted performance
- Opportunity distribution by page type

The opportunity-adjusted metrics describe a hypothetical scenario in which the estimated additional clicks are realized while impressions remain unchanged.

Summary headings, page-type labels, explanatory descriptions, and date ranges are localized.

Numerical values embedded in translated text use language-specific decimal and thousands separators.

Numerical Excel cells retain their numerical data types.

### 11.2 Opportunities Worksheet

The Opportunities worksheet contains all eligible page-level opportunities.

| Column | Description |
|---|---|
| Pages | Landing page URL |
| Position | Average search position |
| Impressions | Evaluation-period impressions |
| Clicks | Evaluation-period clicks |
| CTR | Observed CTR |
| Expected CTR | Selected eligible reference CTR |
| Estimation Method | Method providing the selected estimate |
| Potential Extra Clicks | Estimated additional clicks |
| Cumulative Coverage | Cumulative share of total estimated click potential |

Page URLs are displayed as clickable hyperlinks.

URL cells retain left-to-right reading direction in all supported languages, including Persian.

Column titles and estimation method labels are localized without changing the underlying analytical field identifiers or selected estimation methods.

CTR values are displayed with one decimal place in Excel.

Potential additional clicks are displayed as integers.

Display rounding does not determine analytical eligibility or prioritization.

### 11.3 Device-Specific Worksheets

The workbook supports:

- Mobile Opportunities
- Desktop Opportunities

Device-specific opportunities require compatible device-level input data.

These analyses use the separate statistical opportunity workflow rather than the combined three-method page-level selection. The three user-configurable combined eligibility thresholds do not control this independent device-specific workflow.

The standard application entry point does not supply separate device files.

Consequently, these worksheets may contain no identified opportunities.

When device-level data is unavailable or no eligible opportunities are identified, the worksheet displays an appropriate localized message.

The message cell spans the table width to improve readability.

Empty device worksheets do not imply that the website has no device-specific optimization potential.

### 11.4 Methodology & Glossary

This worksheet explains report terminology, analytical assumptions, and interpretation.

Section headings, metric names, definitions, and methodology descriptions are localized.

Long labels and descriptions support text wrapping and estimated row heights to improve readability across languages.

External CTR references, where included, are provided for context only.

They are not used to calculate the selected expected CTR or combined opportunity eligibility.

### 11.5 CSV Output

The CSV output contains the complete page-level analytical results, including pages that do not qualify as opportunities.

It preserves additional diagnostic fields, such as:

- Statistical expected CTR
- Historical expected CTR
- Machine learning expected CTR
- Statistical evidence
- Effective peer sample size
- Impression coverage
- Method-specific eligibility
- Minimum potential click threshold
- Minimum CTR improvement
- Combined eligibility
- Selected estimation method

The CSV is intended for technical investigation, validation, and further analysis.

### 11.6 Multilingual Excel Presentation

Set `report_language` in the `Input Parameters` worksheet of `User_Inputs.xlsx`. A nonblank valid value overrides the developer configuration. A blank or absent value uses the configured fallback.

The workbook supports the following presentation settings:

| Language | Code | Worksheet Direction | Date Format |
|---|---|---|---|
| English | `en` | Left-to-right | YYYY-MM-DD |
| Persian | `fa` | Right-to-left | YYYY/MM/DD |
| German | `de` | Left-to-right | DD.MM.YYYY |

All supported languages use Gregorian dates.

The selected report language affects:

- Worksheet names.
- Column titles.
- Summary headings and descriptions.
- Page-type labels.
- Estimation method labels.
- Methodology and glossary content.
- Date range presentation.
- Empty-report messages.
- Worksheet direction and text alignment.

The selected language does not affect:

- CTR estimation.
- Statistical evidence.
- Historical reference calculations.
- Machine learning predictions.
- Opportunity eligibility.
- Selected estimation methods.
- Opportunity ordering.
- Cumulative coverage.
- Estimated additional clicks.
- Hyperlink destinations.

Native Excel numeric cells retain their numerical data types.

Excel may display decimal and thousands separators according to its regional settings.

Output filenames, CSV schemas, configuration keys, and terminal messages are not localized.

See [Reporting Architecture](REPORTING_ARCHITECTURE.md) for implementation details.

## 12. Case Study

The system was applied to an anonymized real-world e-commerce dataset.

The complete development dataset covered approximately:

| Metric | Value |
|---|---:|
| Data period | June 2025 – September 2026 |
| Website pages | 8,000+ |
| Impressions | 15 million+ |
| Clicks | 417,000+ |

For the September 2026 evaluation period, using the supplied default opportunity thresholds, the system produced the following results:

| Metric | Result |
|---|---:|
| Analyzed pages | 2,359 |
| Identified opportunities | 82 |
| Total impressions | 1,078,342 |
| Current clicks | 34,659 |
| Estimated additional clicks | Approximately 4,946 |
| Illustrative total clicks | Approximately 39,605 |
| Current aggregate CTR | 3.2% |
| Illustrative opportunity-adjusted CTR | 3.7% |
| Estimated relative click growth | 14.3% |

The aggregate metrics are calculated from the page-level dataset and may differ from property-level Google Search Console totals.

These results represent estimated optimization potential, not measured growth following an SEO intervention.

The original website identity and commercially sensitive source data are not included in the public case study.

### 12.1 Multilingual Report Validation

The CTR Opportunities workbook was generated in English, Persian, and German using identical input data and analytical settings.

Each workbook contained five worksheets.

The English workbook was compared independently with the Persian and German workbooks.

| Validation Metric | Result |
|---|---:|
| Supported languages | 3 |
| Generated opportunity workbooks | 3 |
| Worksheet comparisons | 10 |
| Successful worksheet comparisons | 10 |
| Detected mismatches | 0 |

All three languages produced:

| Analytical Metric | Result |
|---|---:|
| Analyzed pages | 2,359 |
| Eligible opportunities | 82 |
| Estimated additional clicks | Approximately 4,946 |

The comparison verified numerical values within the configured comparison tolerance, worksheet structure, cell data types, merged ranges, hyperlink destinations, selected translations, and applicable formatting requirements.

Device-specific worksheets contained no device-level observations in the validation dataset.

Automated comparison does not independently verify the semantic correctness of every translated description or the visual readability of every cell.

### 12.2 User Input Configuration Validation

The updated source-code workflow was executed three times using the same development dataset and a 30-day evaluation period. Only the four new user input values were changed between runs.

| Metric | Baseline | Modified settings | Restored defaults |
|---|---:|---:|---:|
| Report language | en | de | en |
| Absolute click threshold | 25 | 75 | 25 |
| Relative click threshold | 0.1% | 0.3% | 0.1% |
| Minimum CTR improvement | 0.5 pp | 1.5 pp | 0.5 pp |
| Analyzed pages | 2,359 | 2,359 | 2,359 |
| Eligible opportunities | 82 | 14 | 82 |
| Estimated additional clicks | 4,945.78 | 1,881.69 | 4,945.78 |

The modified run preserved the diagnostic CSV structure (2,359 rows and 49 columns). Of the 49 columns, 38 remained identical, while 11 eligibility, threshold, and combined-selection fields changed. The restored run reproduced every CSV value exactly and all worksheet names and cell values in both analytical Excel workbooks.

This comparison demonstrates repeatability of the updated workflow and the expected response to the combined settings change. It is not a comparison against a pre-change executable, a binary or formatting comparison of the Excel files, or evidence of actual SEO improvement. Device-level inputs were not included.

## 13. Business Interpretation

The report helps businesses concentrate optimization efforts on pages with greater estimated traffic growth potential.

Possible follow-up activities include:

- Reviewing page titles and meta descriptions.
- Investigating search intent alignment.
- Examining competing search results.
- Improving the relevance of page content.
- Reviewing structured data and search appearance.
- Investigating changes in ranking and query composition.

The report identifies where investigation may be valuable. It does not automatically determine which optimization action should be performed.

Estimated click growth should not be interpreted directly as conversion growth, revenue growth, or profit.

## 14. Limitations

- CTR estimates are based on observational data.
- Estimated additional clicks are not guaranteed.
- The analysis assumes unchanged impressions when calculating additional click potential.
- Page-level data does not fully capture query-level search intent.
- Search result features, brand recognition, and competitive conditions are not explicitly modeled.
- Historical performance may not be reproducible.
- Machine learning estimates may reflect existing underperformance in the training data.
- Statistical evidence is not required for historical and machine learning opportunities.
- Full impression coverage does not establish prediction accuracy.
- Eligibility thresholds may exclude smaller but commercially valuable opportunities.
- The current prioritization does not directly incorporate conversion rates, revenue, profit, or optimization costs.
- The default thresholds may require adjustment for websites with different traffic volumes or business objectives.
- Native Excel numeric separators depend on regional settings.
- All currently supported date formats use the Gregorian calendar.
- Column widths and report-specific row heights are approximate.
- Additional languages may require custom direction and formatting rules.

Actual optimization effectiveness should be evaluated using subsequent performance measurements and appropriately designed experiments.

## 15. Configuration Reference

Developer settings and fallback defaults are defined in:

```text
config/config.toml
```

Default configuration:

```toml
[ctr_opportunities]

minimum_effective_peers = 3.0
minimum_historical_impressions = 10
minimum_potential_clicks_ratio = 0.001
minimum_potential_clicks_absolute = 25
minimum_ctr_improvement = 0.005
preserve_hash_routes = false
```

The minimum historical impression setting applies to descriptive historical comparison windows in the statistical analysis. It is separate from the rolling historical CTR estimation method.

Page-type patterns and URL quality settings are defined in their corresponding configuration sections.

The evaluation period, report and export selections, report language, and three combined opportunity thresholds are controlled through `User_Inputs.xlsx` (worksheet `Input Parameters`, parameter names in column A and values in column B).

| Optional User Parameter | Supplied Default | Accepted Values |
|---|---|---|
| `report_language` | en | Installed language code (en, fa, de supplied) |
| `minimum_potential_clicks_absolute` | 25 | Positive integer |
| `minimum_potential_clicks_ratio` | 0.1% | Greater than 0% through 100% |
| `minimum_ctr_improvement` | 0.5% | 0% through 100%, inclusive |

A valid nonblank workbook value takes precedence over its corresponding configuration value. Missing or blank optional values fall back to the developer configuration, preserving compatibility with older six-parameter workbooks. Invalid nonblank values raise an input validation error rather than silently falling back. Percentage inputs may be entered as Excel percentages or numeric proportions (for example, 0.001 represents 0.1%). The effective configuration is resolved in memory without modifying the TOML file.

The three thresholds apply to combined page-level opportunity eligibility, not the CTR Performance report, machine learning training, or independent device-specific analysis. Other analytical settings remain in the developer configuration. The same override resolution applies when running the main application or the standalone opportunity runner.

### 15.1 Report Language Configuration

Report language is selected through `report_language` in `User_Inputs.xlsx`. The shared reporting section of `config/config.toml` provides the fallback when the optional workbook value is absent or blank:

```toml
[reporting]
report_language = "en"
```

Supported language codes:

| Language | Configuration Value |
|---|---|
| English | `"en"` |
| Persian | `"fa"` |
| German | `"de"` |

English is the default language.

The setting applies to both the CTR Opportunities and CTR Performance analytical Excel reports.

Report language is independent of the analytical opportunity settings.

The selected language must correspond to an installed translation catalog.

Translation catalogs are located in:

```text
src/presentation/translations/
```

Additional languages require complete translation catalogs with compatible formatting placeholders.

Missing translation keys are not silently replaced with English text.

After changing the language setting, run the application again to generate the localized workbook.

Existing workbooks are not translated automatically.

## 16. Implementation Reference

| File | Responsibility |
|---|---|
| `run_ctr_opportunities.py` | Analysis orchestration and output generation |
| `src/analysis/seo_opportunities/ctr/core.py` | Statistical benchmarking and CTR analysis |
| `src/analysis/seo_opportunities/ctr/benchmark.py` | Benchmark reference support |
| `src/analysis/seo_opportunities/ctr/prioritization.py` | Combined eligibility, estimate selection, and prioritization |
| `src/analysis/seo_opportunities/ctr/url_quality.py` | URL quality diagnostics |
| `src/analysis/seo_opportunities/ctr/reporting.py` | Report data preparation and localization |
| `src/analysis/machine_learning/prediction.py` | Historical and ML CTR estimation |
| `src/reporting/definitions/ctr_opportunities.py` | Report column definitions |
| `src/reporting/exporters/excel.py` | Excel workbook generation |
| `src/presentation/localization.py` | Translation lookup and language-specific formatting |
| `src/presentation/translations/` | JSON translation catalogs |
| `src/reporting/styles.py` | Language-aware Excel styling |
| `src/user_inputs/manager.py` | Workbook input parsing and validation |
| `User_Inputs.xlsx` | User-facing report selections, language, and opportunity thresholds |
| `config/settings.py` | Effective configuration and shared report language resolution |
| `config/config.toml` | Developer analytical configuration and fallback defaults |
| `config/reporting.toml` | Report formatting configuration |

## 17. Related Documentation

- [Architecture and Data Flow](ARCHITECTURE_AND_DATA_FLOW.md)
- [Machine Learning](MACHINE_LEARNING.md)
- [CTR Performance Report](CTR_PERFORMANCE_REPORT.md)
- [Reporting Architecture](REPORTING_ARCHITECTURE.md)
- [User Guide](USER_GUIDE.md)
