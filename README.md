
# SEO Insight

### Data-Driven SEO Opportunity Identification Using Statistical Analysis and Machine Learning

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas)](https://pandas.pydata.org/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-Machine%20Learning-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Tests](https://img.shields.io/badge/Tests-1001%20Passed-brightgreen)](#automated-tests)

**English** | [فارسی](README.fa.md) | [Deutsch](README.de.md)

## Overview

SEO Insight is a Python-based analytical application that transforms Google Search Console data into actionable opportunities for improving organic search performance.

It combines statistical benchmarking, historical performance analysis, and machine learning to identify website pages that may attract additional clicks by improving their click-through rate (CTR).

Instead of relying on generic CTR benchmarks or manually reviewing thousands of website pages, SEO Insight uses website-specific data to estimate reference CTR, identify meaningful opportunities, and prioritize pages according to their estimated potential to generate additional organic search clicks.

The project was developed as a final Data Science project at WBS Coding School, combining practical SEO expertise with data engineering, statistical analysis, machine learning, and software engineering.

## The Business Problem

Many website pages receive fewer organic search clicks than they could potentially attract.

Identifying these pages manually becomes increasingly difficult as websites grow.

Traditional approaches often rely on:

- Fixed CTR thresholds.
- Generic external CTR benchmarks.
- Manual spreadsheet analysis.
- Impression-based prioritization.
- Individual assessments of website pages.

These approaches may overlook differences in page types, ranking positions, historical performance, and website-specific search behavior.

SEO Insight addresses this challenge through an automated and configurable analytical workflow.

## The Solution

SEO Insight identifies three complementary CTR improvement scenarios.

| Scenario | Analytical Method |
|---|---|
| A page receives fewer clicks than comparable pages | Statistical benchmarking |
| A page performs below its recent historical CTR | Historical analysis |
| A page performs below the CTR estimated from its features | Machine learning |

Each method independently estimates a reference CTR and evaluates potential improvement.

When multiple methods identify an eligible opportunity for the same page, the lowest eligible estimate is selected to reduce reliance on overly optimistic estimates.

All eligible opportunities are then prioritized according to their estimated additional click potential.

## Case Study: Real-World E-Commerce Website

SEO Insight was developed and evaluated using anonymized Google Search Console data from a real e-commerce website.

### Development Dataset

| Metric | Value |
|---|---:|
| Data period | June 2025 – September 2026 |
| Unique website pages | 8,044 |
| Daily observations | 606,151 |
| Impressions | 15,474,295 |
| Organic search clicks | 417,235 |

### Opportunity Analysis Results

The following results were obtained for September 2026.

| Metric | Result |
|---|---:|
| Analyzed pages | 2,359 |
| Identified opportunities | 82 |
| Total impressions | 1,078,342 |
| Current monthly clicks | 34,659 |
| Estimated additional monthly clicks | 4,946 |
| Illustrative potential monthly clicks | 39,605 |
| Current aggregate CTR | 3.2% |
| Illustrative potential CTR | 3.7% |
| Estimated relative click growth | **14.3%** |

These results suggest that a relatively small subset of website pages may account for meaningful organic traffic improvement potential.

The estimated growth represents an analytical opportunity scenario, not measured traffic growth following an SEO intervention.

The calculations assume unchanged impressions.

The aggregate metrics are based on page-level data and may differ from property-level Google Search Console totals.

## Key Features

### Data Engineering

- Automated processing of Google Search Console exports.
- Chunk-based input file loading.
- Data cleaning and standardization.
- Schema and numerical validation.
- Duplicate detection.
- Data validation reporting.
- URL quality diagnostics.
- Configurable page-type classification.

### Statistical Analysis

- Website-specific CTR benchmarking.
- Gaussian kernel weighting.
- Impression-weighted peer comparisons.
- Ranking position similarity.
- Page-type-specific reference models.
- Effective peer sample size calculation.
- Wilson score intervals.
- Statistical evidence screening.

### Historical Analysis

- Rolling 84-day historical CTR estimation.
- Impression-weighted historical metrics.
- Page-type and global fallback references.
- Non-overlapping historical comparison windows.
- Historical minimum, median, and maximum CTR.
- Rank-comparable historical performance.

### Machine Learning

- Daily page-level regression.
- 22 input features before categorical encoding.
- Four historical rolling windows.
- Chronological training, validation, and test datasets.
- Temporal data leakage prevention.
- Four evaluated regression algorithms.
- Three training eligibility scenarios.
- Weighted and unweighted training experiments.
- 24 model development experiments.
- Histogram Gradient Boosting as the selected production model.
- Impression-weighted model evaluation.
- Automated production model training.

### Opportunity Identification

- Independent eligibility evaluation for all three estimation methods.
- Configurable minimum CTR improvement.
- Dynamic page-type-specific minimum click potential.
- Method-specific evidence and coverage requirements.
- Conservative selection of eligible reference estimates.
- Estimated additional click calculation.
- Opportunity prioritization.
- Cumulative opportunity coverage.

### Automated Reporting

- CTR Opportunities Report.
- CTR Performance Report.
- Data Validation Report.
- Detailed analytical CSV outputs.
- Clickable page URL hyperlinks.
- Automatic Excel column sizing.
- Configurable report appearance.
- Methodology and glossary worksheets.
- Excel-based user configuration without modifying source code.
- User-configurable report language and CTR opportunity thresholds.
- Validated user inputs with fallback to developer configuration.
- Multilingual analytical Excel reports in English, Persian, and German.
- Language-aware worksheet direction, date formatting, and text presentation.
- Extensible JSON-based translation catalogs.

## System Architecture

```mermaid
flowchart TD
    A[Google Search Console Data] --> B[Data Preparation and Validation]
    B --> C[Cleaned Page Data]
    B --> D[Data Validation Report]

    C --> E[Statistical Benchmarking]
    C --> F[Historical Analysis]
    C --> G[Machine Learning]

    E --> H[CTR Opportunities Analysis]
    F --> H
    G --> H

    E --> I[CTR Performance Analysis]
    F --> I
    G --> I

    H --> J[Reporting Layer]
    I --> J

    J --> K[CTR Opportunities Report]
    J --> L[CTR Performance Report]
```

The application separates data preparation, analytical calculations, machine learning, configuration, and report presentation into dedicated modules.

This modular architecture supports maintainability, automated testing, and future analytical extensions.

For more information, see:

[Architecture and Data Flow](docs/ARCHITECTURE_AND_DATA_FLOW.md)

## Analytical Methodology

### 1. Statistical Benchmarking

Reference CTR is estimated using comparable website pages.

Pages with similar ranking positions receive greater influence through Gaussian kernel weighting.

Historical impression volume also contributes to peer weights.

The statistical method uses effective peer sample size and uncertainty estimates to assess whether a meaningful CTR gap exists.

### 2. Historical CTR Estimation

Reference CTR is estimated using each page's recent historical performance.

The primary reference uses a rolling 84-day window.

When page-specific historical CTR is unavailable, the system uses broader historical references based on page type or overall website performance.

### 3. Machine Learning

The machine learning component estimates CTR using current search performance characteristics and historical features.

The selected model is `HistGradientBoostingRegressor`.

The model learns relationships between CTR and features such as:

- Impressions.
- Average search position.
- Page type.
- Calendar variables.
- Historical CTR.
- Historical impressions.
- Historical ranking positions.
- Historical page activity.

Historical features are calculated using 28-day, 84-day, 182-day, and 364-day rolling windows.

The model is trained using observations preceding the selected evaluation period.

### 4. Opportunity Selection

Each method is evaluated independently against the applicable eligibility criteria.

The estimated potential additional clicks are calculated as:

```text
Potential Additional Clicks =
    Impressions × (Expected CTR - Observed CTR)
```

When multiple methods identify an eligible opportunity, the lowest eligible expected CTR is selected.

```text
Final Expected CTR =
    Minimum of Eligible Expected CTR Estimates
```

All eligible opportunities are retained and sorted by their estimated additional click potential.

Cumulative coverage helps users allocate their available optimization resources.

Detailed methodology:

[CTR Opportunities Report](docs/CTR_OPPORTUNITIES_REPORT.md)

## Machine Learning Development

The model development process evaluated four regression algorithms.

| Model | Purpose |
|---|---|
| Linear Regression | Linear baseline |
| Ridge Regression | Regularized linear baseline |
| Random Forest | Nonlinear tree ensemble |
| Histogram Gradient Boosting | Efficient nonlinear boosting model |

The experimental design combined:

- Four regression algorithms.
- Three training eligibility scenarios.
- Two sample weighting strategies.

```text
4 Models × 3 Training Scenarios × 2 Weighting Strategies
= 24 Experiments
```

The dataset was divided chronologically.

| Dataset | Target Proportion |
|---|---:|
| Training | 70% |
| Validation | 15% |
| Test | 15% |

The primary model selection metric was impression-weighted mean absolute error.

### Selected Production Model

| Parameter | Configuration |
|---|---|
| Algorithm | Histogram Gradient Boosting |
| Training scenario | Moderate impression filtering |
| Sample weighting | Disabled during training |
| Historical windows | 28, 84, 182, 364 days |
| Random state | 42 |

### Final Test Evaluation

The selected model was compared against historical and statistical CTR estimation methods.

| Metric | Historical | Machine Learning | Statistical |
|---|---:|---:|---:|
| MAE | 0.018996 | 0.019530 | 0.033090 |
| RMSE | 0.069023 | 0.066102 | 0.074352 |
| Weighted MAE | 0.012867 | **0.012681** | 0.032470 |
| Weighted RMSE | 0.029602 | **0.028556** | 0.053601 |
| R-squared | 0.120484 | **0.193354** | -0.020577 |

The machine learning model achieved the lowest weighted MAE on the final test dataset.

Its weighted MAE was approximately 1.45% lower than the historical method and 60.94% lower than the statistical method.

However, the historical method achieved better validation weighted MAE and lower unweighted MAE on both evaluation datasets.

The statistical method serves a different analytical purpose by estimating peer-based CTR references.

These results describe CTR estimation performance rather than the accuracy of predicted SEO improvement.

The statistical significance of the observed differences has not been established.

For detailed experimental design, evaluation results, and limitations, see:

[Machine Learning](docs/MACHINE_LEARNING.md)

## Reports

### CTR Opportunities Report

Identifies and prioritizes eligible pages with estimated CTR improvement potential.

The primary Opportunities worksheet includes:

| Column | Description |
|---|---|
| Pages | Website page URL |
| Position | Average search position |
| Impressions | Search result impressions |
| Clicks | Current organic search clicks |
| CTR | Observed CTR |
| Expected CTR | Selected eligible reference CTR |
| Estimation Method | Method providing the selected estimate |
| Potential Extra Clicks | Estimated additional clicks |
| Cumulative Coverage | Cumulative share of estimated click potential |

The workbook also includes a summary, device-specific worksheets, and methodology documentation.

Device-specific worksheets require separate compatible device-level input data.

[CTR Opportunities Report Documentation](docs/CTR_OPPORTUNITIES_REPORT.md)

### CTR Performance Report

Provides a comprehensive analytical overview of all valid evaluated pages.

The report includes 28 analytical fields covering:

- Current search performance.
- Historical performance.
- Page-type comparisons.
- Rank-matched peer comparisons.
- Statistical reference CTR.
- Historical expected CTR.
- Machine learning expected CTR.
- CTR differences.
- Machine learning impression coverage.

Unlike the CTR Opportunities report, the performance report does not apply opportunity eligibility filters.

[CTR Performance Report Documentation](docs/CTR_PERFORMANCE_REPORT.md)

### Data Validation Report

Provides information about input data quality and processing results.

It helps users investigate invalid records, duplicate observations, missing values, and other data preparation issues before interpreting analytical results.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing and analysis |
| NumPy | Numerical calculations |
| Scikit-learn | Machine learning and preprocessing |
| SciPy | Scientific and statistical calculations |
| OpenPyXL | Excel report generation |
| Pytest | Automated testing |
| TOML | Technical configuration |
| Git | Version control |
| Google Search Console | Source data |
| Looker Studio | Source data export |

## Quick Start

SEO Insight supports two execution modes:

- Python-based execution from the source code.
- Portable Windows execution using a packaged application.

The portable application is designed to run without a separate Python installation. The multilingual Windows package must be rebuilt and validated before public release.

The following instructions describe source-code execution.

### 1. Obtain the Project

Clone the repository using its GitHub HTTPS URL:

```bash
git clone <repository-url>
```

Alternatively, download and extract the repository ZIP archive.

Navigate to the project root.

### 2. Create a Virtual Environment

Python 3.13 is recommended.

Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux and macOS:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Prepare Input Data

Export daily page-level Google Search Console data.

The required dataset includes:

```text
landing_page
date
impressions
clicks
CTR
avg_position
```

Place compatible input files in:

```text
data/raw/data_studio/pages/
```

Create the directory if necessary.

### 5. Configure Page Types

Review the website-specific URL patterns in:

```text
config/config.toml
```

Adapt the product, category, and article patterns to your website structure.

### 6. Configure User Inputs

Open the following file in the project root:

```text
User_Inputs.xlsx
```

Use the `Input Parameters` worksheet to configure the analysis without modifying Python source code or technical configuration files.

| Parameter | Default | Description |
|---|---|---|
| `analysis_period_days` | 30 | Evaluation period between 7 and 90 days |
| `run_ctr_opportunities_analysis` | Yes | Enable CTR Opportunities analysis |
| `run_ctr_performance_analysis` | Yes | Enable CTR Performance analysis |
| `export_ctr_opportunities_excel` | Yes | Export the CTR Opportunities Excel report |
| `export_ctr_opportunities_csv` | Yes | Export the CTR Opportunities diagnostic CSV |
| `export_ctr_performance_excel` | Yes | Export the CTR Performance Excel report |
| `report_language` | en | Analytical Excel report language |
| `minimum_potential_clicks_absolute` | 25 | Minimum estimated additional clicks |
| `minimum_potential_clicks_ratio` | 0.1% | Relative minimum additional click threshold |
| `minimum_ctr_improvement` | 0.5% | Minimum CTR improvement in percentage points |

The four optional parameters override their corresponding defaults in `config/config.toml`.

If an optional parameter is missing or its value is blank, the application uses the corresponding developer configuration.

Invalid user inputs are rejected with validation errors.

Technical settings, including machine learning parameters, database configuration, URL normalization, and page-type classification, remain in the developer configuration.

#### CTR Opportunity Thresholds

The opportunity thresholds control which pages qualify for inclusion in the primary CTR Opportunities worksheet.

- The absolute minimum click threshold must be a positive integer.
- The relative minimum click threshold must be greater than 0% and no more than 100%.
- The minimum CTR improvement must be between 0% and 100%, inclusive.

The effective minimum click threshold for each page type is the greater of:

- The configured absolute minimum click threshold.
- The configured relative threshold applied to the page type's observed clicks during the evaluation period.

For example, a minimum CTR improvement of 0.5% represents an absolute increase of 0.5 percentage points, such as an increase from 2% to 2.5%.

These settings affect opportunity eligibility and prioritization without changing the underlying statistical, historical, or machine learning CTR estimates.

The CTR Performance Report does not apply these opportunity eligibility thresholds. The separate device-specific analysis is not affected by these three overrides.

### 7. Configure Report Language

Set the `report_language` parameter in `User_Inputs.xlsx`.

| Language | Configuration value | Worksheet direction | Date format |
|---|---|---|---|
| English | `en` | Left-to-right | YYYY-MM-DD |
| Persian | `fa` | Right-to-left | YYYY/MM/DD |
| German | `de` | Left-to-right | DD.MM.YYYY |

English is the default language.

The selected language applies to both analytical Excel reports:

- CTR Opportunities Report.
- CTR Performance Report.

Worksheet names, column headers, section headings, categorical labels, methodology descriptions, and report messages are localized.

Numeric values, analytical calculations, opportunity eligibility, page ordering, and hyperlink destinations remain independent of the selected language.

Dates remain Gregorian in all supported languages. Native Excel numeric cells retain their numerical data types. Decimal and thousands separators displayed by Excel depend on its regional settings.

The data validation report, CSV schemas, output filenames, configuration keys, and terminal messages are not localized.

Additional languages can be introduced through complete translation catalogs in:

```text
src/presentation/translations/
```

See [Reporting Architecture](docs/REPORTING_ARCHITECTURE.md) for technical details.

Save and close `User_Inputs.xlsx` before running the application.

### 8. Run the Application

```bash
python main.py
```

### 9. Review Generated Reports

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

Generated outputs depend on the selected analyses and export settings.

For complete installation instructions, configuration details, input requirements, and troubleshooting, see:

[User Guide](docs/USER_GUIDE.md)

## Project Structure

```text
SEO Insight/
├── config/
├── data/
├── docs/
├── reports/
├── src/
│   ├── analysis/
│   │   ├── ctr_performance/
│   │   ├── machine_learning/
│   │   └── seo_opportunities/
│   ├── data/
│   │   ├── preparation/
│   │   └── validation/
│   ├── presentation/
│   │   ├── localization.py
│   │   └── translations/
│   │       ├── en.json
│   │       ├── fa.json
│   │       └── de.json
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

This structure highlights the primary application components.

Private data directories and generated analytical outputs are excluded from public version control.

## Documentation

| Document | Description |
|---|---|
| [User Guide](docs/USER_GUIDE.md) | Installation, configuration, execution, and troubleshooting |
| [Architecture and Data Flow](docs/ARCHITECTURE_AND_DATA_FLOW.md) | System architecture and processing workflow |
| [CTR Opportunities Report](docs/CTR_OPPORTUNITIES_REPORT.md) | Opportunity estimation, eligibility, and prioritization |
| [CTR Performance Report](docs/CTR_PERFORMANCE_REPORT.md) | Performance metrics and comparative analysis |
| [Machine Learning](docs/MACHINE_LEARNING.md) | Feature engineering, experiments, model selection, and evaluation |
| [Reporting Architecture](docs/REPORTING_ARCHITECTURE.md) | Report definitions, formatting, and export infrastructure |

<a name="automated-tests"></a>

## Testing

The project includes an extensive automated test suite covering:

- Data preparation and validation.
- Statistical CTR benchmarking.
- Historical feature engineering.
- Temporal data leakage prevention.
- Machine learning preprocessing.
- Model training and evaluation.
- Opportunity eligibility and prioritization.
- Report generation.
- Excel formatting.
- Translation catalog completeness and placeholder consistency.
- Multilingual report generation and worksheet direction.
- Localized dates and preservation of native Excel data types.
- Configuration and user input validation.
- Excel-based configuration overrides and precedence.
- Backward compatibility with earlier user input workbooks.
- Missing and blank optional parameter fallback.
- Percentage, language, and threshold validation.
- Integration of user settings with standalone and combined report execution.
- Preservation of developer configuration during user overrides.

Run the complete test suite:

```bash
python -m pytest -q
```

Latest recorded test results:

| Metric | Result |
|---|---:|
| Passed tests | 1,001 |
| Passed subtests | 7 |
| Failed tests | 0 |

### Multilingual Report Validation

The English, Persian, and German analytical Excel reports were generated using the same real-world input dataset and analytical configuration.

| Validation metric | Result |
|---|---:|
| Supported languages | 3 |
| Generated analytical workbooks | 6 |
| Worksheet comparisons | 14 |
| Detected mismatches | 0 |

The comparison verified numerical values, native dates, cell data types, worksheet structure, merged ranges, hyperlink destinations, selected translations, and applicable formatting requirements.

All three languages produced 2,359 analyzed pages, 82 eligible opportunities, and approximately 4,946 estimated additional clicks.

Device-specific worksheets contained no device-level observations in this validation dataset. Automated comparisons do not independently establish the semantic quality of every translation or the visual readability of every cell.

### User Input Configuration Validation

Excel-based configuration overrides were validated using the real-world evaluation dataset across three application executions.

| Metric | Default Settings | Modified Settings | Restored Settings |
|---|---:|---:|---:|
| Absolute minimum potential clicks | 25 | 75 | 25 |
| Relative minimum potential clicks | 0.1% | 0.3% | 0.1% |
| Minimum CTR improvement | 0.5 pp | 1.5 pp | 0.5 pp |
| Analyzed pages | 2,359 | 2,359 | 2,359 |
| Eligible opportunities | 82 | 14 | 82 |
| Estimated additional clicks | 4,945.78 | 1,881.69 | 4,945.78 |
| ML impression coverage | 100% | 100% | 100% |

The modified thresholds changed opportunity eligibility and prioritization while preserving the underlying analytical estimates.

After restoring the default settings, the following comparisons were completed:

| Validation | Result |
|---|---|
| Diagnostic CSV dimensions | 2,359 rows and 49 columns |
| Exact diagnostic CSV data comparison | Passed |
| CTR Opportunities worksheet names and cell values | Identical |
| CTR Performance worksheet names and cell values | Identical |

These results confirm reproducibility when restoring the original user settings for the evaluated dataset.

The comparisons use the initial execution of the updated application as the baseline. Excel comparisons cover worksheet names and cell values rather than complete workbook formatting or binary file equivalence.

Automated tests support software reliability and implementation correctness.

They do not independently establish the causal effectiveness of SEO recommendations.

## Business Value

SEO Insight helps businesses focus their existing optimization resources on website pages with greater estimated organic traffic improvement potential.

Potential benefits include:

- Reduced manual SEO analysis.
- More consistent opportunity identification.
- Data-driven optimization prioritization.
- Better allocation of existing marketing resources.
- Improved understanding of page-level search performance.
- Identification of opportunities to attract additional organic visitors.

The application identifies where further SEO investigation may be valuable.

It does not automatically implement website changes or guarantee additional traffic, conversions, or revenue.

## Data Privacy

The project was developed using anonymized real-world website performance data.

The public repository does not include:

- Original private Google Search Console exports.
- Private processed datasets.
- Confidential website identification mappings.
- Commercially sensitive generated reports.
- Local development environments.

Users must provide their own compatible datasets and ensure that they are authorized to process them.

## Limitations

- CTR estimates are observational rather than causal.
- Estimated additional clicks assume unchanged impressions.
- Machine learning performance has been evaluated on one website.
- The model does not explicitly incorporate search query text or search intent.
- Search result features and competitor behavior are not explicitly modeled.
- Historical CTR may not be reproducible.
- Prediction uncertainty is not currently calibrated for machine learning estimates.
- Opportunity thresholds may require adjustment for different websites.
- Current prioritization focuses on potential additional clicks rather than conversion or revenue optimization.
- Actual SEO improvement must be evaluated after implementing changes.

## Roadmap

Potential future extensions include:

- Query-level opportunity identification.
- Expanded device-specific analysis.
- Machine learning hyperparameter optimization.
- Calibrated prediction uncertainty.
- Evaluation across multiple independent websites.
- MySQL database integration.
- Business intelligence dashboards.
- Google Analytics 4 integration.
- Conversion and revenue analysis.
- Business-value-based opportunity prioritization.
- Controlled evaluation of actual SEO interventions.

These items represent potential future development rather than currently implemented capabilities.

## Contributors

| Name | Role |
|---|---|
| Mohammad Saadati | Lead Developer |
| Aruna Dineshkumar | Project Collaborator |

Developed as a final Data Science project at WBS Coding School.

## License

The public release license will be specified in the repository's `LICENSE` file.
