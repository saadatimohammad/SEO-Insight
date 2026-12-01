"""CTR-specific report data adapter. Excel layout lives under src.reporting."""

from pathlib import Path
import tomllib
import pandas as pd

from src.analysis.seo_opportunities.ctr.benchmark import (
    seo_benchmark_ctr,
    SOURCE_URL,
)

from src.reporting.formatters import percent, integer
from src.reporting.engine import excel_report

from src.reporting.definitions.ctr_opportunities import (
    ACTION_FIELDS,
    DEVICE_FIELDS,
    table_definition,
    SISTRIX_DESCRIPTION,
)


# Format CTR report values for previous callers.
def display_value(value, field):

    if field in {
        'actual_ctr',
        'expected_ctr',
        'seo_benchmark_ctr',
        'historical_peak_ctr',
        'historical_minimum_ctr',
        'best_historical_ctr',
        'achieved_coverage',
        'cumulative_coverage',
        'ml_expected_ctr',
        'ml_covered_actual_ctr',
        'ml_impression_coverage',
    }:
        return percent(value)

    if field == 'position':
        return round(float(value), 1)

    if field in {
        'potential',
        'selected_potential_clicks',
        'eligible_potential_clicks',
    }:
        return integer(value)

    return value


# Explain the statistical evidence behind an opportunity.
def explain(record):

    prefix = (
        'Conditional (position 11–15). '
        if record.get('opportunity_status') == 'conditional'
        else ''
    )

    reference = (
        'same-type'
        if record.get('reference_model') == 'same_type'
        else 'general'
    )

    return (
        f"{prefix}CTR {percent(record['CTR']):.1f}% versus "
        f"expected CTR {percent(record['expected_ctr']):.1f}%; "
        f"{reference} historical reference; evidence threshold passed."
    )


# Map analysis fields to report columns.
def record_values(record):

    return {
        'Pages': str(record['landing_page']),
        'Position': round(float(record['avg_position']), 1),
        'Impressions': int(record['impressions']),
        'Clicks': int(record['clicks']),
        'CTR': percent(record['CTR'], precision=None),
        'Expected CTR': percent(record['expected_ctr'], precision=None),
        'ML Expected CTR': percent(
            record.get('ml_expected_ctr'),
            precision=None,
        ),
        'ML Actual CTR': percent(
            record.get('ml_covered_actual_ctr'),
            precision=None,
        ),
        'ML Impression Coverage': percent(
            record.get('ml_impression_coverage')
        ),
        'SEO Benchmark CTR': percent(
            seo_benchmark_ctr(record['avg_position']),
            precision=None,
        ),
        'Historical Minimum CTR': percent(
            record.get('historical_minimum_ctr'),
            precision=None,
        ),
        'Historical Peak CTR': percent(
            record.get('historical_peak_ctr'),
            precision=None,
        ),
        'Best Historical CTR Performance': percent(
            record.get('best_historical_ctr'),
            precision=None,
        ),
        'Potential Extra Clicks': integer(
            record['potential_clicks']
        ),
        'Cumulative Opportunity Coverage': percent(
            record.get('cumulative_coverage')
        ),
        'Description': explain(record),
    }


# Count analyzed pages by page type.
def _count_types(frame):

    counts = (
        frame['page_type'].value_counts().to_dict()
        if 'page_type' in frame
        else {}
    )

    return {
        label: int(counts.get(key, 0))
        for label, key in (
            ('Product', 'product'),
            ('Category', 'category'),
            ('Article', 'article'),
            ('Others', 'other'),
        )
    }


# Build report scope information.
def _scope_sections(analysis, summary, device_summary, order):

    counts = _count_types(analysis)

    rows = [
        ('Evaluation Period', _period(summary)),
        ('Pages Analyzed', int(summary['analyzed_pages'])),
        ('Products Analyzed', counts['Product']),
        ('Categories Analyzed', counts['Category']),
        ('Articles Analyzed', counts['Article']),
        ('Others Analyzed', counts['Others']),
        ('Eligible Opportunities', int(summary['eligible_pages'])),
        ('Historical Reference Pages', int(summary['training_pages'])),
        ('Opportunity Coverage', f"{summary['achieved_coverage']:.1%}"),
        (
            'All Eligible Potential Extra Clicks',
            integer(summary['eligible_potential_clicks']),
        ),
    ]

    for device in order:

        ds = device_summary.get(device, {})

        rows.extend([
            (
                f'{device.title()} Export Impressions',
                ds.get('impressions', 'Not supplied'),
            ),
            (
                f'{device.title()} Export Clicks',
                ds.get('clicks', 'Not supplied'),
            ),
            (
                f'{device.title()} Impression Coverage vs Main',
                f"{ds['impression_coverage']:.1%}"
                if ds.get('impression_coverage') is not None
                else 'Not supplied',
            ),
            (
                f'{device.title()} Click Coverage vs Main',
                f"{ds['click_coverage']:.1%}"
                if ds.get('click_coverage') is not None
                else 'Not supplied',
            ),
        ])

    return rows


# Format the evaluation period.
def _period(summary):

    start = summary.get('evaluation_start')
    end = summary.get('evaluation_end')

    return (
        f'{start} - {end}'
        if start and end
        else 'Not available'
    )


# Define report terminology and methodology.
def _glossary_sections(analysis, summary, device_summary, order):

    return [
        ('REPORT INFORMATION', [
            (
                'User Date Range',
                'The date range selected by the user for evaluating actual '
                'organic search performance and identifying CTR improvement '
                'opportunities.',
            ),
            (
                'Historical Date Range',
                'The dates before the User Date Range actually used as the '
                'historical peer-page reference for Expected CTR.',
            ),
            (
                'Actual Performance',
                'Observed Google organic clicks, impressions, CTR and '
                'position during the User Date Range.',
            ),
            (
                'Estimated Performance',
                'A hypothetical improvement scenario for the User Date '
                'Range based on historical peer CTR benchmarks. Impressions '
                'and position are held constant; this is not a future '
                'traffic forecast.',
            ),
        ]),

        ('METRICS & DEFINITIONS', [
            (
                'Pages',
                'Landing-page URL from Google Search Console; click the '
                'URL to open the page.',
            ),
            (
                'Clicks',
                'Number of times users clicked a Google Search result '
                'that led to the site during the User Date Range, as '
                'counted by Google Search Console.',
            ),
            (
                'Impressions',
                'Number of times a link to the site was shown in Google '
                'Search results during the User Date Range, subject to '
                'Search Console visibility and search-feature counting rules.',
            ),
            (
                'CTR (Click-Through Rate)',
                'Percentage of impressions resulting in clicks: '
                'Clicks / Impressions × 100. For groups of pages, divide '
                'total clicks by total impressions; do not average '
                'individual page CTR percentages.',
            ),
            (
                'Position',
                'Average position of the topmost result for the site or '
                'page in a Google Search impression. Summary Position is '
                'weighted by impressions; a smaller number usually means '
                'a higher position.',
            ),
            (
                'Expected CTR',
                'Model-derived historical CTR benchmark using other pages '
                'with comparable search positions; it is a reference, '
                'not a guaranteed CTR.',
            ),
            (
                'ML Expected CTR',
                'Impression-weighted CTR estimated by the Random Forest '
                'model for complete calendar weeks within the User Date '
                'Range. This is a complementary diagnostic estimate, '
                'not a target CTR or future traffic forecast.',
            ),
            (
                'ML Actual CTR',
                'Observed CTR calculated using only the impressions and '
                'clicks from the same complete calendar weeks covered '
                'by the machine learning model. Compare this value '
                'directly with ML Expected CTR.',
            ),
            (
                'ML Impression Coverage',
                'Percentage of total evaluation-period impressions '
                'included in the machine learning analysis. Partial '
                'coverage occurs when the selected date range includes '
                'incomplete calendar weeks. A value of zero indicates '
                'that no ML estimate is available for the page.',
            ),
            (
                'Potential Extra Clicks',
                'Positive gap between estimated clicks at the Expected '
                'CTR and observed clicks during the User Date Range, '
                'assuming unchanged impressions. A retrospective '
                'scenario, not a guaranteed future result.',
            ),
            (
                'Cumulative Opportunity Coverage',
                'Running total of Potential Extra Clicks, divided by '
                'total potential extra clicks from ALL eligible '
                'opportunities, ordered from highest potential to '
                'lowest. The user chooses any desired coverage threshold.',
            ),
            (
                'Mobile / Desktop Opportunities',
                'Independent device-specific analyses when matching '
                'device exports are supplied. Their results must not '
                'be added to the all-devices report.',
            ),
        ]),

        ('METHODOLOGY & ASSUMPTIONS', [
            (
                'Historical Comparison',
                'Expected CTR is estimated using other pages from the '
                'Historical Date Range; pages with more similar positions '
                'receive greater influence.',
            ),
            (
                'Reliable Evidence',
                'The model requires sufficient historical peer evidence '
                'and a statistically supported CTR gap. Some opportunities '
                'may be excluded by these checks; no 95% recall claim '
                'has been validated.',
            ),
            (
                'Opportunity Identification',
                'Every eligible opportunity is included. No automatic '
                '80% cutoff or other cumulative-coverage selection '
                'is applied.',
            ),
            (
                'Opportunity Ordering',
                'Pages are sorted by Potential Extra Clicks; Cumulative '
                'Opportunity Coverage allows the SEO manager to choose '
                'their own priorities.',
            ),
            (
                'Machine Learning Model',
                'A Random Forest regression model trained on historical '
                'weekly observations before the evaluation period. '
                'Features include historical CTR, impressions, position, '
                'page type and calendar information.',
            ),
            (
                'ML Evaluation Scope',
                'Only complete Monday-to-Sunday calendar weeks within '
                'the evaluation period are estimated. ML Actual CTR '
                'and ML Expected CTR use the same covered observations.',
            ),
            (
                'ML Interpretation',
                'Machine learning estimates expected observed CTR '
                'under the measured search conditions. The estimates '
                'do not establish achievable CTR improvements and '
                'do not determine opportunity eligibility, ordering '
                'or Potential Extra Clicks.',
            ),
            (
                'Estimation Assumptions',
                'Estimated Performance keeps impressions and position '
                'unchanged and applies the model-supported CTR '
                'improvement to the User Date Range; it is not '
                'a future forecast.',
            ),
            (
                'Device Reports',
                'Mobile and desktop are modeled independently when '
                'device data is available. Their opportunity totals '
                'are not additive with the main report. ML estimates '
                'are currently available only for the all-devices report.',
            ),
        ]),
    ]


# Load Excel reporting options.
def _options():

    path = (
        Path(__file__).resolve().parents[4]
        / 'config'
        / 'reporting.toml'
    )

    if not path.exists():
        return {}

    with path.open('rb') as file:
        return tomllib.load(file).get('excel', {})


# Export CTR opportunities and complementary ML estimates.
def write_ctr_workbook(
    analysis,
    selected,
    summary,
    output_path,
    language='en',
    device_reports=None,
    device_summary=None,
):

    from openpyxl.styles import Font, PatternFill, Alignment
    from src.data.schemas import col

    device_reports = device_reports or {}
    device_summary = device_summary or {}

    writer = excel_report(_options())

    if selected.empty and not {
        'potential_clicks',
        'landing_page',
    }.issubset(selected.columns):

        selected = selected.reindex(
            columns=['potential_clicks', 'landing_page']
        )

    selected = selected.sort_values(
        ['potential_clicks', 'landing_page'],
        ascending=[False, True],
        kind='stable',
    ).copy()

    total_potential = (
        float(selected['potential_clicks'].sum())
        if not selected.empty
        else 0
    )

    selected['cumulative_coverage'] = (
        selected['potential_clicks'].cumsum() / total_potential
        if total_potential
        else 0.0
    )

    current_clicks = (
        int(selected['clicks'].sum())
        if not selected.empty
        else 0
    )

    impressions = (
        int(selected['impressions'].sum())
        if not selected.empty
        else 0
    )

    extra_clicks = integer(total_potential)

    position = (
        float(
            (
                selected['avg_position']
                * selected['impressions']
            ).sum() / impressions
        )
        if impressions
        else None
    )

    # Site actuals use all valid evaluation-period pages.
    site_clicks = (
        int(analysis['clicks'].sum())
        if not analysis.empty and 'clicks' in analysis
        else 0
    )

    site_impressions = (
        int(analysis['impressions'].sum())
        if not analysis.empty and 'impressions' in analysis
        else 0
    )

    counts = _count_types(selected)
    analyzed_counts = _count_types(analysis)

    period = _period(summary)

    historical_start = summary.get('historical_start')
    historical_end = summary.get('historical_end')

    historical_range = (
        f'{historical_start} to {historical_end}'
        if historical_start and historical_end
        else 'Not available'
    )

    sheet = writer.workbook.create_sheet('Summary', 0)

    sheet.column_dimensions['A'].width = 39
    sheet.column_dimensions['B'].width = 41
    sheet.column_dimensions['C'].width = 43

    pale = PatternFill('solid', fgColor='DCEAF5')
    navy = '173858'

    # Create a formatted summary section heading.
    def heading(row, text, last=2):

        sheet.merge_cells(
            start_row=row,
            start_column=1,
            end_row=row,
            end_column=last,
        )

        cell = sheet.cell(row, 1, text)

        cell.fill = pale
        cell.font = Font(
            bold=True,
            color=navy,
            size=12,
        )

        sheet.row_dimensions[row].height = 29

        for c in range(1, last + 1):
            sheet.cell(row, c).fill = pale

    # Create summary column titles.
    def titles(row, *labels):

        for i, label in enumerate(labels, 1):
            sheet.cell(row, i, label).font = Font(bold=True)

    # Write a summary metric and its values.
    def entry(row, label, *values):

        sheet.cell(row, 1, label)

        for i, value in enumerate(values, 2):

            cell = sheet.cell(row, i, value)

            if isinstance(value, int):
                cell.number_format = '#,##0'

    heading(1, 'REPORT INFORMATION')
    titles(2, 'Metric', 'Value')

    entry(3, 'User Date Range', period)
    entry(4, 'Historical Date Range', historical_range)
    entry(5, 'Actual Performance', 'Measured during User Date Range')

    entry(
        6,
        'Estimated Performance',
        'CTR improvement scenario for User Date Range '
        'using historical peer benchmarks',
    )

    heading(8, 'CTR IMPROVEMENT OPPORTUNITIES')
    titles(9, 'Metric', 'Value')

    entry(10, 'Device Scope', 'All Devices (not device-segmented)')

    for row, label in [
        (12, 'Article'),
        (13, 'Category'),
        (14, 'Product'),
        (15, 'Others'),
    ]:

        entry(
            row,
            ('Other' if label == 'Others' else label) + ' Pages',
            f'{counts[label]:,} of {analyzed_counts[label]:,}',
        )

    entry(
        16,
        'Total Pages',
        f'{len(selected):,} of {len(analysis):,}',
    )

    entry(17, 'Potential Extra Clicks', extra_clicks)

    sheet['A16'].font = Font(bold=True)
    sheet['B16'].font = Font(bold=True)
    sheet['A17'].font = Font(bold=True)
    sheet['B17'].font = Font(bold=True)

    sheet.merge_cells('A19:C19')

    sheet['A19'] = (
        'All eligible CTR improvement opportunities are shown. '
        'No automatic coverage cutoff is applied; the SEO manager '
        'chooses which pages to prioritize.'
    )

    heading(21, 'OPPORTUNITY PAGES PERFORMANCE', 3)

    titles(
        22,
        'Metric',
        'Actual Performance',
        'Estimated Performance',
    )

    entry(
        23,
        'Clicks',
        current_clicks,
        current_clicks + extra_clicks,
    )

    entry(24, 'Impressions', impressions, impressions)

    entry(
        25,
        'CTR',
        current_clicks / impressions if impressions else None,
        (
            (current_clicks + extra_clicks) / impressions
            if impressions
            else None
        ),
    )

    entry(26, 'Position', position, position)

    for colname in ('B', 'C'):

        sheet[f'{colname}25'].number_format = '0.00%'
        sheet[f'{colname}26'].number_format = '0.00'

    sheet.merge_cells('A28:C28')

    sheet['A28'] = (
        'Assuming impressions remain unchanged, improving CTR '
        'could generate additional clicks across all identified '
        'opportunity pages.'
    )

    heading(30, 'WEBSITE IMPACT', 3)

    titles(
        31,
        'Metric',
        'Actual Performance',
        'Estimated Performance',
    )

    entry(
        32,
        'Clicks',
        site_clicks,
        site_clicks + extra_clicks,
    )

    entry(
        33,
        'CTR',
        site_clicks / site_impressions if site_impressions else None,
        (
            (site_clicks + extra_clicks) / site_impressions
            if site_impressions
            else None
        ),
    )

    for colname in ('B', 'C'):
        sheet[f'{colname}33'].number_format = '0.00%'

    sheet.merge_cells('A35:C35')

    sheet['A35'] = (
        'The estimated additional clicks from opportunity pages '
        'show their potential impact on overall website performance, '
        'with website impressions unchanged.'
    )

    for row in (19, 28, 35):

        sheet.cell(row, 1).alignment = Alignment(
            wrap_text=True,
            vertical='center',
        )

        sheet.row_dimensions[row].height = 33

    for row in (5, 6):

        sheet.cell(row, 2).alignment = Alignment(
            wrap_text=True,
            vertical='center',
        )

        sheet.row_dimensions[row].height = 32

    for name, frame in [
        ('Opportunities', selected),
        ('Mobile Opportunities', device_reports.get('mobile')),
        ('Desktop Opportunities', device_reports.get('desktop')),
    ]:

        if frame is None:

            records = []

        else:

            frame = frame.sort_values(
                ['potential_clicks', 'landing_page'],
                ascending=[False, True],
                kind='stable',
            ).copy()

            total = (
                float(frame['potential_clicks'].sum())
                if not frame.empty
                else 0
            )

            frame['cumulative_coverage'] = (
                frame['potential_clicks'].cumsum() / total
                if total
                else 0.0
            )

            records = [
                record_values(record)
                for record in frame.to_dict('records')
            ]

        # ML columns are available only in the all-devices report.
        fields = (
            ACTION_FIELDS
            if name == 'Opportunities'
            else DEVICE_FIELDS
        )

        device_sheet = writer.table(
            table_definition(name, fields),
            records,
        )

        if not records:

            if name == 'Opportunities':
                device_sheet['A2'] = 'No eligible opportunities found.'

            elif frame is None:
                device_sheet['A2'] = (
                    'No device data supplied for analysis.'
                )

            else:
                device_sheet['A2'] = (
                    'No eligible opportunities found '
                    'in the supplied device data.'
                )

    glossary = writer.workbook.create_sheet(
        'Methodology & Glossary'
    )

    glossary.column_dimensions['A'].width = 37
    glossary.column_dimensions['B'].width = 110

    r = 1

    for section_name, items in _glossary_sections(
        analysis,
        summary,
        device_summary,
        ('mobile', 'desktop'),
    ):

        if r > 1:
            r += 2

        glossary.merge_cells(
            start_row=r,
            start_column=1,
            end_row=r,
            end_column=2,
        )

        glossary.cell(r, 1, section_name).font = Font(
            bold=True,
            color=navy,
            size=12,
        )

        for c in (1, 2):
            glossary.cell(r, c).fill = pale

        glossary.row_dimensions[r].height = 28

        r += 1

        if section_name == 'REPORT INFORMATION':
            labels = ('Term', 'Definition')

        elif section_name == 'METRICS & DEFINITIONS':
            labels = ('Metric', 'Definition')

        else:
            labels = ('Method', 'Description')

        for c, title in enumerate(labels, 1):
            glossary.cell(r, c, title).font = Font(bold=True)

        r += 1

        for label, description in items:

            glossary.cell(r, 1, label)

            cell = glossary.cell(r, 2, description)

            cell.alignment = Alignment(
                wrap_text=True,
                vertical='center',
            )

            glossary.row_dimensions[r].height = max(
                30,
                16 * (1 + len(description) // 100),
            )

            r += 1

    return writer.save(output_path)