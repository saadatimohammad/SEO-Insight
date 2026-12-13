# User Guide

**English** | [فارسی](USER_GUIDE.fa.md) | [Deutsch](USER_GUIDE.de.md)

## 1. Introduction

SEO Insight is a Python-based application that analyzes Google Search Console data to identify opportunities for improving organic search performance.

The application provides two primary analytical reports:

- CTR Opportunities Report
- CTR Performance Report

It combines statistical analysis, historical performance analysis, and machine learning to estimate reference click-through rates and identify pages that may benefit from further SEO investigation.

The analytical Excel reports support English, Persian, and German.

This guide explains how to install, configure, and use the application with your own website data.

## 2. System Requirements

SEO Insight supports source-code execution and portable Windows execution.

### 2.1 Source-Code Execution

Before running SEO Insight from its source code, ensure that the following requirements are available:

- Python 3.13
- Git, if cloning the repository
- A terminal or command-line environment
- An Excel-compatible spreadsheet application
- Google Search Console performance data
- Sufficient available memory and disk space

The project was developed using Python 3.13 on Windows.

Compatibility with other Python versions and operating systems has not been comprehensively validated.

A MySQL server is not required for the current analytical workflow.

No Google API credentials or external machine learning API subscriptions are required.

### 2.2 Portable Windows Execution

The portable application is designed to include its Python runtime and required dependencies.

Requirements include:

- A compatible 64-bit Windows environment.
- Sufficient available memory and disk space.
- Permission to execute the application.
- Write access to the application directory.
- An Excel-compatible spreadsheet application.
- Compatible Google Search Console input data.

A separate Python installation, Git installation, or virtual environment is not required for portable execution.

An earlier portable build was successfully tested in Windows Sandbox without a separate Python installation.

The portable build with multilingual reporting and updated workbook configuration must be rebuilt and validated before public release.

## 3. Installation

Sections 3.1 through 3.5 describe source-code installation. Section 3.6 describes portable installation.

### 3.1 Obtain the Project

Download or clone the SEO Insight repository from GitHub.

To clone the repository, copy its GitHub HTTPS URL and run:

```bash
git clone <repository-url>
```

Replace `<repository-url>` with the actual repository URL.

Navigate to the downloaded project directory.

Alternatively, download the repository as a ZIP archive and extract its contents.

### 3.2 Create a Virtual Environment

Using a dedicated Python environment is recommended to prevent dependency conflicts with other projects.

#### Windows

```powershell
py -3.13 -m venv .venv
```

Activate the environment in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

#### Linux and macOS

```bash
python3.13 -m venv .venv
```

Activate the environment:

```bash
source .venv/bin/activate
```

### 3.3 Verify the Python Environment

```bash
python --version
```

The Python version should correspond to the intended project environment.

### 3.4 Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

The dependency file is located in the project root.

### 3.5 Verify the Installation

Run the automated test suite:

```bash
python -m pytest -q
```

The tests help verify that the application components behave as expected in the installed environment.

Resolve dependency or test failures before proceeding with analytical report generation.

### 3.6 Portable Windows Installation

Once a validated portable release is available:

1. Download the Windows release archive.
2. Extract the entire archive into a writable local directory.
3. Keep the executable and all supporting files together. Install the [Microsoft Visual C++ Redistributable (x64)](https://aka.ms/vc14/vc_redist.x64.exe) if required.
4. Configure the application using the instructions in Sections 6 and 7.
5. Supply compatible input data.
6. Run `Run SEO Insight.bat`.

Do not move the executable away from its supporting directories.

The portable application uses external configuration files, translation catalogs, and user input files.

No separate Python installation or virtual environment activation is required. The Microsoft Visual C++ Redistributable (x64) is required. The launcher copies the required runtime DLLs from Windows into the application directory. Always use the launcher instead of starting the executable directly.

Windows security policies may block unsigned applications. Do not disable security protections solely to run SEO Insight.

## 4. Preparing Google Search Console Data

### 4.1 Required Data

The current analytical workflow requires daily page-level Google Search Console performance data.

The required dimensions are:

- Landing Page
- Date

The required metrics are:

- Impressions
- Clicks
- CTR
- Average Position

The project was developed using data exported through Looker Studio.

Other data sources may be used if their files conform to the supported input schema.

### 4.2 Exporting Data Through Looker Studio

A typical data export workflow is:

1. Open Looker Studio.
2. Connect the relevant Google Search Console property.
3. Select the URL Impression data source.
4. Create a table containing the required dimensions and metrics.
5. Select the available historical date range.
6. Export the table as a CSV file.

When exporting data, ensure that the selected dimensions produce daily page-level observations.

Do not include additional dimensions such as query, country, or device in the standard page-level input unless the data has first been aggregated correctly.

Additional dimensions may produce multiple records for the same page and date.

For large datasets, export the data in smaller date ranges and place the resulting files in the same input directory.

Verify that the export process has not silently truncated the data.

### 4.3 Required Columns

The canonical page dataset contains the following fields:

| Column | Description |
|---|---|
| `landing_page` | Complete website page URL |
| `date` | Observation date |
| `impressions` | Number of search result impressions |
| `clicks` | Number of organic search clicks |
| `CTR` | Observed click-through rate |
| `avg_position` | Average search position |

Supported source aliases include:

| Source Column | Canonical Column |
|---|---|
| `url_clicks` | `clicks` |
| `url_ctr` | `CTR` |
| `site_ctr` | `CTR` |
| `average_position` | `avg_position` |

Column names are standardized during data preparation.

For manually prepared datasets, using the canonical column names is recommended.

### 4.4 Example Input File

The following example uses synthetic data.

```csv
landing_page,date,impressions,clicks,CTR,avg_position
https://example.test/blog/article-1,2026-09-01,1000,30,0.03,5.2
https://example.test/blog/article-1,2026-09-02,1200,48,0.04,4.8
https://example.test/item/product-1,2026-09-01,500,10,0.02,7.3
https://example.test/collection/category-1,2026-09-01,800,24,0.03,6.1
```

CTR is represented as a proportion:

```text
0.03 = 3%
```

The example illustrates the required structure only.

It does not contain sufficient historical observations to train a meaningful machine learning model.

### 4.5 Data Quality Requirements

The supplied data should satisfy the following conditions:

- Dates must be valid.
- Landing page URLs must be valid.
- Impressions must not be negative.
- Clicks must not be negative.
- Clicks must not exceed impressions.
- CTR must be between zero and one after normalization.
- Average search position must be valid.
- Each landing page and date combination should represent a unique observation.

The data preparation pipeline validates and standardizes input records before analytical processing.

Invalid or duplicate records may be rejected or removed according to the implemented validation rules.

### 4.6 Recommended Historical Data

The application uses historical observations for:

- Statistical peer benchmarking
- Historical CTR comparisons
- Machine learning training
- Rolling historical features

The machine learning component uses historical windows of:

| Window | Duration |
|---|---:|
| Short-term | 28 days |
| Medium-term | 84 days |
| Long-term | 182 days |
| Extended | 364 days |

Providing approximately 12 months or more of historical data before the evaluation period is recommended where available.

This is a recommendation rather than a strict minimum requirement.

Shorter datasets may still be usable, but historical coverage and model reliability may be reduced.

Providing sufficient data before the selected evaluation period is essential for production model training.

## 5. Input Directory Structure

Place page-level input files in:

```text
data/raw/data_studio/pages/
```

Create the directory if it is not present in the downloaded repository.

Example:

```text
data/
└── raw/
    └── data_studio/
        └── pages/
            ├── pages_2025_06.csv
            ├── pages_2025_07.csv
            ├── pages_2025_08.csv
            └── pages_2026_09.csv
```

The data preparation pipeline discovers and processes compatible files in the configured input directory.

The standard workflow prepares the page dataset and saves the cleaned result as:

```text
data/processed/pages_clean.csv
```

### Additional Dataset Types

The data preparation architecture also supports site-level and query-level datasets.

```text
data/raw/data_studio/
├── site/
├── pages/
└── queries/
```

However, the current CTR analytical reports require only the page dataset.

Site and query data are not required for standard execution.

## 6. Configuring Page Types

Before running the analysis on a new website, review its URL structure.

SEO Insight classifies pages using configurable URL patterns.

Open:

```text
config/config.toml
```

Locate:

```toml
[ctr_opportunities.page_type_patterns]

product = ["/item/"]
category = ["/collection/"]
article = ["/blog/"]
```

These are the default patterns used by the development website.

They should not be assumed to match every website.

For example, a website with different URL conventions might use:

```toml
[ctr_opportunities.page_type_patterns]

product = ["/products/", "/product/"]
category = ["/categories/", "/collections/"]
article = ["/blog/", "/articles/"]
```

Pages that do not match a configured pattern are classified as `other`.

### Why Page Classification Matters

Product pages, category pages, and articles may exhibit different CTR behavior.

Page classification influences:

- Statistical peer selection
- Historical fallback references
- Machine learning features
- Training eligibility thresholds
- Minimum additional click requirements
- Opportunity prioritization

Incorrect page classification can reduce the relevance of analytical estimates.

Review the configured patterns before analyzing a different website.

### 6.1 Configuring Report Language

Open `User_Inputs.xlsx` in the project root and set `report_language` in the `Input Parameters` worksheet. A missing or blank value uses the developer configuration in `config/config.toml`.

Select one of the following language codes:

| Language | Code | Worksheet Direction | Date Format |
|---|---|---|---|
| English | `"en"` | Left-to-right | YYYY-MM-DD |
| Persian | `"fa"` | Right-to-left | YYYY/MM/DD |
| German | `"de"` | Left-to-right | DD.MM.YYYY |

English is the default language.

Save and close the workbook before running the application.

The selected language applies to both analytical Excel reports:

- CTR Opportunities Report
- CTR Performance Report

The localized content includes:

- Worksheet names.
- Column headers.
- Section headings.
- Categorical labels.
- Methodology and glossary descriptions.
- Report messages.

Persian worksheets use right-to-left presentation. URLs retain left-to-right reading direction.

All supported languages use Gregorian dates.

Numeric cells retain their numerical data types. Date fields representing actual dates retain native Excel date values.

Excel may display decimal and thousands separators according to its regional settings.

Changing the report language does not change:

- Analytical calculations.
- Machine learning predictions.
- Opportunity eligibility.
- Page ordering.
- Numerical results.
- Hyperlink destinations.

The data validation report, CSV schemas, output filenames, configuration keys, and terminal messages remain independent of the selected report language.

The worksheet and column names used throughout this guide refer to the English reports. Their localized equivalents appear when another language is selected.

Additional languages can be introduced through complete translation catalogs. See [Reporting Architecture](REPORTING_ARCHITECTURE.md).

## 7. Configuring User Inputs

The primary user configuration file is:

```text
User_Inputs.xlsx
```

Open the workbook and locate the worksheet:

```text
Input Parameters
```

The application reads parameter names from column A and their corresponding values from column B.

Do not rename the worksheet or modify the parameter names.

### 7.1 Available Parameters

| Parameter | Accepted Values | Purpose |
|---|---|---|
| `analysis_period_days` | Integer from 7 to 90 | Number of calendar days included in the evaluation period |
| `run_ctr_opportunities_analysis` | Yes / No | Enable the CTR Opportunities analysis |
| `run_ctr_performance_analysis` | Yes / No | Enable the CTR Performance analysis |
| `export_ctr_opportunities_excel` | Yes / No | Generate the opportunity Excel workbook |
| `export_ctr_opportunities_csv` | Yes / No | Generate the opportunity CSV |
| `export_ctr_performance_excel` | Yes / No | Generate the performance Excel workbook |

The Yes and No values are case-insensitive.

The six parameters above are required. The following four parameters are optional:

| Parameter | Default | Accepted Values | Purpose |
|---|---|---|---|
| `report_language` | en | Installed language code (en, fa, de) | Language of both analytical Excel reports |
| `minimum_potential_clicks_absolute` | 25 | Positive integer | Absolute minimum estimated additional clicks |
| `minimum_potential_clicks_ratio` | 0.1% | Greater than 0%, up to 100% | Relative minimum additional clicks by page type |
| `minimum_ctr_improvement` | 0.5% | 0% to 100%, inclusive | Minimum absolute CTR improvement in percentage points |

A valid nonblank optional value overrides the corresponding developer configuration for the current execution. Missing or blank optional values use the developer configuration. Earlier workbooks containing only the six required parameters remain supported. Invalid nonblank values cause a validation error rather than silently falling back.

Percentage values may be entered as Excel percentages, percentage text (such as `0.1%`), or decimal proportions (such as `0.001`). For minimum CTR improvement, `0.5%` or `0.005` means 0.5 percentage points, for example an increase from 2% to 2.5%.

Duplicate or unknown parameter names are not accepted.

### 7.2 Analysis Period

The analysis period determines how many recent calendar days are evaluated.

Examples:

| Value | Typical Use |
|---:|---|
| 7 | Short-term performance investigation |
| 14 | Recent performance monitoring |
| 30 | Monthly-scale analysis |
| 60 | Longer performance comparison |
| 90 | Quarterly-scale investigation |

The evaluation period is based on the latest eligible observation date available in the dataset.

It is not necessarily based on the current system date.

For example, if the latest eligible observation is September 30, 2026, a 30-day evaluation period covers September 1 through September 30, 2026.

A 30-day period is not always equivalent to a calendar month.

### 7.3 Recommended First Run

The following configuration enables both analytical reports and all supported user-selectable exports.

| Parameter | Example Value |
|---|---|
| `analysis_period_days` | 30 |
| `run_ctr_opportunities_analysis` | Yes |
| `run_ctr_performance_analysis` | Yes |
| `export_ctr_opportunities_excel` | Yes |
| `export_ctr_opportunities_csv` | Yes |
| `export_ctr_performance_excel` | Yes |
| `report_language` | en |
| `minimum_potential_clicks_absolute` | 25 |
| `minimum_potential_clicks_ratio` | 0.1% |
| `minimum_ctr_improvement` | 0.5% |

Save and close the workbook before executing the application.

### 7.4 Configuration Validation

The application validates the user settings before starting the analytical workflow.

The following rules apply:

- The analysis period must be an integer between 7 and 90.
- Report and export selections must use Yes or No.
- All required parameters must be present.
- Parameter names must not be duplicated or unknown.
- A nonblank report language must correspond to an installed translation catalog; language codes are case-insensitive.
- The absolute minimum click threshold must be a positive integer.
- The relative minimum click threshold must be greater than 0% and no more than 100%.
- The minimum CTR improvement must be between 0% and 100%, inclusive.
- Missing or blank optional parameters use developer defaults; invalid nonblank values are rejected.
- At least one opportunity export must be enabled when the CTR Opportunities analysis is enabled.
- Excel export must be enabled when the CTR Performance analysis is enabled.

If both analyses are disabled, the application exits without modifying existing reports.

## 8. Running SEO Insight

### Source-Code Execution

Open a terminal in the project root.

Ensure that the intended Python environment is active.

Run:

```bash
python main.py
```

### Portable Windows Execution

Open the extracted application directory and double-click:

```text
Run SEO Insight.bat
```

Alternatively, execute the application from Command Prompt:

```cmd
"Run SEO Insight.bat"
```

The application automatically performs the selected workflow in either execution mode.

The same input files, configuration settings, analytical methods, and report language settings apply to both execution modes.

### 8.1 Execution Sequence

```mermaid
flowchart TD
    A[Load User Inputs] --> B[Prepare Page Data]
    B --> C[Generate Validation Report]
    C --> D[Train Machine Learning Model]
    D --> E[Generate Shared CTR Estimates]
    E --> F{Selected Analyses}
    F --> G[CTR Opportunities]
    F --> H[CTR Performance]
    G --> I[Selected Exports]
    H --> I
```

The machine learning model is trained once during standard execution.

Its page-level predictions are shared between the selected analytical reports.

### 8.2 Execution Duration

Execution time depends on:

- Dataset size
- Number of input files
- Available memory
- CPU performance
- Historical data volume
- Number of evaluated pages
- Selected reports and exports

Large datasets may require substantially more processing time than smaller datasets.

### 8.3 Existing Outputs

The standard application workflow enables saving and overwriting prepared datasets.

Generated reports use predefined output paths.

Repeated execution may replace existing output files.

If historical report versions must be preserved, copy them to a separate archive before running the application again.

Disabling a report does not necessarily remove previously generated files.

Always check output modification dates to confirm that a report belongs to the latest execution.

## 9. Generated Outputs

Depending on the selected analyses and exports, the application generates the following files:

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

Output directories are created as required by the corresponding workflows.

### Output Reference

| File | Purpose |
|---|---|
| `data_validation_report.xlsx` | Input data quality and processing results |
| `ctr_opportunities.xlsx` | Prioritized optimization opportunities |
| `ctr_opportunities.csv` | Detailed opportunity analysis and diagnostics |
| `ctr_performance_analysis.xlsx` | Comprehensive page-level performance analysis |
| `ctr_ml_analysis.csv` | Daily historical and machine learning CTR estimates |

The machine learning CSV is generated by the shared analytical workflow and does not have a separate export selection in the user input workbook.

## 10. Reviewing the Data Validation Report

Before interpreting the analytical reports, review:

```text
reports/data_validation_report.xlsx
```

The validation report provides information about the input data preparation process.

Review indicators such as:

- Input record counts
- Accepted records
- Rejected records
- Duplicate records
- Invalid numerical values
- Missing values
- Source file processing results

Unexpectedly large numbers of rejected records should be investigated before using the analytical results.

A successfully generated report does not necessarily mean that the source dataset is complete or representative.

Data quality directly influences the reliability of subsequent analysis.

## 11. Using the CTR Opportunities Report

Open:

```text
reports/seo_opportunities/ctr_opportunities.xlsx
```

### 11.1 Summary Worksheet

Start with the Summary worksheet.

Review:

- Evaluation period
- Historical data period
- Number of analyzed pages
- Number of identified opportunities
- Current clicks and impressions
- Estimated additional clicks
- Illustrative opportunity-adjusted performance

The estimated additional clicks describe potential improvement under the analytical assumptions.

They do not represent measured traffic growth.

### 11.2 Opportunities Worksheet

The Opportunities worksheet contains all eligible page-level opportunities.

The three opportunity thresholds in `User_Inputs.xlsx` control eligibility for this primary worksheet. The effective minimum additional clicks for each page type is the greater of the absolute minimum and the relative threshold applied to observed evaluation-period clicks for that page type. Changing these thresholds can change the selected estimation method, final estimated click potential, and page ordering without changing the underlying individual CTR estimates.

| Column | Meaning |
|---|---|
| Pages | Website page URL |
| Position | Average search position |
| Impressions | Search result impressions |
| Clicks | Current organic search clicks |
| CTR | Current click-through rate |
| Expected CTR | Selected eligible reference CTR |
| Estimation Method | Method providing the selected estimate |
| Potential Extra Clicks | Estimated additional clicks |
| Cumulative Coverage | Cumulative share of total estimated click potential |

Pages are sorted by estimated potential additional clicks in descending order.

### 11.3 Estimation Methods

The Estimation Method column identifies the analytical method selected for each opportunity.

The three possible estimation approaches are:

- Statistical peer comparison
- Historical CTR estimation
- Machine learning estimation

Each method is evaluated independently.

When multiple methods identify an eligible opportunity, the lowest eligible expected CTR is selected.

### 11.4 Prioritizing Opportunities

Consider the following illustrative results:

| Page | Potential Extra Clicks | Cumulative Coverage |
|---|---:|---:|
| Page A | 500 | 50% |
| Page B | 300 | 80% |
| Page C | 150 | 95% |
| Page D | 50 | 100% |

A business with limited resources may choose to investigate Page A and Page B first.

Together, these pages represent 80% of the total estimated additional click potential.

All eligible opportunities remain available in the report.

The application does not automatically discard opportunities beyond an 80% coverage threshold.

### 11.5 Device-Specific Worksheets

The workbook also contains:

- Mobile Opportunities
- Desktop Opportunities

These worksheets require compatible device-level input data.

The standard application entry point does not supply separate device files.

Consequently, the device-specific worksheets may contain no opportunities.

This does not indicate that the primary page-level analysis failed. The device-specific analysis is independent of the three user-configurable combined opportunity thresholds.

### 11.6 Methodology and Glossary

Review the Methodology & Glossary worksheet to understand:

- Analytical terminology
- CTR calculations
- Opportunity selection
- Estimated click potential
- Interpretation of report values

For detailed technical methodology, see:

[CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)

## 12. Using the CTR Performance Report

Open:

```text
reports/ctr_performance/ctr_performance_analysis.xlsx
```

The CTR Performance report provides a broader view of website performance.

Unlike the primary Opportunities worksheet, it includes all valid evaluated pages with positive impressions, regardless of opportunity eligibility. The three user-configurable opportunity thresholds do not filter this report.

### 12.1 All Pages Worksheet

The All Pages worksheet includes:

- Current impressions and clicks
- Current CTR
- Average search position
- Historical performance metrics
- Page-type comparisons
- Rank-matched peer comparisons
- Statistical expected CTR
- Historical expected CTR
- Machine learning expected CTR
- Machine learning coverage
- CTR differences

Use this report to investigate both strong and weak page performance.

### 12.2 Interpreting CTR Differences

CTR differences in the performance report are generally calculated as:

```text
Observed CTR - Reference CTR
```

| Result | Interpretation |
|---|---|
| Positive | Current CTR is above the reference |
| Zero | Current CTR equals the reference |
| Negative | Current CTR is below the reference |

For machine learning comparisons, the observed CTR of the covered observations is used.

A negative difference does not automatically mean that the page qualifies as an optimization opportunity.

### 12.3 Interpreting Machine Learning Coverage

Machine learning impression coverage describes how much of the evaluated search exposure is represented by available model estimates.

A coverage value of 100% means that all evaluated impressions are represented.

It does not mean that the model has 100% prediction accuracy.

### 12.4 Methodology and Glossary

The Methodology & Glossary worksheet explains the report fields, calculations, and interpretation.

For detailed technical methodology, see:

[CTR Performance Report](CTR_PERFORMANCE_REPORT.md)

## 13. Investigating Identified Opportunities

SEO Insight identifies pages that may benefit from further investigation.

It does not automatically determine the exact cause of CTR underperformance.

For each prioritized page, consider reviewing:

1. Search queries associated with the page.
2. Search intent and content relevance.
3. Page title.
4. Meta description.
5. Competing search results.
6. Search result appearance.
7. Structured data.
8. Changes in ranking position.
9. Changes in query composition.
10. Device-specific performance.
11. Commercial relevance and conversion potential.

Some of these investigations require additional data or external SEO tools.

They are recommended follow-up activities rather than automatically implemented SEO Insight features.

## 14. Advanced Configuration

Most users only need to modify:

- `User_Inputs.xlsx`
- Website-specific page-type patterns in `config/config.toml`

Report language and the three opportunity thresholds can be configured directly in the workbook. Developer configuration remains unchanged when workbook overrides are applied.

Advanced analytical settings are available in:

```text
config/config.toml
```

### 14.1 Opportunity Thresholds

The developer configuration includes the following defaults. The three opportunity thresholds are overridden by valid nonblank workbook values; the peer and historical impression settings remain technical configuration:

```toml
[ctr_opportunities]

minimum_effective_peers = 3.0
minimum_historical_impressions = 10
minimum_potential_clicks_ratio = 0.001
minimum_potential_clicks_absolute = 25
minimum_ctr_improvement = 0.005
```

### Minimum Effective Peers

Controls the minimum effective peer support required by the statistical opportunity methodology.

```toml
minimum_effective_peers = 3.0
```

### Minimum Historical Impressions

Controls the minimum exposure required for descriptive historical comparison windows.

```toml
minimum_historical_impressions = 10
```

This setting does not define the minimum impressions for every machine learning training observation.

### Minimum Relative Click Potential

Defines the relative minimum additional click requirement based on total evaluation-period clicks for each page type.

```toml
minimum_potential_clicks_ratio = 0.001
```

The value `0.001` represents 0.1%.

### Minimum Absolute Click Potential

Defines the absolute minimum additional click requirement.

```toml
minimum_potential_clicks_absolute = 25
```

The effective minimum is the larger of the absolute and relative thresholds.

### Minimum CTR Improvement

Defines the minimum absolute difference between expected and observed CTR.

```toml
minimum_ctr_improvement = 0.005
```

The value `0.005` represents 0.5 percentage points.

### Threshold Selection

Lower thresholds may identify more opportunities, including opportunities with limited estimated impact.

Higher thresholds may produce a smaller and more selective opportunity list.

The default settings are operational prioritization choices rather than universal SEO standards.

Users should consider website traffic volume, available resources, and business objectives before changing them. Adjust the three opportunity thresholds in `User_Inputs.xlsx` rather than editing the developer defaults for routine analysis.

### 14.2 Machine Learning Configuration

Machine learning settings and model hyperparameters are available in:

```text
config/config.toml
```

The production workflow uses:

- Histogram Gradient Boosting
- Training scenario B
- Unweighted model fitting
- Historical rolling-window features

The production workflow explicitly selects its model and training strategy.

Not every general machine learning configuration option changes the production workflow.

Users should understand the implementation before modifying model settings.

For detailed methodology, see:

[Machine Learning](MACHINE_LEARNING.md)

### 14.3 Report Appearance

Excel appearance settings are available in:

```text
config/reporting.toml
```

Default settings:

```toml
[excel]

url_width = 68
min_width = 5
max_width = 70
width_padding = 2
hyperlink_color = "0563C1"
```

These settings control shared report appearance.

They do not change analytical thresholds or model predictions.

For more information, see:

[Reporting Architecture](REPORTING_ARCHITECTURE.md)

### 14.4 Translation Catalogs

Translation catalogs are located in:

```text
src/presentation/translations/
```

The application currently provides:

- `en.json` — English.
- `fa.json` — Persian.
- `de.json` — German.

Each additional translation catalog must contain the complete set of required translation keys and compatible formatting placeholders.

Translation files must use valid JSON and UTF-8 encoding.

The effective language code, selected in `User_Inputs.xlsx` or inherited from developer configuration, must correspond to an installed translation catalog.

Missing translation keys are not silently replaced with English text.

Additional language-specific formatting or direction settings may require changes to the localization infrastructure.

For technical implementation details, see:

[Reporting Architecture](REPORTING_ARCHITECTURE.md)

## 15. Updating Website Data

SEO Insight can be executed repeatedly as new Search Console data becomes available.

Recommended update workflow:

1. Export the latest daily page-level performance data.
2. Place the new compatible files in the page input directory.
3. Retain the historical data required for training and comparisons.
4. Avoid conflicting records for the same page and date.
5. Review the user input settings.
6. Archive existing reports if required.
7. Run the application again.
8. Review the updated data validation report.
9. Inspect the newly generated analytical reports.

The production model is retrained using the historical data available before the selected evaluation period.

The current application does not require users to manually update a permanently stored pretrained model.

## 16. Troubleshooting

### Python Command Is Not Recognized

Verify that Python is installed and accessible from the terminal.

On Windows, try:

```powershell
py -3.13 --version
```

Confirm that the intended virtual environment is active.

### Missing Python Dependency

If execution fails because a required Python package cannot be imported, run:

```bash
python -m pip install -r requirements.txt
```

Confirm that dependencies are installed in the same environment used to execute the application.

### Virtual Environment Activation Is Blocked

Some Windows configurations restrict PowerShell script execution.

The application can be executed directly using the virtual environment's Python executable:

```powershell
.\.venv\Scripts\python.exe main.py
```

This avoids changing system-wide PowerShell security settings.

### Unsupported Report Language

Open `User_Inputs.xlsx` and verify the `report_language` value. If it is missing or blank, check the fallback setting in `config/config.toml` under `[reporting]`.

Ensure that the selected language code corresponds to an installed translation catalog.

The standard supported codes are `en`, `fa`, and `de`.

### Missing or Invalid Translation Catalog

Verify that the required JSON file exists in:

```text
src/presentation/translations/
```

Check that the file contains valid JSON, uses UTF-8 encoding, and includes all required translation keys and placeholders.

Restore the original translation catalog if it has been modified incorrectly.

### Report Language Has Not Changed

Verify that:

- The correct `User_Inputs.xlsx` workbook was edited, saved, and closed.
- If the language value is missing or blank, the developer configuration contains the intended fallback.
- The intended report language was selected.
- The analytical report was enabled.
- Excel export was enabled.
- The previous output workbook was closed.
- The application completed successfully.

Check the modification date of the generated workbook.

Existing reports are not translated automatically. Run the application again to generate reports in the selected language.

### Unexpected Number or Date Formatting

Excel may use regional settings when displaying numerical values.

Different decimal or thousands separators do not necessarily indicate incorrect analytical results.

Dates remain Gregorian in English, Persian, and German reports.

### Portable Application Is Blocked by Windows

Windows security policies may prevent unsigned executables from running.

Verify the source and integrity of the downloaded application.

Do not disable Windows security protections to bypass execution restrictions.

Source-code execution remains an alternative when the portable executable cannot be used.

### No Input Files Found

Verify that compatible page-level input files exist in:

```text
data/raw/data_studio/pages/
```

Check that the files are readable and have supported formats.

### Missing Required Columns

Review the input schema described in Section 4.

Ensure that the exported dataset includes all required dimensions and metrics.

### Duplicate Page-Date Observations

Check whether:

- Exported date ranges overlap.
- Multiple exports contain the same observations.
- Additional dimensions were included.
- Conflicting versions of the same records exist.

Review the validation report to understand how duplicate records were processed.

### Invalid User Input Parameters

Open:

```text
User_Inputs.xlsx
```

Verify:

- The worksheet is named `Input Parameters`.
- All six required parameter names are present.
- Optional parameter names are correct and not duplicated.
- Nonblank optional language and threshold values satisfy the rules in Section 7.
- Percentages are entered correctly (for example, `0.1%` or `0.001`, not `0.1` for a 0.1% threshold).
- The analysis period is between 7 and 90.
- Yes and No values are valid.
- Enabled reports have the required export selections.

Save the workbook and run the application again.

### Insufficient Historical Data

Machine learning training requires valid observations before the selected evaluation period.

If insufficient historical data is available:

- Provide additional historical exports.
- Review the available date range.
- Consider a shorter evaluation period.
- Check whether training eligibility filters remove too many observations.

Shortening the evaluation period does not guarantee that the remaining training data will be sufficient.

### Incorrect Page Classification

Review:

```text
config/config.toml
```

Ensure that the configured URL patterns match the website's actual structure.

Pages classified as `other` may indicate missing or incorrect classification patterns.

### No Opportunities Identified

An empty opportunity report does not necessarily indicate an application error.

Possible explanations include:

- No pages satisfy the configured eligibility criteria.
- Estimated CTR gaps are too small.
- Estimated additional clicks are below the minimum threshold.
- Search positions are outside the opportunity focus range.
- Statistical peer support is insufficient.
- Historical or machine learning coverage is incomplete.

Review the CTR Performance report and the detailed opportunity CSV before changing thresholds. Check the three threshold values in `User_Inputs.xlsx` and their effective values in the terminal output. Missing or blank optional values use the developer configuration.

Do not reduce analytical thresholds solely to force the application to produce opportunities.

### Empty Mobile or Desktop Worksheets

The standard workflow does not provide separate device-level input files.

Empty device-specific worksheets are therefore expected during normal page-level execution.

### Excel File Cannot Be Saved

An existing output workbook may be open in Excel or another spreadsheet application.

Close the workbook and run the application again.

Also verify that the output directory is writable.

### Old Reports Are Still Present

Disabling an analysis does not necessarily delete reports generated during earlier executions.

Check file modification dates and the evaluation period displayed inside each report.

Archive or remove obsolete outputs manually when appropriate.

### Unexpected Differences from Google Search Console

Page-level aggregated metrics may differ from property-level Search Console metrics.

Possible reasons include:

- Different aggregation levels
- Different date ranges
- Different filters
- Incomplete exports
- URL quality exclusions
- Duplicate or invalid record handling

Compare datasets using equivalent aggregation levels and filters.

### High Memory Usage

For large datasets:

- Close unnecessary applications.
- Ensure sufficient available memory.
- Review the size of the input dataset.
- Avoid including unnecessary dimensions.

Although input preparation supports chunk-based processing, subsequent analytical and machine learning operations may require complete datasets in memory.

## 17. Data Privacy

Users are responsible for ensuring that they are authorized to process the supplied website data.

Search Console datasets and generated reports may contain sensitive information, including:

- Website URLs
- Search performance metrics
- Commercial performance indicators
- Historical business information

Do not publish private input data or generated reports without appropriate authorization.

When sharing anonymized datasets, ensure that original URL mappings and other identifying information remain private.

Anonymization does not automatically remove every commercially sensitive detail.

The public repository does not include the original private development dataset.

## 18. Understanding the Results

SEO Insight provides analytical estimates rather than guaranteed outcomes.

Estimated additional clicks assume that impressions remain unchanged.

Actual results may be influenced by:

- Search demand
- Ranking changes
- Search intent
- Competitor activity
- Search result features
- Brand recognition
- Content changes
- Search engine updates

The application does not establish that a specific SEO intervention will produce the estimated CTR improvement.

Estimated additional clicks should not automatically be interpreted as additional customers, revenue, or profit.

Actual improvement should be evaluated using subsequent performance measurements and suitable experimental methods.

## 19. Quick Start Checklist

Before execution:

- [ ] Obtain the project.
- [ ] Install Python 3.13.
- [ ] Create and activate a virtual environment.
- [ ] Install project dependencies.
- [ ] Run the automated tests.
- [ ] Export daily page-level Search Console data.
- [ ] Place input files in the page input directory.
- [ ] Configure website-specific URL patterns.
- [ ] Select the report language and opportunity thresholds in `User_Inputs.xlsx`.
- [ ] Configure the remaining user inputs, save, and close the workbook.

Run:

```bash
python main.py
```

After execution:

- [ ] Review the data validation report.
- [ ] Verify the evaluation period.
- [ ] Open the CTR Opportunities report.
- [ ] Review the estimated additional clicks.
- [ ] Investigate prioritized pages.
- [ ] Open the CTR Performance report.
- [ ] Archive reports when required.
- [ ] Measure actual performance after implementing SEO changes.

### Portable Windows Checklist

For portable execution, replace the Python installation and environment preparation steps with:

- [ ] Obtain a validated portable Windows release.
- [ ] Extract the complete application archive.
- [ ] Keep all supporting files and directories together.
- [ ] Ensure Microsoft Visual C++ Redistributable (x64) is installed.
- [ ] Prepare the input data and application settings.
- [ ] Select the report language and opportunity thresholds in `User_Inputs.xlsx`, then save and close it.
- [ ] Close existing output workbooks.
- [ ] Run `Run SEO Insight.bat`.
- [ ] Review the generated reports.

## 20. Additional Documentation

For more detailed technical information, see:

- [Architecture and Data Flow](ARCHITECTURE_AND_DATA_FLOW.md)
- [CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)
- [CTR Performance Report](CTR_PERFORMANCE_REPORT.md)
- [Machine Learning](MACHINE_LEARNING.md)
- [Reporting Architecture](REPORTING_ARCHITECTURE.md)
- [Project README](../README.md)
