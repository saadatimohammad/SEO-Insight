# Architecture and Data Flow

**English** | [فارسی](ARCHITECTURE_AND_DATA_FLOW.fa.md) | [Deutsch](ARCHITECTURE_AND_DATA_FLOW.de.md)

## 1. Overview

SEO Insight is a modular Python application that transforms Google Search Console data into actionable insights for organic search optimization.

The system combines:

- Data engineering and validation
- Statistical CTR benchmarking
- Historical CTR analysis
- Machine learning-based CTR estimation
- Opportunity identification and prioritization
- Automated reporting

The architecture separates data preparation, analytical calculations, machine learning, configuration, and report presentation to support maintainability, testability, and future extensions.

## 2. System Architecture

```mermaid
flowchart TD
    A[Google Search Console] --> B[Looker Studio Exports]
    B --> C[Raw Input Files]
    C --> D[Data Preparation and Validation]
    D --> E[Processed Page Data]
    D --> F[Data Validation Report]

    E --> G[Statistical Analysis]
    E --> H[Historical Analysis]
    E --> I[Machine Learning]

    G --> J[CTR Opportunities Analysis]
    H --> J
    I --> J

    G --> K[CTR Performance Analysis]
    H --> K
    I --> K

    J --> L[Reporting Layer]
    K --> L

    L --> M[CTR Opportunities Report]
    L --> N[CTR Performance Report]

    O[User Inputs and Configuration] -.-> D
    O -.-> G
    O -.-> H
    O -.-> I
    O -.-> J
    O -.-> K
    O -.-> L
```

## 3. Data Sources

The application processes Google Search Console performance data exported through Looker Studio.

The data preparation architecture supports three dataset types:

| Dataset | Typical Dimensions | Processed File | Used by Current CTR Analyses |
|---|---|---|---|
| Site | Date, country, device | `site_clean.csv` | No |
| Pages | Landing page, date | `pages_clean.csv` | Yes |
| Queries | Query, date, country, device | `queries_clean.csv` | No |

The current analytical workflows operate on page-level data.

The primary metrics are:

- Impressions
- Clicks
- Click-through rate (CTR)
- Average search position

CTR is calculated as clicks divided by impressions.

Different Google Search Console aggregation levels may produce different totals. Site, page, and query datasets should not be combined indiscriminately.

## 4. Data Preparation Layer

The data preparation layer converts raw input files into standardized and validated datasets.

### Input directories

```text
data/raw/data_studio/
├── site/
├── pages/
└── queries/
```

### Processing workflow

1. Discover compatible input files.
2. Load records in manageable chunks.
3. Standardize column names and data types.
4. Validate dataset structure.
5. Process missing and invalid values.
6. Validate dates and numerical metrics.
7. Detect duplicate records across input files.
8. Separate rejected records where applicable.
9. Save cleaned datasets.
10. Generate a data validation report.

Chunk-based processing reduces memory requirements during data ingestion. Subsequent analytical operations may load complete prepared datasets into memory.

### Processed datasets

```text
data/processed/
├── site_clean.csv
├── pages_clean.csv
└── queries_clean.csv
```

The standard application workflow refreshes only `pages_clean.csv`, because the currently implemented CTR analyses do not require the site or query datasets.

### Main components

| Component | Responsibility |
|---|---|
| `src/data/schemas.py` | Dataset schemas |
| `src/data/preparation/combiner.py` | Input file discovery |
| `src/data/preparation/chunk_loader.py` | Chunk-based data loading |
| `src/data/preparation/data_cleaning.py` | Data cleaning and standardization |
| `src/data/preparation/pipeline.py` | Data preparation orchestration |
| `src/data/validation/structure_validation.py` | Dataset structure validation |
| `src/data/validation/validation.py` | Data validation |
| `src/data/validation/validation_report.py` | Validation report generation |

## 5. Analytical Architecture

SEO Insight estimates reference CTR using three complementary analytical methods.

### 5.1 Statistical Analysis

The statistical method estimates reference CTR using comparable website pages.

The analysis considers:

- Page type
- Average search position
- Impression-weighted CTR
- Gaussian kernel smoothing
- Effective peer sample size
- Statistical evidence of CTR underperformance

Pages with similar ranking positions receive greater influence in the benchmark estimation.

The target page is excluded from its own peer benchmark.

Wilson score intervals and benchmark uncertainty estimates support the assessment of CTR gaps.

The statistical method provides an observational peer-based reference rather than a guaranteed optimization target.

### 5.2 Historical Analysis

The historical method estimates reference CTR using the recent performance of each page.

Historical CTR is calculated using impression-weighted observations from a rolling 84-day reference window.

When page-specific historical CTR is unavailable, the method uses a page-type reference. A broader reference is available when the page-type reference cannot be calculated.

Historical features and references exclude the current observation.

This method helps identify pages whose current CTR is below their recent historical performance.

### 5.3 Machine Learning

The machine learning method estimates CTR using relationships learned from historical website data.

The selected production model is:

`HistGradientBoostingRegressor`

The machine learning pipeline includes:

- Daily page-level data preparation
- Historical feature engineering
- Chronological data splitting
- Training dataset eligibility filtering
- Numerical feature preprocessing
- Categorical feature encoding
- Model training
- Model evaluation
- Daily CTR estimation
- Page-level prediction aggregation

Historical features use the following rolling windows:

| Window | Duration |
|---|---:|
| Short-term | 28 days |
| Medium-term | 84 days |
| Long-term | 182 days |
| Extended | 364 days |

Historical feature calculations use observations preceding the current date.

The model is trained on data preceding the selected evaluation period.

Daily CTR predictions are aggregated at page level using impressions as weights.

The model estimates CTR under observed conditions. It does not predict the causal effect of a specific SEO intervention.

## 6. Opportunity Identification

The three analytical methods provide separate reference CTR estimates where sufficient valid data is available.

Each method is evaluated independently against the applicable opportunity eligibility criteria.

The criteria include:

- Valid reference CTR
- Positive CTR improvement
- Maximum average search position
- Minimum CTR improvement
- Minimum potential additional clicks
- Method-specific evidence or coverage requirements

The estimated potential additional clicks are calculated as:

```text
Potential Additional Clicks =
    Impressions × (Expected CTR - Observed CTR)
```

CTR values in this calculation are represented as proportions.

When multiple methods identify an eligible opportunity for the same page, the system selects the lowest eligible estimate to reduce reliance on overly optimistic estimates.

All identified eligible opportunities are retained and prioritized by their estimated potential additional clicks.

Cumulative opportunity coverage helps users determine how much of the total estimated potential can be addressed with their available resources.

The three user-facing thresholds for the combined page-level opportunity selection are resolved from `User_Inputs.xlsx`, with technical configuration as a fallback. They do not change the underlying CTR estimates or the separate device-specific statistical workflow.

Detailed eligibility rules and analytical assumptions are documented in the CTR Opportunities methodology.

## 7. CTR Performance Analysis

The CTR Performance analysis provides a broader view of page-level organic search performance.

Unlike the CTR Opportunities report, which focuses on eligible optimization opportunities, the performance report supports the assessment of both stronger and weaker page performance.

The analysis combines:

- Current evaluation-period metrics
- Historical performance comparisons
- Statistical peer benchmarks
- Machine learning-based CTR estimates

This separation allows users to investigate general performance independently of opportunity eligibility.

## 8. Application Execution Flow

The main application entry point is:

```bash
python main.py
```

The execution sequence is:

1. Load user settings from `User_Inputs.xlsx`.
2. Determine which analytical reports are selected.
3. Exit without modifying existing reports if no analysis is selected.
4. Prepare the required page dataset.
5. Generate the data validation report.
6. Train the selected machine learning model.
7. Generate and aggregate CTR predictions.
8. Run the CTR Opportunities analysis if selected, resolving its effective configuration from the validated user settings and technical defaults.
9. Run the CTR Performance analysis if selected, resolving the shared report language using the same precedence rules.
10. Export the requested analytical reports.

The machine learning model is trained once during the standard application run.

Its page-level predictions are shared between the two analytical workflows to avoid unnecessary duplicate training and prediction.

The main entry point passes the same validated `UserSettings` object to the selected runners. Standalone report runners load the workbook when no user settings are supplied.

### Application entry points

| File | Responsibility |
|---|---|
| `main.py` | Main application orchestration |
| `run_ctr_ml.py` | Machine learning training and CTR estimation |
| `run_ctr_opportunities.py` | CTR opportunity analysis and export |
| `run_ctr_performance.py` | CTR performance analysis and export |
| `compare_ctr_methods.py` | Comparative evaluation of CTR estimation methods |
| `compare_statistical_methods.py` | Evaluation of alternative statistical benchmarks |

The comparison scripts are intended for analytical experimentation and evaluation. They are not required for normal report generation.

## 9. Reporting Architecture

The reporting layer is separated from the analytical calculations.

Its responsibilities include:

- Report definitions
- Column and worksheet configuration
- Numerical display formatting
- Percentage formatting
- URL presentation and hyperlinks
- Excel column sizing
- Workbook generation

The reporting layer renders analytical results without retraining the machine learning model or recomputing the underlying SEO estimates.

### Primary output files

```text
reports/
├── data_validation_report.xlsx
├── seo_opportunities/
│   ├── ctr_opportunities.xlsx
│   └── ctr_opportunities.csv
├── ctr_performance/
│   └── ctr_performance_analysis.xlsx
└── ctr_ml/
    └── ctr_ml_analysis.csv
```

Analytical report generation and supported export selections depend on the user configuration.

The Excel reports provide formatted outputs for business users, while CSV outputs support further analytical investigation.

Device-specific opportunity analysis requires compatible device-level input data. The standard application entry point does not supply separate device files.

## 10. Configuration Architecture

SEO Insight separates user-facing settings from technical configuration.

### User configuration

`User_Inputs.xlsx`

This workbook controls the available user-facing settings, including:

- Analysis period
- CTR Opportunities report selection
- CTR Performance report selection
- Supported report export options
- Report language (`report_language`)
- Absolute minimum additional clicks (`minimum_potential_clicks_absolute`)
- Relative minimum additional clicks (`minimum_potential_clicks_ratio`)
- Minimum absolute CTR improvement (`minimum_ctr_improvement`)

### Technical configuration

| File | Responsibility |
|---|---|
| `config/config.toml` | Technical analytical settings and fallback values for user overrides |
| `config/reporting.toml` | Report appearance and formatting settings |
| `config/settings.py` | Configuration loading, effective configuration resolution, and project settings |
| `src/user_inputs/manager.py` | Workbook reading and user input validation |

Page-type classification is based on configurable URL patterns.

Technical settings such as peer support, historical exposure, URL policies, page-type patterns, and machine learning settings remain in the technical configuration.

### Effective configuration resolution

The six original workbook parameters remain required. The four additional parameters are optional for backward compatibility.

| Optional workbook parameter | Shipped default | Accepted values |
|---|---|---|
| `report_language` | `en` | Installed language code (`en`, `de`, `fa` in the standard distribution) |
| `minimum_potential_clicks_absolute` | 25 | Positive integer |
| `minimum_potential_clicks_ratio` | 0.1% | Greater than 0% and at most 100% |
| `minimum_ctr_improvement` | 0.5% | 0% to 100%, interpreted as an absolute CTR difference |

`load_user_settings()` validates workbook values and normalizes percentages into proportions. Missing or blank optional values become `None`; invalid nonblank values raise an input validation error.

`get_effective_config()` in `config/settings.py` deep-copies the technical configuration and applies only non-`None` user overrides. It does not modify the source configuration or write to the TOML file.

```mermaid
flowchart TD
    A[User_Inputs.xlsx] --> B[Load and validate UserSettings]
    C[config/config.toml] --> D[Resolve effective configuration]
    B --> D
    D --> E[Combined page-level opportunity thresholds]
    D --> F[Resolve report language]
    F --> G[Both analytical Excel reports]
```

For report language, resolution proceeds from the workbook override to `reporting.report_language`, then the legacy `ctr_opportunities.report_language`, and finally the default `en`. The three threshold overrides fall back to their corresponding technical configuration values when absent.

The opportunity runner passes the effective thresholds to combined eligibility and prioritization. The performance runner uses the effective language but does not apply the opportunity thresholds. Neither runner changes the underlying model training configuration through these four overrides. Developer comparison scripts retain their technical configuration workflow.

## 11. Project Structure

The following structure highlights the primary application components.

```text
SEO Insight/
├── config/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── reports/
├── src/
│   ├── analysis/
│   │   ├── ctr_performance/
│   │   ├── machine_learning/
│   │   ├── seo_opportunities/
│   │   │   └── ctr/
│   │   └── seo_performance/
│   ├── data/
│   │   ├── preparation/
│   │   └── validation/
│   ├── presentation/
│   ├── reporting/
│   │   ├── definitions/
│   │   └── exporters/
│   └── user_inputs/
├── tests/
├── main.py
├── run_ctr_ml.py
├── run_ctr_opportunities.py
├── run_ctr_performance.py
├── compare_ctr_methods.py
├── compare_statistical_methods.py
├── User_Inputs.xlsx
├── requirements.txt
├── README.md
├── README.fa.md
└── README.de.md
```

Some local directories and generated artifacts are not included in version control.

## 12. Testing and Quality Assurance

The automated test suite covers multiple application layers, including:

- Data ingestion
- Data cleaning
- Data validation
- Duplicate detection
- URL quality assessment
- Statistical CTR benchmarking
- Historical feature calculations
- Temporal data splitting
- Machine learning dataset preparation
- Model preprocessing
- Model training and evaluation
- Opportunity eligibility
- Opportunity prioritization
- Report generation
- Excel formatting
- User input validation
- Configuration validation
- Optional workbook overrides and legacy workbook compatibility
- Percentage parsing, language validation, and invalid input rejection
- Effective configuration precedence and non-mutation
- Standalone and main-entry-point report integration

Run the test suite from the project root:

```bash
python -m pytest -q
```

The latest recorded complete test run:

| Metric | Result |
|---|---:|
| Passed tests | 1,001 |
| Passed subtests | 7 |
| Failed tests | 0 |

The new override and integration test files contain 71 and 5 passing tests, respectively. Real-data validation also confirmed that changing the three thresholds affected combined opportunity selection while preserving the evaluated page count and underlying reference estimates. Restoring the original workbook settings reproduced all 2,359 rows and 49 columns of the baseline opportunity CSV exactly, as well as worksheet names and cell values in both analytical Excel workbooks. This comparison used the updated implementation for both baseline and restored runs; it was not a comparison against an earlier software version or a binary or formatting equivalence test.

Automated tests support software reliability but do not establish the causal effectiveness of SEO recommendations.

## 13. Data Privacy

Original URLs, search queries, and commercial performance data may contain sensitive business information.

When working with anonymized datasets:

- URL identifiers should remain consistent across files and dates.
- Query identifiers should remain consistent across exports.
- Private anonymization mappings must remain outside public repositories.
- Page-type configuration must match anonymized URL structures.
- Generated reports and notebook outputs should be reviewed before publication.

Replacing search queries with anonymous identifiers preserves numerical aggregation but removes information required for direct lexical, branded-query, and search-intent analysis.

Users are responsible for providing compatible datasets that they are authorized to process.

## 14. Current Limitations

- CTR estimates are observational rather than causal.
- Estimated additional clicks are not guaranteed outcomes.
- Benchmark reliability depends on data quality and availability.
- Page-level analysis cannot fully account for query-level search intent.
- Search result features and competitive conditions are not explicitly modeled.
- Different aggregation levels may produce different metric totals.
- Full analytical processing may require substantial memory for large datasets.
- The current prioritization focuses on potential additional clicks rather than conversion or revenue optimization.
- Database integration and additional export infrastructure are not part of the current production workflow.

## 15. Extensibility

The modular architecture supports future extensions, including:

- Additional SEO analysis modules
- Additional machine learning models
- Query-level opportunity analysis
- Device-specific analysis
- Analytical database integration
- Business intelligence dashboards
- Google Analytics 4 integration
- Conversion and revenue analysis
- Business-value-based opportunity prioritization

New analytical modules should remain separate from report formatting and export logic.

Future capabilities should be documented as implemented only after their integration and validation.
