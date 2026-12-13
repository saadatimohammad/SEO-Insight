# Reporting Architecture

**English** | [فارسی](REPORTING_ARCHITECTURE.fa.md) | [Deutsch](REPORTING_ARCHITECTURE.de.md)

## 1. Overview

SEO Insight separates analytical calculations from report presentation.

The analytical layer is responsible for:

- Data aggregation
- CTR estimation
- Statistical benchmarking
- Historical comparisons
- Machine learning predictions
- Opportunity eligibility
- Opportunity prioritization

The reporting layer is responsible for:

- Report structure
- Worksheet definitions
- Column ordering
- Display formatting
- URL presentation
- Language selection and translation
- Language-aware worksheet direction
- Localized date and text formatting
- Excel workbook generation

This separation allows analytical methods and report presentation to evolve independently.

Changes to Excel formatting should not affect analytical calculations, opportunity eligibility, or model predictions.

## 2. Architecture

```mermaid
flowchart TD
    A[Prepared Data] --> B[Analytical Layer]
    B --> C[Analytical Results]
    C --> D[Report Data Preparation]
    D --> E[Report Definitions]
    E --> F[Reporting Engine]
    F --> G[Excel Exporter]
    G --> H[Excel Workbook]

    I[Reporting Configuration] --> G
    J[Shared Styles] --> G
    K[Display Formatters] --> G

    U[User_Inputs.xlsx] --> V[Validated User Settings]
    W[Technical Configuration] --> X[Effective Configuration]
    V --> X
    X --> N[Resolved Report Language]
    N --> O[Translator]
    P[JSON Translation Catalogs] --> O
    O --> D
    O --> E
    O --> G

    C --> L[Analysis-Specific CSV Export]
    L --> M[CSV Output]
```

The shared reporting engine currently supports Excel workbook generation.

Implemented CSV outputs are generated through their respective analytical workflows rather than through the generic CSV exporter.

## 3. Reporting Components

The primary reporting infrastructure is located in:

```text
src/reporting/
├── definitions/
│   ├── ctr_opportunities.py
│   └── ctr_performance.py
├── exporters/
│   ├── excel.py
│   ├── csv.py
│   ├── parquet.py
│   ├── database.py
│   └── api.py
├── engine.py
├── formatters.py
├── schemas.py
└── styles.py
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `schemas.py` | Shared column and worksheet definitions |
| `engine.py` | Entry point for the Excel reporting engine |
| `formatters.py` | Display-oriented value conversions |
| `styles.py` | Shared Excel styles and column sizing |
| `definitions/ctr_opportunities.py` | Opportunity report column definitions |
| `definitions/ctr_performance.py` | Performance report definitions and glossary |
| `exporters/excel.py` | Excel workbook and worksheet generation |
| `exporters/csv.py` | Reserved for future generic CSV export |
| `exporters/parquet.py` | Reserved for future Parquet export |
| `exporters/database.py` | Reserved for future database export |
| `exporters/api.py` | Reserved for future API integration |

The presence of an exporter module does not necessarily mean that its functionality has been implemented.

### 3.1 Localization Components

The shared localization infrastructure is located in:

```text
src/presentation/
├── localization.py
└── translations/
    ├── en.json
    ├── fa.json
    └── de.json
```

Report-specific localization also uses:

```text
src/reporting/definitions/performance_localization.py
src/analysis/seo_opportunities/ctr/reporting.py
```

| Component | Responsibility |
|---|---|
| `localization.py` | Language validation, translation loading, direction, and localized formatting |
| `translations/en.json` | English translation catalog |
| `translations/fa.json` | Persian translation catalog |
| `translations/de.json` | German translation catalog |
| `performance_localization.py` | Localized performance definitions, records, and glossary |
| `ctr/reporting.py` | Opportunity report localization and report-specific presentation |
| `src/user_inputs/manager.py` | Workbook input parsing and validation |
| `config/settings.py` | Effective configuration and shared report language resolution |

The localization layer does not implement analytical calculations or machine learning algorithms.

## 4. Reporting Data Contracts

The reporting layer uses lightweight, immutable data definitions.

These definitions are implemented using Python dataclasses.

### 4.1 Column Definition

A column definition describes how an analytical field should appear in a report.

| Attribute | Purpose |
|---|---|
| `key` | Field identifier in the supplied report record |
| `title` | Displayed column header |
| `kind` | Display and formatting type |
| `width` | Optional explicit column width |
| `precision` | Optional numerical display precision |

Example:

```python
Column(
    key="CTR",
    title="CTR",
    kind="percent",
    precision=1,
)
```

The column definition does not calculate CTR.

It describes how an already calculated value should be presented.

The field key remains stable across languages.

The displayed title may be translated without changing the corresponding analytical field identifier.

### 4.2 Worksheet Definition

A worksheet definition contains:

- Worksheet name
- Ordered collection of column definitions

Example:

```python
Sheet(
    name="Example Report",
    columns=(
        Column("Pages", "Pages", "url"),
        Column("Clicks", "Clicks", "integer"),
        Column("CTR", "CTR", "percent", precision=1),
    ),
)
```

Column order is determined by the worksheet definition rather than by the order of fields in the analytical dataset.

This provides a predictable report structure.

## 5. Reporting Engine

The reporting engine provides a common entry point for Excel report generation.

```python
from src.reporting.engine import excel_report

exporter = excel_report(options, language="en")
```

The engine returns an Excel exporter configured with the supplied reporting options and report language.

The exporter exposes a translator and language-aware presentation settings.

English is the default language when no alternative language is supplied.

The exporter manages workbook creation, worksheet generation, formatting, and saving.

It does not train machine learning models or calculate SEO opportunity estimates.

## 6. Excel Exporter

The Excel exporter uses OpenPyXL.

Its main responsibilities include:

- Creating workbooks.
- Creating worksheets.
- Writing table headers.
- Mapping report records to defined columns.
- Applying cell formatting.
- Applying worksheet styles.
- Calculating column widths.
- Writing structured methodology sections.
- Saving workbooks.

The primary implementation is located in:

```text
src/reporting/exporters/excel.py
```

### 6.1 Table-Based Worksheets

Table-based worksheets are generated from a worksheet definition and a collection of report records.

The exporter writes the defined column titles and retrieves each value using its corresponding field key.

This allows analytical records to contain additional fields that are not required in the Excel report.

### 6.2 Section-Based Worksheets

Section-based worksheets support structured report content such as:

- Summary metrics
- Methodology descriptions
- Glossary entries
- Analytical context

The shared section writer supports optional headers, section headings, and blank rows between sections.

### 6.3 Performance Glossary

The CTR Performance report uses a dedicated glossary-writing function.

Its column dictionary contains:

- Column
- Meaning
- Calculation
- Interpretation

This structure provides more detailed documentation for the performance report's analytical fields.

### 6.4 Language-Aware Workbook Generation

The Excel exporter receives the selected report language and initializes the corresponding translator.

The exporter and shared styling utilities use language-aware presentation options, including:

- Language code.
- Worksheet direction.
- Python date format.
- Excel date format.

Report-specific adapters prepare translated worksheet definitions, categorical values, section headings, and methodology content.

The exporter does not automatically translate arbitrary analytical strings.

Analytical field identifiers and numerical values remain independent of the selected language.

### 6.5 Workbook Saving

The exporter creates the required output directory when necessary and saves the workbook to the requested path.

Generated workbooks are local analytical artifacts.

They are not intended to serve as the primary storage layer for the application.

## 7. Display Formatting

Display formatting is separated from analytical calculations.

The primary formatting utilities are located in:

```text
src/reporting/formatters.py
```

### 7.1 Percentage Conversion

Analytical CTR values are generally represented as proportions.

For example:

```text
0.032 = 3.2%
```

The shared percentage formatter converts a proportion into a percentage-scale value by multiplying it by 100.

The formatter supports optional rounding.

When rounding is disabled, the percentage-scale value retains its available numerical precision.

### Important Unit Convention

For columns using the shared `percent` formatting type, the reporting layer expects values already expressed on the percentage scale.

For example:

```text
Analytical proportion: 0.032
Report value:          3.2
Excel display:         3.2%
```

The shared Excel style appends a literal percentage symbol without multiplying the supplied value by 100 again.

This differs from standard Excel percentage formatting, which expects a proportion.

Individual summary and glossary cells may use standard Excel percentage formatting when their values remain proportions.

Developers must preserve the correct unit convention when adding new report fields.

The input workbook uses standard Excel percentage values, not the percentage-scale convention of the shared report columns. For example, `minimum_potential_clicks_ratio` entered as `0.1%` is read as `0.001`, and `minimum_ctr_improvement` entered as `0.5%` is read as `0.005` (0.5 percentage points). These proportions are used directly by the analytical workflow.

### 7.2 Integer Formatting

Integer-formatted columns use a thousands separator.

Examples:

| Numeric Value | Excel Display |
|---:|---:|
| 1000 | 1,000 |
| 34659 | 34,659 |
| 4945.78 | 4,946 |

The shared integer conversion utility rounds numerical values using a half-up approach.

Excel number formatting can also display numerical values without decimal places.

These are separate presentation operations.

### 7.3 Decimal Formatting

Decimal columns support configurable display precision.

The default precision is one decimal place.

For example:

```text
Average position: 5.736
Displayed value:  5.7
```

### 7.4 Missing Values

Unavailable analytical estimates must not automatically be interpreted as zero.

Depending on the report and its data preparation logic, unavailable values may be represented by:

- Blank cells
- Explicit descriptive messages

The shared percentage conversion utility returns `No Historical Data` for invalid or non-finite inputs.

Report-specific adapters determine how unavailable values are represented in their respective outputs.

### 7.5 Display Precision and Analytical Precision

Analytical eligibility and prioritization are calculated before report presentation.

Display rounding must not be used to determine:

- Opportunity eligibility
- Minimum CTR improvement
- Minimum additional click potential
- Selected estimation method
- Opportunity ordering

Some report adapters may round values when preparing presentation records.

Therefore, the displayed workbook should not be treated as a lossless representation of every intermediate analytical value.

The analytical CSV outputs are more suitable for detailed numerical investigation.

### 7.6 Localized Date Formatting

Supported report languages use the following date formats:

| Language | Python Date Format | Excel Date Format |
|---|---|---|
| English | `%Y-%m-%d` | `yyyy-mm-dd` |
| Persian | `%Y/%m/%d` | `yyyy/mm/dd` |
| German | `%d.%m.%Y` | `dd.mm.yyyy` |

All dates remain Gregorian.

Date ranges embedded in report descriptions are formatted as localized text.

Date fields representing actual observations are stored as native Excel date values.

The performance report converts ISO date strings into native date values before export.

Datetime values may include the time component using `hh:mm:ss`.

Unavailable dates are represented according to the corresponding report adapter.

### 7.7 Localized Numerical Formatting

The localization infrastructure distinguishes between:

- Numerical values stored in Excel cells.
- Numerical values embedded in translated text.

Native Excel numeric cells retain their numerical data types and shared number-format conventions.

The actual decimal and thousands separators displayed by Excel depend on its regional settings.

Numbers embedded in localized text use language-specific separators:

| Language | Thousands Separator | Decimal Separator | Example |
|---|---|---|---|
| English | Comma | Period | 2,359.50 |
| Persian | Arabic thousands separator | Arabic decimal separator | 2٬359٫50 |
| German | Period | Comma | 2.359,50 |

The localized formatter supports integer, decimal, and percentage presentation.

Localized text formatting does not modify the source analytical values.

## 8. URL Presentation

Website URLs may contain percent-encoded characters.

This is particularly relevant for websites using non-Latin characters in their URL paths.

The reporting layer improves readability by decoding URL components for display.

The original URL is preserved as the hyperlink destination.

Example:

```text
Displayed value:
https://example.test/blog/example-page

Hyperlink destination:
Original source URL
```

For URLs containing encoded non-Latin characters, the displayed text may differ from the original hyperlink destination.

The URL formatting process:

1. Identifies supported HTTP or HTTPS URLs.
2. Preserves the original hyperlink destination.
3. Decodes supported URL components for readability.
4. Applies hyperlink font styling.

URL cells retain left-to-right reading direction, including in right-to-left Persian worksheets.

URL presentation does not modify the underlying analytical page identifier.

It does not perform canonical URL merging or change opportunity calculations.

URL quality filtering and canonical diagnostics belong to the analytical layer.

## 9. Shared Excel Styling

The shared Excel styling implementation is located in:

```text
src/reporting/styles.py
```

The shared worksheet layout uses:

- Bold column headers
- Unfilled header backgrounds
- Vertically centered headers
- Top-aligned data cells
- Language-dependent worksheet orientation
- Hyperlink formatting
- Numerical display formats
- Dynamic column widths

The generic table layout does not automatically add:

- Frozen panes
- AutoFilters
- Structured Excel Tables

The current design prioritizes simple, readable analytical reports.

Individual report-specific worksheets may use additional formatting.

### 9.1 Worksheet Direction and Alignment

| Language | Worksheet Direction |
|---|---|
| English | Left-to-right |
| Persian | Right-to-left |
| German | Left-to-right |

The shared styling infrastructure applies language-aware worksheet direction and cell alignment.

Text alignment follows the selected report language where appropriate.

Numeric and date cells remain right-aligned, while URL cells retain left-to-right reading direction.

Report-specific layouts may apply additional alignment and wrapping rules.

Empty opportunity tables use merged message cells across the table width.

Long methodology labels and descriptions support text wrapping and estimated row heights.

These row-height calculations are approximate rather than exact Excel AutoFit measurements.

## 10. Dynamic Column Width Calculation

The reporting layer calculates column widths using the approximate length of displayed content.

This replaces the use of fixed widths for every analytical column.

The calculation considers:

- Column header length
- Displayed numerical values
- Percentage symbols
- Thousands separators
- Decimal precision
- Date and datetime representations
- Decoded URL text
- Multiline text

### 10.1 Display Text Estimation

The `get_display_text()` function estimates how a cell value will appear in Excel.

For example:

| Value | Column Type | Estimated Display |
|---:|---|---|
| 34659 | Integer | 34,659 |
| 3.2141 | Percent | 3.2% |
| 5.736 | Decimal | 5.7 |
| True | Boolean | TRUE |

The function does not modify the cell's numerical value.

Date and datetime display estimation uses the configured language-specific date format.

Numerical display estimates remain approximate because Excel regional settings can affect the final displayed representation.

### 10.2 Multiline Content

The `get_display_length()` function calculates the length of the longest line in a displayed value.

This prevents multiline content from being treated as one continuous line.

### 10.3 Width Calculation

When no explicit width is defined, the column width is calculated using:

```text
Content Width =
    Maximum(
        Header Length,
        Longest Displayed Cell Value
    )
```

The final width is:

```text
Column Width =
    Minimum(
        Maximum Width,
        Maximum(
            Minimum Width,
            Content Width + Padding
        )
    )
```

### 10.4 Explicit Width Overrides

When a column definition provides an explicit width, that width takes precedence over dynamic sizing.

This allows individual reports to define fixed widths where appropriate.

### 10.5 URL Width Limit

URL columns have a separate maximum width.

The effective URL width limit is the smaller of:

- General maximum column width
- Configured URL maximum width

This prevents long website URLs from making the entire workbook difficult to navigate.

### 10.6 Limitations

The width calculation is based on character length rather than exact rendered font measurements.

Consequently, displayed widths may vary depending on:

- Excel version
- Font metrics
- Operating system
- Unicode characters
- Display scaling

The calculation provides an approximation rather than pixel-perfect sizing.

Report-specific summary and glossary layouts may use explicit widths instead of dynamic sizing.

## 11. Reporting Configuration

Shared Excel appearance settings are defined in:

```text
config/reporting.toml
```

The current configuration is:

```toml
[excel]

url_width = 68
min_width = 5
max_width = 70
width_padding = 2
hyperlink_color = "0563C1"
```

### Configuration Reference

| Setting | Default | Description |
|---|---:|---|
| `url_width` | 68 | Maximum dynamically calculated URL column width |
| `min_width` | 5 | Minimum dynamically calculated column width |
| `max_width` | 70 | General maximum dynamically calculated column width |
| `width_padding` | 2 | Additional space for readability |
| `hyperlink_color` | `0563C1` | Hyperlink font color |

These settings affect report presentation rather than analytical results.

Technical analytical defaults and model settings are managed separately in:

```text
config/config.toml
```

### 11.1 Shared Report Language Configuration

Report language is configured separately from Excel appearance settings.

Users select `report_language` in the `Input Parameters` worksheet of `User_Inputs.xlsx`. The technical fallback remains in `config/config.toml`:

```toml
[reporting]
report_language = "en"
```

Supported language codes:

| Code | Language |
|---|---|
| `en` | English |
| `fa` | Persian |
| `de` | German |

The default language is English.

The workbook reader validates nonblank language values against installed translation catalogs. Language codes are normalized to lowercase. Invalid or unavailable values raise an input validation error rather than silently falling back.

The report runners call `get_effective_config(user_settings=...)` in `config/settings.py` to merge validated workbook overrides into a copy of the technical configuration. `get_report_language(effective_config)` then resolves the language in this order:

1. Nonblank, valid workbook `report_language`.
2. Technical `reporting.report_language`.
3. Legacy `ctr_opportunities.report_language`.
4. Default language (`en`).

Missing or blank optional workbook values preserve the technical fallback. The same resolution applies to standard and standalone report execution. Neither the TOML file nor the supplied configuration dictionary is modified.

The workbook also supports three analytical overrides: `minimum_potential_clicks_absolute`, `minimum_potential_clicks_ratio`, and `minimum_ctr_improvement`. These are applied to the combined main CTR Opportunities analysis before presentation, not to the performance report or independent device-specific analysis. Their technical defaults remain in `config/config.toml`. Excel appearance settings remain in `config/reporting.toml`.

The configuration applies to both analytical Excel reports.

It does not localize the data validation report, CSV schemas, output filenames, configuration keys, or terminal messages.

### 11.2 Translation Resolution

The `Translator` class manages translation lookup and language-specific presentation settings.

Example:

```python
from src.presentation.localization import Translator

translator = Translator("de")

label = translator("common.not_available")

count = translator(
    "common.count_of_total",
    count=82,
    total=2359,
)
```

Translation keys use a nested namespace structure.

Formatting placeholders allow translated messages to include dynamic report values.

Translation catalogs must contain the complete set of required keys and compatible placeholders.

Missing translation keys raise an error instead of silently falling back to English.

Language-specific formatting defaults may be used for additional languages that do not define custom formatting rules.

### 11.3 Adding a New Language

To introduce an additional report language:

1. Create a UTF-8 JSON translation catalog using the English catalog as the reference structure.
2. Preserve all translation keys.
3. Preserve compatible formatting placeholders.
4. Translate the displayed text values.
5. Save the catalog using a valid lowercase language code.
6. Review worksheet direction and language-specific formatting rules.
7. Update the localization infrastructure if additional formatting behavior is required.
8. Run the automated tests.
9. Generate both analytical Excel reports.
10. Compare their numerical and structural results against the English reports.
11. Inspect the translated workbooks visually.

Translation catalogs are stored in:

```text
src/presentation/translations/
```

Adding a catalog alone does not guarantee complete language-specific formatting or translation quality.

### 11.4 Portable Application Resources

The portable Windows application uses external configuration files and translation catalogs. The user input workbook must also be available at the application root.

These resources must remain available relative to the application root.

The shared project path infrastructure resolves the application root for both source-code and packaged execution.

Relevant implementation:

```text
config/paths.py
```

The multilingual portable build must be rebuilt and validated before public release.

## 12. CTR Opportunities Report

The CTR Opportunities workbook is stored at:

```text
reports/seo_opportunities/ctr_opportunities.xlsx
```

The workbook contains five worksheets.

The following worksheet and column names refer to the English report. Their localized equivalents are displayed when Persian or German is selected.

| Worksheet | Purpose |
|---|---|
| Summary | Aggregated performance and opportunity metrics |
| Opportunities | Prioritized page-level opportunities |
| Mobile Opportunities | Independent mobile opportunities |
| Desktop Opportunities | Independent desktop opportunities |
| Methodology & Glossary | Analytical definitions and interpretation |

### 12.1 Opportunities Worksheet

The primary opportunities worksheet contains nine columns.

| No. | Column | Display Type |
|---:|---|---|
| 1 | Pages | URL hyperlink |
| 2 | Position | Decimal |
| 3 | Impressions | Integer |
| 4 | Clicks | Integer |
| 5 | CTR | Percentage |
| 6 | Expected CTR | Percentage |
| 7 | Estimation Method | Text |
| 8 | Potential Extra Clicks | Integer |
| 9 | Cumulative Coverage | Percentage |

The report includes all eligible opportunities identified by the combined analytical workflow.

Opportunities are sorted by estimated potential additional clicks.

Cumulative coverage supports flexible prioritization without automatically excluding opportunities beyond a fixed coverage threshold.

### 12.2 Device-Specific Worksheets

The mobile and desktop worksheets contain eight columns.

| No. | Column |
|---:|---|
| 1 | Pages |
| 2 | Position |
| 3 | Impressions |
| 4 | Clicks |
| 5 | CTR |
| 6 | Expected CTR |
| 7 | Potential Extra Clicks |
| 8 | Cumulative Coverage |

The device-specific workflow does not use the combined estimation method column or the three workbook overrides for combined opportunity eligibility.

Separate device-level input data is required.

The standard application entry point does not supply these files, so the worksheets may contain no identified opportunities.

### 12.3 Summary and Methodology

The summary provides aggregated analytical results and an illustrative opportunity-adjusted performance scenario.

The methodology worksheet explains the analytical assumptions and report terminology.

These worksheets are prepared using report-specific logic.

They do not necessarily follow the same layout or sizing rules as the primary opportunity table.

The previous `Opportunity Details` worksheet is not part of the current workbook structure.

Detailed methodology is documented in:

[CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)

## 13. CTR Performance Report

The CTR Performance workbook is stored at:

```text
reports/ctr_performance/ctr_performance_analysis.xlsx
```

The workbook contains two worksheets.

Worksheet names, column titles, categorical labels, and glossary content are localized through the performance report adapter.

| Worksheet | Purpose |
|---|---|
| All Pages | Page-level performance and comparative metrics |
| Methodology & Glossary | Analytical context and field definitions |

The All Pages worksheet provides a broader analytical view than the opportunity report. The three workbook opportunity thresholds do not filter its rows or change its analytical estimates.

Its fields include:

- Current search performance
- Historical performance comparisons
- Current peer comparisons
- Statistical reference CTR
- Historical expected CTR
- Machine learning expected CTR
- Machine learning impression coverage
- Signed CTR differences

The worksheet definition and glossary are maintained in:

```text
src/reporting/definitions/ctr_performance.py
```

Detailed analytical methodology is documented in:

[CTR Performance Report](CTR_PERFORMANCE_REPORT.md)

## 14. Data Validation Report

The data validation workbook is stored at:

```text
reports/data_validation_report.xlsx
```

Its purpose is to document the quality and processing status of the input datasets.

The report includes information such as:

- Input record counts
- Accepted record counts
- Rejected record counts
- Duplicate records
- Missing and invalid values
- Source file processing statistics
- Processing details

The validation report is generated by the data validation infrastructure.

Its primary implementation is located in:

```text
src/data/validation/validation_report.py
```

The validation workbook has its own generation logic and is not entirely managed through the shared CTR reporting engine.

The validation report remains in English regardless of the selected analytical report language.

## 15. CSV Outputs

The current application provides implemented CSV outputs through specific analytical workflows.

### 15.1 CTR Opportunities CSV

```text
reports/seo_opportunities/ctr_opportunities.csv
```

This output supports detailed technical investigation of page-level analytical results.

It includes additional diagnostic fields that are not necessarily displayed in the Excel workbook.

### 15.2 Machine Learning CSV

```text
reports/ctr_ml/ctr_ml_analysis.csv
```

This output contains daily analytical observations and CTR estimates generated by the machine learning workflow.

It supports:

- Prediction diagnostics
- Historical reference investigation
- Model output inspection
- Further numerical analysis

### 15.3 Excel and CSV Responsibilities

| Characteristic | Excel | CSV |
|---|---|---|
| Business-oriented presentation | Yes | Limited |
| Multiple worksheets | Yes | No |
| Hyperlinks and display styles | Yes | No |
| Detailed analytical diagnostics | Selected fields | Broader field coverage |
| Programmatic downstream processing | Supported | More suitable |
| Human-readable summaries | Yes | Limited |

CSV files are not subject to Excel's worksheet row limit.

However, opening a large CSV in Excel may prevent the complete dataset from being displayed.

Large analytical CSV files should be inspected using Python or other suitable data processing tools.

### 15.4 Language Independence

CSV output filenames, column identifiers, and analytical values are not localized.

This preserves stable output contracts for programmatic downstream processing.

Report language selection affects the presentation of analytical Excel workbooks rather than the underlying CSV datasets.

## 16. Adding a New Report

New analytical reports should reuse the shared reporting infrastructure where appropriate.

### Step 1: Implement Analytical Calculations

Keep analytical calculations within the appropriate analysis module.

```text
src/analysis/
```

The Excel exporter should not contain report-specific statistical or machine learning calculations.

### Step 2: Define the Report Structure

Create a report definition containing the required columns and worksheets.

```text
src/reporting/definitions/
```

Example:

```python
from src.reporting.schemas import Column, Sheet


def definition():
    return Sheet(
        name="Example Report",
        columns=(
            Column("page", "Pages", "url"),
            Column("impressions", "Impressions", "integer"),
            Column("clicks", "Clicks", "integer"),
            Column("ctr", "CTR", "percent", precision=1),
        ),
    )
```

### Step 3: Prepare Report Records

Convert analytical results into records matching the defined column keys.

Ensure that numerical units are compatible with the selected display types.

For example, percentage-formatted report fields must follow the reporting layer's percentage-scale convention.

### Step 4: Generate the Workbook

Use the shared reporting engine.

```python
from src.reporting.engine import excel_report

exporter = excel_report()

exporter.table(
    definition(),
    [
        {
            "page": "https://example.test/page/1",
            "impressions": 1000,
            "clicks": 32,
            "ctr": 3.2,
        }
    ],
)

exporter.save("reports/example_report.xlsx")
```

This example demonstrates the reporting interface using synthetic data.

The CTR value is already expressed on the percentage scale.

### Step 5: Integrate Localization

Use stable analytical field identifiers and translated display labels.

Add the required translation keys to every supported translation catalog.

Localize worksheet names, column titles, categorical display values, methodology descriptions, and report messages where applicable.

Preserve numerical values, analytical units, and hyperlink destinations.

Use native Excel date and numeric types whenever appropriate.

### Step 6: Document the Report

Document:

- Report purpose
- Input data
- Analytical methodology
- Output fields
- Configuration
- Interpretation
- Limitations

### Step 7: Add Automated Tests

New reports should include tests covering:

- Worksheet names
- Column order
- Field mapping
- Numerical formatting
- Missing values
- URL hyperlinks
- Column width behavior
- Workbook generation

## 17. Testing and Quality Assurance

The reporting infrastructure is covered by automated tests.

Relevant test areas include:

- Column definitions
- Report structure
- Excel workbook generation
- Numerical display formatting
- Percentage formatting
- URL decoding
- Hyperlink destinations
- Dynamic column width calculation
- Explicit width overrides
- Minimum and maximum width limits
- URL width limits
- Multiline display content
- Preservation of numerical cell values
- Translation catalog completeness
- Formatting placeholder consistency
- Language selection and translation lookup
- Worksheet direction and cell alignment
- Localized date and number formatting
- Native Excel date and numeric data types
- Localized analytical report generation
- Missing translation key handling
- Empty opportunity worksheet presentation
- Workbook language and threshold validation, precedence, and fallback
- Shared configuration resolution in standard and standalone runners

Dedicated workbook override tests are located in `tests/test_user_input_overrides.py` and `tests/test_user_input_integration.py`.

Run the complete project test suite using:

```bash
python -m pytest -q
```

The latest recorded complete project test run reported:

| Metric | Result |
|---|---:|
| Passed tests | 1,001 |
| Passed subtests | 7 |
| Failed tests | 0 |

Reporting tests verify implementation behavior and output contracts.

They do not establish the accuracy or causal effectiveness of the underlying SEO estimates.

### 17.1 Multilingual Report Validation

The English, Persian, and German analytical Excel reports were generated using identical input data and analytical settings.

| Validation Metric | Result |
|---|---:|
| Supported languages | 3 |
| Generated analytical workbooks | 6 |
| Worksheet comparisons | 14 |
| Successful worksheet comparisons | 14 |
| Detected mismatches | 0 |

The comparison checked:

- Worksheet structure and dimensions.
- Numerical values within the configured comparison tolerance.
- Cell data types.
- Native date values and applicable date formats.
- Hyperlink destinations.
- Worksheet direction.
- Merged cell ranges.
- Selected translated headers and categorical values.
- Applicable formatting requirements.

All three languages produced identical reported analytical totals:

| Analytical Metric | Result |
|---|---:|
| Analyzed pages | 2,359 |
| Eligible opportunities | 82 |
| Estimated additional clicks | Approximately 4,946 |

Device-specific worksheets contained no device-level observations in the validation dataset.

Automated comparison does not independently establish the semantic correctness of every translation or the visual readability of every cell.

### 17.2 Workbook Override Validation

Three standard application runs were performed using the same prepared dataset and unchanged technical configuration:

| Setting or result | Initial defaults | Stricter overrides | Restored defaults |
|---|---:|---:|---:|
| Report language | en | de | en |
| Minimum additional clicks | 25 | 75 | 25 |
| Relative click threshold | 0.1% | 0.3% | 0.1% |
| Minimum CTR improvement | 0.5 pp | 1.5 pp | 0.5 pp |
| Analyzed pages | 2,359 | 2,359 | 2,359 |
| Eligible opportunities | 82 | 14 | 82 |
| Estimated additional clicks | 4,945.78 | 1,881.69 | 4,945.78 |

The stricter run preserved the diagnostic CSV dimensions (2,359 rows and 49 columns) and column identifiers. Of the 49 columns, 38 remained identical and 11 changed in the combined eligibility and prioritization layer. Both analytical reports were generated successfully.

After restoring the defaults, all CSV values matched the initial run exactly. Both analytical Excel workbooks also matched their initial worksheet names and cell values. This comparison used `data_only=True` and did not verify formatting, formulas, or binary identity. The initial baseline was generated with the new implementation, so this is a reproducibility check rather than a direct comparison with the previous software version.

## 18. Data Privacy

Generated analytical reports may contain commercially sensitive information.

Examples include:

- Website URLs
- Search performance metrics
- Historical performance
- Estimated optimization potential
- Page-level analytical diagnostics

Generated reports should remain outside the public repository unless their contents have been reviewed and explicitly approved for publication.

Anonymizing page URLs alone does not necessarily remove all commercially sensitive information.

Public report examples should use synthetic data or appropriately authorized and reviewed anonymized data.

## 19. Future Export Infrastructure

The reporting architecture includes modules reserved for future export capabilities.

Potential extensions include:

- Generic CSV export
- Parquet export
- Analytical database integration
- API-based reporting
- Business intelligence integration

The current generic reporting engine supports Excel.

The existing analysis-specific CSV outputs are functional, but the generic CSV exporter is not part of the current production workflow.

Database, Parquet, and API exporters should not be described as implemented capabilities until their functionality has been developed and tested.

Future structured exports may support tools such as:

- Tableau
- Power BI
- Looker Studio
- Analytical databases

The formatted Excel workbook is not intended to become the authoritative analytical data source.

## 20. Current Limitations

- Excel column widths are approximate.
- Report-specific row-height estimates are not exact AutoFit calculations.
- Native Excel numeric separators depend on regional settings.
- All currently supported date formats use the Gregorian calendar.
- Additional languages may require custom direction and formatting rules.
- Automated comparisons do not verify every translated text value.
- Some report-specific worksheets use explicit layout settings.
- Excel has worksheet size limitations.
- Displayed values may be rounded.
- Summing individually rounded displayed values may produce a different total from rounding the aggregate analytical result.
- Report-specific adapters must preserve the correct numerical unit conventions.
- Missing-value presentation may differ between reports.
- The generic reporting engine currently supports Excel only.
- Generated reports do not establish causal SEO improvement.
- Additional export infrastructure remains outside the current production workflow.

## 21. Implementation Reference

| Required Change | Relevant File |
|---|---|
| User report language and opportunity thresholds | `User_Inputs.xlsx` |
| Workbook parsing and validation | `src/user_inputs/manager.py` |
| Technical fallback configuration | `config/config.toml` |
| Effective configuration and language resolution | `config/settings.py` |
| Report runner integration | `run_ctr_opportunities.py`, `run_ctr_performance.py` |
| Translation lookup and localized formatting | `src/presentation/localization.py` |
| Translation catalogs | `src/presentation/translations/` |
| Performance report localization | `src/reporting/definitions/performance_localization.py` |
| Source and portable application paths | `config/paths.py` |
| Shared Excel appearance | `src/reporting/styles.py` |
| Dynamic column sizing | `src/reporting/styles.py` |
| Default reporting settings | `config/reporting.toml` |
| Shared display conversions | `src/reporting/formatters.py` |
| Column and worksheet contracts | `src/reporting/schemas.py` |
| Reporting engine | `src/reporting/engine.py` |
| Excel workbook generation | `src/reporting/exporters/excel.py` |
| Opportunity report columns | `src/reporting/definitions/ctr_opportunities.py` |
| Performance report columns and glossary | `src/reporting/definitions/ctr_performance.py` |
| Opportunity report data preparation | `src/analysis/seo_opportunities/ctr/reporting.py` |
| Data validation workbook | `src/data/validation/validation_report.py` |

## 22. Related Documentation

- [Architecture and Data Flow](ARCHITECTURE_AND_DATA_FLOW.md)
- [CTR Opportunities Report](CTR_OPPORTUNITIES_REPORT.md)
- [CTR Performance Report](CTR_PERFORMANCE_REPORT.md)
- [Machine Learning](MACHINE_LEARNING.md)
- [User Guide](USER_GUIDE.md)
