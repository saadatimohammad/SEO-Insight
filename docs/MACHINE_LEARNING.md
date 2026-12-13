# Machine Learning

**English** | [فارسی](MACHINE_LEARNING.fa.md) | [Deutsch](MACHINE_LEARNING.de.md)

## 1. Overview

SEO Insight uses machine learning to estimate the click-through rate (CTR) of website pages based on their observed search performance, page characteristics, and historical behavior.

The machine learning component complements two other analytical methods:

- Statistical peer-based CTR benchmarking
- Historical CTR estimation

Its purpose is to identify additional optimization opportunities that may not be detected through statistical or historical comparisons alone.

The selected production model is:

```text
HistGradientBoostingRegressor
```

The model estimates CTR under observed conditions. It does not predict the causal effect of an SEO intervention or guarantee future traffic growth.

## 2. Machine Learning Problem

CTR estimation is formulated as a supervised regression problem.

The target variable is:

```text
CTR = Clicks / Impressions
```

The model learns relationships between input features and observed CTR using historical website data.

| Component | Description |
|---|---|
| Problem type | Supervised regression |
| Observation granularity | Daily page-level |
| Target variable | CTR |
| Target range | 0 to 1 |
| Primary evaluation metric | Impression-weighted MAE |
| Selected model | Histogram Gradient Boosting |
| Framework | Scikit-learn |

Unlike classification problems, CTR regression does not have a conventional percentage-based accuracy score.

Model performance is evaluated using regression error metrics.

## 3. Development Dataset

The machine learning pipeline uses cleaned Google Search Console page-level data.

```text
data/processed/pages_clean.csv
```

The development dataset contains anonymized search performance observations from a real e-commerce website.

| Metric | Value |
|---|---:|
| Start date | June 1, 2025 |
| End date | September 30, 2026 |
| Calendar days | 487 |
| Unique pages | 8,044 |
| Daily observations | 606,151 |
| Total impressions | 15,474,295 |
| Total clicks | 417,235 |

The complete development dataset is not included in the public repository.

Users must provide their own compatible datasets.

## 4. Observation Granularity

The initial machine learning implementation used weekly page-level observations.

The final implementation uses daily observations.

Daily granularity provides several advantages:

- More precise chronological boundaries.
- Support for configurable evaluation periods.
- Better alignment with daily Search Console exports.
- More complete evaluation-period impression coverage.
- Historical features based on calendar-day windows.
- Page-level aggregation without requiring complete calendar weeks.

The migration also introduces challenges, including greater CTR variability in observations with low impression counts.

Daily and weekly evaluation metrics should not be directly compared without accounting for their different observation granularity and evaluation periods.

## 5. Data Preparation

The machine learning preparation layer standardizes and validates daily page-level observations.

Required input fields:

| Field | Description |
|---|---|
| `landing_page` | Website page identifier |
| `date` | Observation date |
| `impressions` | Daily impressions |
| `clicks` | Daily clicks |
| `avg_position` | Daily average search position |

The preparation process includes:

1. Validate required columns.
2. Standardize observation dates.
3. Validate numerical values.
4. Detect duplicate page-date observations.
5. Exclude observations without positive impressions.
6. Validate click and impression consistency.
7. Calculate CTR from clicks and impressions.
8. Classify pages using configurable URL patterns.
9. Sort observations chronologically within each page.

The model dataset uses one observation per landing page and date.

Page-type classification supports:

- Article
- Category
- Product
- Other

The classification patterns are configurable in `config/config.toml`.

## 6. Feature Engineering

The final model uses 22 input features before categorical encoding.

These features are divided into two groups:

- Current observation and calendar features
- Historical rolling-window features

### 6.1 Current Observation Features

| Feature | Description |
|---|---|
| `impressions` | Current daily impressions |
| `avg_position` | Current daily average search position |
| `page_type` | Classified website page type |
| `month` | Calendar month |
| `week_of_year` | ISO calendar week |
| `day_of_week` | Day of the week, with Monday represented by zero |

Current impressions and search position are available when analyzing observed search performance.

Their inclusion means that the model performs conditional CTR estimation rather than forecasting CTR before future impressions and rankings are known.

### 6.2 Historical Rolling Windows

Historical features are calculated using four configurable calendar-day windows.

| Window | Duration |
|---|---:|
| Short-term | 28 days |
| Medium-term | 84 days |
| Long-term | 182 days |
| Extended | 364 days |

For each window, four historical features are calculated:

- Total impressions
- Number of active observation days
- Impression-weighted CTR
- Impression-weighted average search position

This produces 16 historical features.

### 6.3 Complete Feature List

```text
impressions
avg_position
page_type
month
week_of_year
day_of_week

historical_impressions_28d
historical_active_days_28d
historical_ctr_28d
historical_position_28d

historical_impressions_84d
historical_active_days_84d
historical_ctr_84d
historical_position_84d

historical_impressions_182d
historical_active_days_182d
historical_ctr_182d
historical_position_182d

historical_impressions_364d
historical_active_days_364d
historical_ctr_364d
historical_position_364d
```

The combination of short-term and long-term historical features allows the model to learn from recent changes and longer-term page behavior.

### 6.4 Historical CTR Calculation

Historical CTR is calculated as:

```text
Historical CTR =
    Sum(Historical Clicks)
    / Sum(Historical Impressions)
```

The calculation does not use the arithmetic mean of daily CTR values.

### 6.5 Historical Position Calculation

Historical average search position is calculated as:

```text
Historical Position =
    Sum(Daily Position × Daily Impressions)
    / Sum(Daily Impressions)
```

Impression weighting gives greater influence to observations representing more search result exposure.

### 6.6 Missing Historical Data

New pages and pages with limited historical observations may not have complete historical features.

When no historical exposure is available:

- Historical impressions are represented as zero.
- Historical active days are represented as zero.
- Historical CTR remains missing.
- Historical position remains missing.

Missing historical numerical values are handled during model preprocessing.

A missing historical CTR is not automatically interpreted as a CTR of zero.

## 7. Data Leakage Prevention

Preventing target leakage and temporal leakage is an essential part of the machine learning architecture.

The pipeline applies the following safeguards:

- Current clicks are excluded from model input features.
- Current CTR is used as the target rather than an input feature.
- Landing page identifiers are excluded from model input features.
- Historical rolling windows exclude the current observation.
- Future observations are excluded from historical features.
- Training, validation, and test datasets are separated chronologically.
- Preprocessing parameters are fitted using training data.
- Training eligibility filtering is applied independently of evaluation data.

Historical features are calculated using left-closed rolling windows.

For an observation on date `t`, a historical window of `N` days includes:

```text
[t - N days, t)
```

The current date is excluded.

### Sequential Historical Information

Validation, test, and production evaluation observations may use historical performance from earlier dates within their respective evaluation periods.

This reflects a sequential analysis setting in which earlier observed search performance is already available.

It does not represent a fixed-origin forecast of an entire future evaluation period.

No future observation should contribute to the historical features of an earlier observation.

## 8. Chronological Data Splitting

Random splitting is not used for model development because the dataset contains time-dependent observations.

Instead, the dataset is divided chronologically.

| Dataset | Target Proportion |
|---|---:|
| Training | 70% |
| Validation | 15% |
| Test | 15% |

The proportions are applied to chronological observation dates rather than individual rows.

Consequently, the resulting row counts do not necessarily follow the same proportions.

### 8.1 Development Split

| Dataset | Start Date | End Date | Days | Observations |
|---|---|---|---:|---:|
| Training | 2025-06-01 | 2026-05-06 | 340 | 415,213 |
| Validation | 2026-05-07 | 2026-07-18 | 73 | 87,065 |
| Test | 2026-07-19 | 2026-09-30 | 74 | 103,873 |

### 8.2 Dataset Exposure

| Dataset | Impressions | Clicks |
|---|---:|---:|
| Training | 9,690,384 | 233,878 |
| Validation | 3,011,508 | 97,577 |
| Test | 2,772,403 | 85,780 |

The training dataset is used to fit candidate models.

The validation dataset is used for model and training scenario selection.

After model selection, training and validation observations are combined to fit the selected model for final test evaluation.

The test dataset is reserved for final evaluation and is not used to select the original production model.

## 9. Training Eligibility Scenarios

Daily CTR can be highly variable when impressions are limited.

For example, one click from one impression produces a CTR of 100%, while zero clicks from one impression produces a CTR of 0%.

Neither observation alone provides a stable estimate of the page's underlying CTR behavior.

Three training scenarios were evaluated to investigate the effect of minimum impression filtering.

### 9.1 Scenario A: All Valid Observations

| Page Type | Minimum Daily Impressions |
|---|---:|
| Article | 1 |
| Category | 1 |
| Product | 1 |
| Other | 1 |
| Default | 1 |

Scenario A retains all valid daily observations with positive impressions.

### 9.2 Scenario B: Moderate Filtering

| Page Type | Minimum Daily Impressions |
|---|---:|
| Article | 4 |
| Category | 1 |
| Product | 1 |
| Other | 1 |
| Default | 1 |

Scenario B reduces the influence of very low-exposure article observations while preserving broader coverage for other page types.

### 9.3 Scenario C: Strict Filtering

| Page Type | Minimum Daily Impressions |
|---|---:|
| Article | 12 |
| Category | 3 |
| Product | 2 |
| Other | 2 |
| Default | 2 |

Scenario C applies stronger filtering across page types.

### 9.4 Training Dataset Sizes

| Scenario | Training Observations |
|---|---:|
| A | 415,213 |
| B | 345,518 |
| C | 194,464 |

These counts refer to the original development training split.

The impression thresholds are experimental training settings rather than universal statistical standards.

All scenarios are evaluated against the same validation observations to support a fair comparison.

Training filters do not automatically exclude low-impression pages from production CTR estimation.

## 10. Feature Preprocessing

The machine learning architecture uses Scikit-learn pipelines to combine preprocessing and regression.

### Numerical Features

Numerical features include:

- Impressions
- Average search position
- Calendar variables
- Historical impressions
- Historical active days
- Historical CTR
- Historical average position

Missing historical numerical values are handled using median imputation.

Imputation parameters are learned from training data.

Numerical scaling is enabled for models that require it according to the model registry.

### Categorical Features

The `page_type` feature is transformed using one-hot encoding.

Previously unseen categories are handled without raising an encoding error.

### Pipeline Architecture

```mermaid
flowchart TD
    A[Prepared Model Features] --> B[Column Transformer]
    B --> C[Numerical Features]
    B --> D[Categorical Features]
    C --> E[Historical Missing Value Imputation]
    E --> F[Optional Numerical Scaling]
    D --> G[One-Hot Encoding]
    F --> H[Regression Model]
    G --> H
    H --> I[CTR Estimates]
```

Preprocessing and regression are fitted together within a Scikit-learn pipeline.

## 11. Evaluated Regression Models

Four regression algorithms were evaluated.

| Model | Main Characteristics |
|---|---|
| Linear Regression | Interpretable linear baseline |
| Ridge Regression | Regularized linear model |
| Random Forest | Nonlinear tree ensemble |
| Histogram Gradient Boosting | Efficient nonlinear boosting model |

### 11.1 Linear Regression

Linear Regression provides a simple baseline for evaluating whether more complex nonlinear models offer measurable improvements.

Configuration:

```text
fit_intercept = true
```

### 11.2 Ridge Regression

Ridge Regression introduces L2 regularization to reduce the influence of large regression coefficients.

Numerical feature scaling is enabled for this model.

Configuration:

```text
alpha = 1.0
fit_intercept = true
```

### 11.3 Random Forest

Random Forest combines multiple decision trees to model nonlinear relationships and feature interactions.

Configuration:

```text
n_estimators = 100
max_depth = 15
min_samples_leaf = 5
n_jobs = -1
random_state = 42
```

### 11.4 Histogram Gradient Boosting

Histogram Gradient Boosting builds an ensemble of sequential decision trees.

Its histogram-based implementation supports efficient training on large tabular datasets.

Configuration:

```text
max_iter = 100
learning_rate = 0.1
max_leaf_nodes = 31
min_samples_leaf = 20
early_stopping = false
random_state = 42
```

Automatic early stopping is disabled to avoid introducing an internal random validation split into the chronological development workflow.

The configured hyperparameters were not selected through an exhaustive hyperparameter optimization process.

## 12. Sample Weighting

Two training strategies were evaluated.

### Unweighted Training

Every eligible observation receives equal weight during model fitting.

### Impression-Weighted Training

Each observation receives a sample weight corresponding to its impression count.

```text
Sample Weight = Impressions
```

This gives observations with greater search exposure more influence during model fitting.

However, weighting may also cause high-impression observations to dominate the learning process.

Both strategies were evaluated empirically rather than assuming that impression-weighted training would necessarily produce better results.

Training sample weights and evaluation metric weights are separate concepts.

An unweighted model can still be evaluated using impression-weighted error metrics.

## 13. Experimental Design

The development process evaluated combinations of:

- Four regression models
- Three training eligibility scenarios
- Two sample weighting strategies

```text
Total Experiments = 4 × 3 × 2 = 24
```

Each experiment uses the same chronological validation dataset.

The primary ranking metric is impression-weighted mean absolute error.

Additional regression metrics and training duration are recorded to support model comparison.

The experiment framework is designed to evaluate the effect of model choice, training data filtering, and sample weighting independently.

## 14. Evaluation Metrics

### 14.1 Mean Absolute Error

MAE measures the average absolute difference between predicted and observed CTR.

```text
MAE =
    Sum(Absolute Prediction Error)
    / Number of Observations
```

Each observation receives equal importance.

### 14.2 Root Mean Squared Error

RMSE penalizes larger prediction errors more strongly.

```text
RMSE =
    Square Root of Mean Squared Prediction Error
```

### 14.3 Impression-Weighted MAE

Weighted MAE measures absolute prediction error while giving greater importance to observations with more impressions.

```text
Weighted MAE =
    Sum(Impressions × Absolute Prediction Error)
    / Sum(Impressions)
```

Weighted MAE is the primary model selection metric because CTR errors on high-exposure observations generally have greater implications for estimated click volume.

It does not measure conversion value or revenue.

### 14.4 Impression-Weighted RMSE

```text
Weighted RMSE =
    Square Root(
        Sum(Impressions × Squared Prediction Error)
        / Sum(Impressions)
    )
```

### 14.5 Coefficient of Determination

R-squared measures how much variation in observed CTR is explained by the regression model relative to a constant-mean baseline.

R-squared is not a percentage of correctly predicted observations.

A negative value indicates performance below the constant-mean baseline under this metric.

### 14.6 Weighted Bias

```text
Weighted Bias =
    Sum(Impressions × (Predicted CTR - Actual CTR))
    / Sum(Impressions)
```

Interpretation:

- Positive bias indicates aggregate overestimation.
- Negative bias indicates aggregate underestimation.
- Bias near zero does not necessarily indicate small individual prediction errors.

### 14.7 Metric Units

CTR values are stored as proportions.

For example:

```text
Weighted MAE = 0.01268
```

This corresponds to an impression-weighted absolute error of approximately 1.268 percentage points.

It does not correspond to a classification accuracy of 98.732%.

## 15. Model Selection

The selected production configuration is:

| Parameter | Selected Configuration |
|---|---|
| Model | Histogram Gradient Boosting |
| Training scenario | B |
| Impression-based training weights | Disabled |
| Historical windows | 28, 84, 182, 364 days |
| Random state | 42 |
| Primary selection metric | Weighted MAE |

The selected model achieved a validation weighted MAE of approximately 0.011784.

This configuration was selected from the 24 evaluated combinations.

The result supports its selection for the evaluated dataset and experimental settings.

It does not establish that the model is universally optimal for other websites or alternative hyperparameter configurations.

## 16. Comparison with Other CTR Estimation Methods

The selected machine learning model was compared against:

- Rolling historical CTR estimation
- Statistical peer-based CTR estimation

The comparison uses daily observations and evaluates all three methods on common valid observations.

### 16.1 Validation Results

| Metric | Historical CTR | Histogram Gradient Boosting | Statistical Model |
|---|---:|---:|---:|
| MAE | 0.018831 | 0.020461 | 0.032592 |
| RMSE | 0.066997 | 0.064874 | 0.071417 |
| Weighted MAE | 0.011463 | 0.011784 | 0.030765 |
| Weighted RMSE | 0.024848 | 0.024177 | 0.046784 |
| R-squared | 0.102210 | 0.158217 | -0.020149 |
| Weighted bias | 0.000004 | 0.000678 | -0.009305 |

Validation dataset:

| Metric | Value |
|---|---:|
| Observations | 87,065 |
| Impressions | 3,011,508 |
| Observation coverage | 100% |
| Impression coverage | 100% |

Historical CTR achieved the lowest validation weighted MAE.

Histogram Gradient Boosting achieved better RMSE, weighted RMSE, and R-squared.

The historical method therefore remained an important component of the final analytical system.

### 16.2 Final Test Results

| Metric | Historical CTR | Histogram Gradient Boosting | Statistical Model |
|---|---:|---:|---:|
| MAE | 0.018996 | 0.019530 | 0.033090 |
| RMSE | 0.069023 | 0.066102 | 0.074352 |
| Weighted MAE | 0.012867 | 0.012681 | 0.032470 |
| Weighted RMSE | 0.029602 | 0.028556 | 0.053601 |
| R-squared | 0.120484 | 0.193354 | -0.020577 |
| Weighted bias | -0.001931 | -0.003222 | -0.008988 |

Test dataset:

| Metric | Value |
|---|---:|
| Observations | 103,873 |
| Impressions | 2,772,403 |
| Observation coverage | 100% |
| Impression coverage | 100% |

Histogram Gradient Boosting achieved the lowest test weighted MAE.

Compared with the historical method, its test weighted MAE was approximately 1.45% lower.

Compared with the statistical model, its test weighted MAE was approximately 60.94% lower.

These differences are descriptive experimental results. Their statistical significance has not been established.

### 16.3 Weighted MAE in Percentage Points

| Method | Validation | Test |
|---|---:|---:|
| Historical CTR | 1.146 pp | 1.287 pp |
| Histogram Gradient Boosting | 1.178 pp | 1.268 pp |
| Statistical Model | 3.076 pp | 3.247 pp |

### 16.4 Interpretation

The machine learning model achieved the best final test performance under the primary weighted error metric.

However:

- The historical method achieved better validation weighted MAE.
- The difference between the historical and machine learning methods on the test dataset was relatively small.
- The historical method achieved lower unweighted MAE on both datasets.
- The statistical method serves a different analytical purpose.
- The machine learning model's R-squared indicates substantial unexplained CTR variation.
- All three methods underestimated aggregate CTR on the final test dataset.

The results do not establish that machine learning identifies more valuable optimization opportunities.

Predicting observed CTR and estimating attainable CTR improvement are different analytical objectives.

### 16.5 Comparison Limitations

The statistical method uses peer references constructed from historical training data.

The historical and machine learning methods can also use earlier observations within the evaluation period when constructing rolling historical features.

Therefore, the methods do not have identical temporal information access.

The comparison should be interpreted as an evaluation of their implemented analytical workflows rather than a strictly identical-information forecasting experiment.

## 17. Production Training Workflow

The production workflow differs from the original development experiments.

Instead of permanently reusing a model trained on the development dataset, SEO Insight trains the selected model using the historical data available for the user's chosen evaluation period.

The workflow is:

1. Load prepared page-level data.
2. Validate and prepare daily observations.
3. Calculate historical rolling features.
4. Separate historical training observations from evaluation observations.
5. Apply training scenario B.
6. Prepare model features and target values.
7. Train Histogram Gradient Boosting without sample weights.
8. Estimate CTR for all valid evaluation observations.
9. Restrict predictions to the valid CTR range.
10. Aggregate daily estimates at page level.
11. Provide the aggregated results to the selected CTR reports.

The production model is trained once during the standard application run.

The resulting page-level estimates are shared between the CTR Opportunities and CTR Performance workflows.

No permanently stored pretrained model is required for normal execution.

## 18. Prediction Range and Clipping

Regression models can produce values outside the valid CTR range.

The production pipeline restricts predictions to:

```text
0 <= Predicted CTR <= 1
```

Negative predictions are set to zero.

Predictions greater than one are set to one.

Prediction clipping ensures numerical validity but does not guarantee accurate estimates.

The recorded comparison results include clipping diagnostics where applicable.

## 19. Page-Level Prediction Aggregation

Daily model predictions are converted into estimated click counts.

```text
Daily Expected Clicks =
    Daily Impressions × Daily Predicted CTR
```

Daily expected clicks are aggregated for each page over the evaluation period.

```text
Page Expected Clicks =
    Sum(Daily Expected Clicks)
```

Page-level expected CTR is calculated as:

```text
Page Expected CTR =
    Page Expected Clicks
    / Covered Page Impressions
```

This is equivalent to an impression-weighted average of daily CTR estimates.

### Impression Coverage

```text
Impression Coverage =
    Covered Impressions
    / Total Evaluation Impressions
```

Coverage measures how much of the page's evaluated search exposure is represented by the model estimates.

It does not measure prediction accuracy.

Full impression coverage is required for machine learning estimates to qualify independently as CTR opportunities.

## 20. Integration with Opportunity Identification

The machine learning method is evaluated independently against the configured opportunity requirements.

For the main combined CTR Opportunities analysis, users can set `minimum_potential_clicks_absolute`, `minimum_potential_clicks_ratio`, and `minimum_ctr_improvement` in `User_Inputs.xlsx`. Nonblank valid values override the corresponding settings in `config/config.toml`; missing or blank optional values retain the technical configuration, while invalid values raise a validation error.

These thresholds are applied downstream of model training and prediction aggregation. They affect opportunity eligibility and method selection, not training eligibility, model parameters, historical features, or predicted CTR. The CTR Performance report does not apply these opportunity filters.

A positive predicted CTR gap alone is not sufficient.

An eligible machine learning opportunity must satisfy the applicable requirements, including:

- Valid expected CTR
- Positive CTR improvement
- Maximum search position
- Minimum CTR improvement
- Minimum potential additional clicks
- Full impression coverage

When multiple methods identify an eligible opportunity for the same page, the lowest eligible expected CTR is selected.

This allows machine learning to contribute independently without automatically overriding historical or statistical estimates.

The combined selection methodology is documented in:

[CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)

## 21. Outputs

The machine learning workflow generates a daily analytical CSV.

```text
reports/ctr_ml/ctr_ml_analysis.csv
```

The output includes fields such as:

| Field | Description |
|---|---|
| `landing_page` | Page identifier |
| `date` | Observation date |
| `page_type` | Classified page type |
| `impressions` | Actual daily impressions |
| `clicks` | Actual daily clicks |
| `avg_position` | Average search position |
| `CTR` | Observed CTR |
| `historical_ctr_84d` | Page-specific rolling historical CTR |
| `historical_expected_ctr` | Historical reference CTR |
| `historical_expected_clicks` | Historical expected clicks |
| `ml_expected_ctr` | Machine learning CTR estimate |
| `ml_expected_clicks` | Machine learning expected clicks |
| `ml_ctr_gap` | Predicted CTR minus observed CTR |
| `ml_estimated_click_gap` | Expected clicks minus observed clicks |

The daily analytical output supports further investigation, validation, and diagnostic analysis.

Page-level aggregated results are integrated into the CTR Opportunities and CTR Performance reports.

### 21.1 Language Independence

The machine learning workflow is independent of the selected report language. Users select `report_language` in `User_Inputs.xlsx` (`en`, `fa`, or `de`). If the optional setting is absent or blank, the existing configuration-based language resolution applies.

The daily analytical CSV retains its canonical field names, internal categorical values, and numerical data.

Report localization is applied downstream when generating the user-facing CTR Opportunities and CTR Performance Excel workbooks.

Changing the report language does not modify:

- Input data preparation.
- Internal feature names.
- Page-type classification used by the model.
- Training eligibility criteria.
- Historical rolling features.
- Model preprocessing and training.
- Prediction values.
- Evaluation metrics.
- Page-level prediction aggregation.
- Analytical CSV structure and output path.

This separation preserves analytical consistency across supported report languages.

Additional information about report localization is available in:

[Reporting Architecture](REPORTING_ARCHITECTURE.md)

## 22. Reproducibility

The machine learning architecture supports reproducible experiments through:

- Configurable model parameters
- Fixed random seeds
- Chronological data splitting
- Explicit training eligibility scenarios
- Configurable historical windows
- Consistent feature definitions
- Shared evaluation metrics
- Automated tests

The method comparison script can be executed using:

```bash
python compare_ctr_methods.py
```

Compatible prepared data must be available before running the comparison.

Reproducing the exact numerical results documented here requires the original development dataset and compatible dependency versions.

Because the original dataset is private, users running the project on their own data should expect different model performance and opportunity results.

## 23. Implementation Reference

| File | Responsibility |
|---|---|
| `data_preparation.py` | Daily observation preparation |
| `feature_engineering.py` | Historical and calendar features |
| `data_split.py` | Chronological dataset splitting |
| `model_dataset.py` | Training eligibility and model dataset construction |
| `preprocessing.py` | Numerical and categorical preprocessing |
| `models.py` | Regression model registry and pipelines |
| `training.py` | Model training and prediction |
| `evaluation.py` | Regression evaluation metrics |
| `experiments.py` | Experimental model comparison |
| `prediction.py` | Production CTR estimation and page-level aggregation |

These modules are located in:

```text
src/analysis/machine_learning/
```

Additional entry points:

| File | Responsibility |
|---|---|
| `run_ctr_ml.py` | Production ML analysis orchestration |
| `compare_ctr_methods.py` | Comparison of CTR estimation methods |
| `main.py` | Main application orchestration |
| `config/config.toml` | Machine learning configuration and fallback opportunity settings |
| `User_Inputs.xlsx` | Evaluation period, report selection, export options, language, and opportunity thresholds |
| `src/user_inputs/manager.py` | User input parsing and validation |
| `config/settings.py` | Effective report configuration resolution |

## 24. Testing

The machine learning test suite covers areas including:

- Daily data preparation
- Input validation
- Duplicate observation handling
- Historical rolling features
- Temporal leakage prevention
- Chronological data splitting
- Training eligibility scenarios
- Feature selection
- Target separation
- Sample weight alignment
- Missing historical values
- Numerical preprocessing
- Categorical encoding
- Model configuration
- Model training
- Prediction generation
- Regression metrics
- Prediction aggregation
- Impression coverage

Run the complete project test suite using:

```bash
python -m pytest -q
```

The latest recorded complete project test run reported 1,001 passed tests and 7 passed subtests.

The additional user input tests cover optional settings, validation, configuration precedence, and propagation to both analytical report entry points.

Automated tests verify implementation behavior. They do not independently establish model accuracy or business effectiveness.

### 24.1 User Input Integration Validation

Three application runs used identical prepared data and the same 30-day evaluation period (September 1–30, 2026). Only the four new user-facing settings were changed between runs.

| Metric | Baseline | Stricter settings | Restored baseline |
|---|---:|---:|---:|
| Report language | `en` | `de` | `en` |
| Minimum additional clicks (absolute) | 25 | 75 | 25 |
| Minimum additional clicks (relative) | 0.1% | 0.3% | 0.1% |
| Minimum CTR improvement | 0.5 pp | 1.5 pp | 0.5 pp |
| Training observations | 475,567 | 475,567 | 475,567 |
| Daily predictions | 43,358 | 43,358 | 43,358 |
| Pages covered by ML estimates | 2,359 | 2,359 | 2,359 |
| ML impression coverage | 100% | 100% | 100% |
| Eligible combined opportunities | 82 | 14 | 82 |

The page-level ML diagnostic columns in the CTR Opportunities CSV remained unchanged between the baseline and stricter runs. After restoring the original settings, all 2,359 rows and 49 columns of that CSV matched the baseline exactly. Both analytical Excel workbooks also matched their baseline worksheet names and loaded cell values.

These checks demonstrate consistency for the tested dataset and settings. The baseline was generated with the new implementation, not a previous software version. The workbook comparison did not establish binary, formula, or formatting equivalence, and the experiment does not independently establish model accuracy or generalization.

## 25. Limitations

### Prediction Accuracy

The model does not explain all observed CTR variation.

Daily observations with limited impressions can exhibit substantial statistical noise.

### Feature Availability

The model does not explicitly incorporate:

- Search query text
- Search intent
- Branded versus non-branded searches
- Device-specific behavior
- Search result features
- Page titles
- Meta descriptions
- Competitor information
- Conversion rates
- Revenue

### Historical Underperformance

Because the model learns from observed website performance, it may reproduce existing underperformance in the training data.

A predicted CTR is not necessarily the maximum attainable CTR of a page.

### Generalization

The documented experiments were conducted on one real-world e-commerce website.

Model performance on other websites has not been established.

### Uncertainty

The production machine learning estimates do not currently include calibrated prediction intervals.

Historical and machine learning opportunity eligibility should not be interpreted as statistical proof of underperformance.

### Causal Interpretation

The model estimates CTR from observational relationships.

It does not establish that changing a page title, meta description, or other SEO element will produce a specific improvement.

### Business Interpretation

Estimated additional clicks do not directly represent additional customers, revenue, or profit.

Business outcomes depend on conversion rates, traffic quality, costs, and other commercial factors.

## 26. Future Development

Potential future improvements include:

- Hyperparameter optimization using chronological validation.
- Evaluation across multiple independent websites.
- Calibrated prediction uncertainty.
- Query-level feature engineering.
- Device-specific CTR estimation.
- Search intent classification.
- Branded-query analysis.
- Search result feature integration.
- Model drift monitoring.
- Conversion and revenue integration.
- Business-value-based opportunity prioritization.
- Controlled evaluation of actual SEO interventions.

These items represent potential extensions rather than currently implemented production capabilities.

## 27. Related Documentation

- [Architecture and Data Flow](ARCHITECTURE_AND_DATA_FLOW.md)
- [CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)
- [CTR Performance Report](CTR_PERFORMANCE_REPORT.md)
- [Reporting Architecture](REPORTING_ARCHITECTURE.md)
- [User Guide](USER_GUIDE.md)
