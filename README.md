
**Language:** English | [فارسی](README.fa.md)

# SEO Insight

A modular, data-driven Python system for analyzing organic search performance and identifying actionable SEO growth opportunities.

## Overview

SEO Insight transforms Google Search Console data into actionable insights, helping SEO specialists and digital marketing teams identify underperforming pages, prioritize optimization opportunities, and estimate potential organic traffic growth.

The project combines data engineering, statistical analysis, SEO analytics, and automated reporting within a configurable and extensible architecture.

Developed as a Data Science capstone project at WBS Coding School.

## Key Features

- Automated data ingestion from CSV and Excel files
- Memory-efficient, chunk-based data processing
- Data cleaning and validation
- Cross-file duplicate detection
- URL quality assessment
- Historical and peer-based CTR benchmarking
- Statistical identification of CTR opportunities
- Potential click growth estimation
- Opportunity prioritization
- Automated Excel reporting
- Configurable analysis parameters
- Automated testing

## Data Sources

The project uses Google Search Console data exported through Looker Studio.

| Dataset | Dimensions |
|---|---|
| Site | Date, Country, Device |
| Pages | Landing Page, Date |
| Queries | Query, Date, Country, Device |

Core metrics include:

- Impressions
- Clicks
- Click-through rate (CTR)
- Average search position

## Analytical Reports

### CTR Opportunities

Identifies pages with potential for CTR improvement by comparing observed performance against historical and peer-based benchmarks.

The report helps prioritize SEO optimization efforts based on statistical evidence and estimated additional clicks.

Output:

`reports/seo_opportunities/ctr_opportunities.xlsx`

### CTR Performance

Evaluates page-level CTR performance using historical and peer comparisons, providing a broader view of organic search performance.

Output:

`reports/ctr_performance/ctr_performance_analysis.xlsx`

### Data Validation

Provides an overview of data quality, accepted and rejected records, duplicate detection, and source-level processing statistics.

Output:

`reports/data_validation_report.xlsx`

## Statistical Methodology

The statistical analysis combines several techniques:

- Impression-weighted CTR aggregation
- Historical reference periods
- Gaussian kernel smoothing
- Position-based CTR benchmarking
- Wilson score intervals
- Statistical evidence assessment
- Potential additional click estimation

The analysis distinguishes between observed CTR performance, estimated reference CTR, and potential optimization opportunities.

Estimated additional clicks represent analytical opportunities rather than guaranteed outcomes.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Statistical Analysis | Wilson Score Interval, Gaussian Kernel Smoothing |
| Temporary Data Validation | SQLite |
| Reporting | OpenPyXL, Excel |
| Testing | Pytest, Unittest |
| Configuration | TOML, Excel |
| Version Control | Git |

## Project Structure

```text
SEO Insight/
├── config/
│   ├── config.toml
│   ├── reporting.toml
│   └── settings.py
├── data/
│   ├── raw/
│   │   └── data_studio/
│   │       ├── site/
│   │       ├── pages/
│   │       └── queries/
│   └── processed/
├── docs/
├── reports/
├── src/
│   ├── analysis/
│   ├── data/
│   │   ├── preparation/
│   │   └── validation/
│   ├── presentation/
│   ├── reporting/
│   └── user_inputs/
├── tests/
├── .gitignore
├── main.py
├── run_ctr_opportunities.py
├── run_ctr_performance.py
├── User_Inputs.xlsx
├── requirements.txt
├── README.md
└── README.fa.md
```

Data and report directories are used locally and are not included in version control.

## Installation

Python 3.13 is the current development and testing environment.

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

### 1. Prepare the input data

Export compatible Google Search Console datasets through Looker Studio.

Place the input files in the appropriate directories:

```text
data/raw/data_studio/site/
data/raw/data_studio/pages/
data/raw/data_studio/queries/
```

Create these directories locally if they do not exist.

### 2. Configure the analysis

Use `User_Inputs.xlsx` to configure the available analysis parameters and select the reports to generate.

Additional technical settings are available in:

- `config/config.toml`
- `config/reporting.toml`
- `config/settings.py`

### 3. Run the application

Execute the following command from the project root:

```bash
python main.py
```

Generated reports are stored in the `reports/` directory.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -q
```

Latest statistical baseline test results:

| Metric | Result |
|---|---:|
| Passed tests | 128 |
| Passed subtests | 7 |
| Failed tests | 0 |

The automated tests cover data loading, cleaning, validation, duplicate detection, URL quality, CTR calculations, opportunity prioritization, and reporting.

## Documentation

Additional technical documentation is available in the `docs/` directory:

- [Architecture and Data Flow](docs/ARCHITECTURE_AND_DATA_FLOW.md)
- [CTR Performance Report](docs/CTR_PERFORMANCE_REPORT.md)
- [Reporting Architecture](docs/REPORTING_ARCHITECTURE.md)

## Business Value

SEO Insight is designed to help businesses:

- Identify organic search growth opportunities.
- Prioritize SEO activities based on data.
- Allocate optimization resources more effectively.
- Reduce manual analytical and reporting workloads.
- Identify opportunities to increase organic traffic without necessarily increasing advertising expenditure.
- Support data-driven digital marketing decisions.

## Data Privacy

The following files and directories are excluded from version control:

- Raw datasets
- Processed datasets
- Generated reports
- Private anonymization mapping files
- Local environment files
- Internal project documentation
- Presentation files

Users must provide their own compatible datasets to run the analysis.

## Limitations

- CTR opportunity estimates are observational and do not guarantee additional clicks.
- Data coverage depends on the available Google Search Console exports.
- Different aggregation levels may produce different metric totals.
- Statistical benchmarks depend on the quality and availability of historical data.
- Potential click growth does not directly represent conversion or revenue growth.
- Automated test results do not guarantee correct behavior on every external dataset.

## Roadmap

### Machine Learning

- Machine learning-based CTR estimation
- Model training and evaluation
- Statistical and machine learning model comparison
- Model performance assessment

### Data Engineering

- Analytical database integration with MySQL
- Extended data ingestion capabilities
- Automated data processing workflows

### Business Intelligence

- Interactive dashboards
- Extended SEO performance analysis
- Advanced reporting capabilities

### Digital Marketing Analytics

- Google Analytics 4 integration
- Conversion analysis
- Revenue analysis
- Customer journey and funnel analysis

## Project Status

The statistical analysis baseline has been implemented and has passed the automated test suite.

Machine learning integration is the next development phase.

The project is designed to support future analytical modules and additional data sources.
