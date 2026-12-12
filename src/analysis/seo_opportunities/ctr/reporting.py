
"""CTR-specific report data adapter. Excel layout lives under src.reporting."""

from config.paths import PROJECT_ROOT
import tomllib
import re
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
        'historical_expected_ctr',
        'historical_impression_coverage',
        'statistical_expected_ctr',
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


# Explain the selected estimation method behind an opportunity.
def explain(record):

    prefix = (
        'Conditional (position above 10 and up to 15). '
        if record.get('opportunity_status') == 'conditional'
        else ''
    )

    method = record.get('estimation_method') or 'Statistical'

    description = (
        f"{prefix}CTR {percent(record['CTR']):.1f}% versus "
        f"expected CTR {percent(record['expected_ctr']):.1f}%; "
    )

    if method == 'Historical':
        return (
            description
            + 'historical CTR estimate; positive estimated gap.'
        )

    if method == 'Machine Learning':
        return (
            description
            + 'machine learning CTR estimate; positive estimated gap.'
        )

    reference = (
        'same-type'
        if record.get('reference_model') == 'same_type'
        else 'general'
    )

    return (
        description
        + f'{reference} historical peer reference; '
        + 'evidence threshold passed.'
    )


# Map analysis fields to report columns.
def record_values(record):

    cumulative_coverage = percent(
        record.get('cumulative_coverage')
    )

    return {
        'Pages': str(record['landing_page']),
        'Position': round(float(record['avg_position']), 1),
        'Impressions': int(record['impressions']),
        'Clicks': int(record['clicks']),
        'CTR': percent(record['CTR'], precision=None),
        'Expected CTR': percent(
            record['expected_ctr'],
            precision=None,
        ),
        'Estimation Method': (
            record.get('estimation_method') or 'Statistical'
        ),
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
        'Cumulative Coverage': cumulative_coverage,
        'Cumulative Opportunity Coverage': cumulative_coverage,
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
                'The dates before the User Date Range used as the '
                'historical reference for statistical benchmarking, '
                'model training and historical fallback estimates. '
                'Rolling historical features may also use observations '
                'from earlier days within the evaluation period.',
            ),
            (
                'Actual Performance',
                'Observed Google organic clicks, impressions, CTR and '
                'position during the User Date Range.',
            ),
            (
                'Estimated Performance',
                'A hypothetical CTR improvement scenario for the User '
                'Date Range based on the selected eligible estimate. '
                'Impressions and position are held constant; this is '
                'not a future traffic forecast.',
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
                'Display Precision',
                'CTR values are displayed with one decimal place. '
                'Display formatting does not reduce the precision of '
                'underlying calculations or eligibility decisions. '
                'Small nonzero CTR values may appear as 0.0%.',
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
                'The smallest eligible CTR estimate that is strictly '
                'greater than the observed page CTR. Statistical, Historical '
                'and Machine Learning estimates are evaluated independently. '
                'Each estimate must satisfy the minimum potential clicks '
                'and minimum CTR improvement thresholds before selection. '
                'Device reports use statistical estimates only and do not '
                'apply these additional thresholds.',
            ),
            (
                'Estimation Method',
                'The method responsible for the selected Expected CTR: '
                'Statistical, Historical or Machine Learning. '
                'When eligible estimates are identical, the selection '
                'order is Statistical, Historical, then Machine Learning.',
            ),
            (
                'Potential Extra Clicks',
                'Positive difference between estimated clicks at the '
                'selected Expected CTR and observed clicks during the '
                'User Date Range, assuming unchanged impressions. '
                'This is an estimated scenario, not a guaranteed result.',
            ),
            (
                'Cumulative Coverage',
                'Running total of Potential Extra Clicks divided by '
                'total potential extra clicks from all eligible '
                'opportunities, ordered from highest potential to '
                'lowest. The user chooses any desired coverage threshold.',
            ),
            (
                'Mobile / Desktop Opportunities',
                'Independent statistical device-specific analyses when '
                'matching device exports are supplied. Their results '
                'must not be added to the all-devices report.',
            ),
        ]),

        ('METHODOLOGY & ASSUMPTIONS', [
            (
                'Statistical Method',
                'Estimates CTR using historical observations from other '
                'pages with comparable search positions. Pages with more '
                'similar positions receive greater influence. The target '
                'page is excluded from its own peer reference.',
            ),
            (
                'Statistical Eligibility',
                'Requires a valid positive CTR gap, sufficient effective '
                'historical peers and the statistical evidence threshold '
                'to be satisfied. These statistical checks do not determine '
                'eligibility for the other estimation methods.',
            ),
            (
                'Historical Method',
                'Uses the impression-weighted CTR of the same page during '
                'the preceding 84 calendar days for each evaluation day. '
                'The current observation and future observations are '
                'excluded from its historical calculation.',
            ),
            (
                'Historical Fallback',
                'When a page has no usable historical CTR, the method '
                'uses the impression-weighted CTR of its page type from '
                'the pre-evaluation reference data. If unavailable, it '
                'uses the overall historical CTR from that reference data. '
                'Fallback estimates do not represent the page own history.',
            ),
            (
                'Machine Learning Model',
                'A HistGradientBoostingRegressor trained on daily '
                'observations before the evaluation period. Features '
                'include current impressions and position, page type, '
                'calendar information and rolling historical features '
                'covering 28, 84, 182 and 364 calendar days.',
            ),
            (
                'Daily Estimation',
                'Historical and Machine Learning estimates are generated '
                'for available daily observations within the selected '
                'evaluation period. Daily expected clicks are aggregated '
                'to page level, producing impression-weighted CTR estimates.',
            ),
            (
                'Historical and ML Eligibility',
                'Each method requires a finite expected CTR between zero '
                'and one, a strictly positive CTR gap and full coverage '
                'of the page evaluation-period impressions. '
                'These gaps are not statistically significance-tested.',
            ),
            (
                'Position Requirements',
                'The all-devices report considers pages with an average '
                'position between 1 and 15. Opportunities with positions '
                'up to 10 are primary; those above 10 and up to 15 '
                'are conditional.',
            ),
            (
                'Minimum Potential Clicks',
                'The effective minimum potential clicks threshold is the '
                'greater of the configured absolute minimum and the '
                'page-type relative threshold. The relative threshold is '
                'calculated by multiplying total actual clicks from all '
                'analyzed pages of that type during the User Date Range '
                'by the configured ratio and rounding upward. '
                'Both parameters are configurable in config/config.toml. '
                'Each estimation method must meet the effective threshold '
                'independently before estimate selection. This rule applies '
                'only to the all-devices report and is a prioritization '
                'rule, not a statistical significance threshold.',
            ),
            (
                'Minimum CTR Improvement',
                'The minimum absolute difference between an estimated '
                'CTR and the observed page CTR. The default threshold '
                'is 0.5 percentage points, represented as 0.005 in '
                'config/config.toml. Each estimation method must satisfy '
                'this threshold independently before estimate selection. '
                'This rule applies only to the all-devices report. '
                'It is a practical prioritization threshold, not a '
                'statistical significance test.',
            ),
            (
                'Opportunity Identification',
                'A page is eligible when at least one estimation method '
                'satisfies its method-specific eligibility requirements, '
                'the effective minimum potential clicks threshold and '
                'the minimum CTR improvement threshold. Estimates that '
                'fail any applicable requirement are excluded before '
                'selecting the smallest remaining eligible CTR estimate. '
                'Every eligible opportunity is included without an '
                'automatic cumulative coverage cutoff.',
            ),
            (
                'Opportunity Ordering',
                'Pages are sorted by Potential Extra Clicks in descending '
                'order. Cumulative Coverage allows the SEO manager to '
                'choose their own priorities.',
            ),
            (
                'Model Interpretation',
                'The estimates identify potential CTR improvement '
                'opportunities under observed search conditions. '
                'They do not establish causal effects, achievable '
                'improvements or guaranteed future clicks.',
            ),
            (
                'Estimation Assumptions',
                'Estimated Performance keeps impressions and position '
                'unchanged and applies the selected CTR estimate to '
                'the User Date Range. It is not a future forecast.',
            ),
            (
                'Device Reports',
                'Mobile and desktop are analyzed independently using '
                'statistical benchmarking when device data is available. '
                'Historical and Machine Learning estimates participate '
                'only in the all-devices opportunity analysis.',
            ),
        ]),
    ]


# Load Excel reporting options.
def _options():

    path = PROJECT_ROOT / 'config' / 'reporting.toml'

    if not path.exists():
        return {}

    with path.open('rb') as file:
        return tomllib.load(file).get('excel', {})


# Export CTR opportunities and their selected estimation methods.
def write_ctr_workbook(
    analysis,
    selected,
    summary,
    output_path,
    language='en',
    device_reports=None,
    device_summary=None,
):

    from openpyxl.styles import Font, PatternFill
    from dataclasses import replace
    from src.reporting.styles import get_cell_alignment
    from src.data.schemas import col

    device_reports = device_reports or {}
    device_summary = device_summary or {}

    writer = excel_report(_options(), language=language)
    translate = writer.translate

    # Resolve translated summary labels.
    def summary_text(key):
        return translate(f'opportunities.summary.{key}')

    # Resolve translated section headings.
    def section_text(key):
        return translate(f'opportunities.sections.{key}')

    # Resolve translated column titles.
    def column_text(label):
        key = re.sub(r'[^a-z0-9]+', '_', label.lower()).strip('_')
        return translate(f'columns.{key}')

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

    start = summary.get('evaluation_start')
    end = summary.get('evaluation_end')

    period = (
        translate('common.date_range', start=writer.translator.format_date(start), end=writer.translator.format_date(end))
        if start and end
        else translate('common.not_available')
    )

    historical_start = summary.get('historical_start')
    historical_end = summary.get('historical_end')

    historical_range = (
        translate(
            'common.historical_date_range',
            start=writer.translator.format_date(historical_start),
            end=writer.translator.format_date(historical_end),
        )
        if historical_start and historical_end
        else translate('common.not_available')
    )

    sheet = writer.create_sheet(translate('sheets.summary'))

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

    heading(1, translate('opportunities.sections.report_information'))
    titles(2, translate('common.metric'), translate('common.value'))

    entry(3, translate('opportunities.summary.user_date_range'), period)
    entry(4, translate('opportunities.summary.historical_date_range'), historical_range)
    entry(5, translate('opportunities.summary.actual_performance'), translate('opportunities.summary.actual_performance_description'))

    entry(
        6,
        translate('opportunities.summary.estimated_performance'),
        translate('opportunities.summary.estimated_performance_description'),
    )

    heading(8, translate('opportunities.sections.ctr_improvement_opportunities'))
    titles(9, translate('common.metric'), translate('common.value'))

    entry(10, translate('opportunities.summary.device_scope'), translate('opportunities.summary.all_devices'))

    for row, label in [
        (12, 'Article'),
        (13, 'Category'),
        (14, 'Product'),
        (15, 'Others'),
    ]:

        entry(
            row,
            summary_text(('other' if label == 'Others' else label.lower()) + '_pages'),
            translate(
                'common.count_of_total',
                count=counts[label],
                total=analyzed_counts[label],
            ),
        )

    entry(
        16,
        translate('opportunities.summary.total_pages'),
        translate(
            'common.count_of_total',
            count=len(selected),
            total=len(analysis),
        ),
    )

    entry(17, translate('columns.potential_extra_clicks'), extra_clicks)

    sheet['A16'].font = Font(bold=True)
    sheet['B16'].font = Font(bold=True)
    sheet['A17'].font = Font(bold=True)
    sheet['B17'].font = Font(bold=True)

    sheet.merge_cells('A19:C19')

    sheet['A19'] = (
        translate('opportunities.summary.coverage_note')
    )

    heading(21, translate('opportunities.sections.opportunity_pages_performance'), 3)

    titles(
        22,
        translate('common.metric'),
        translate('opportunities.summary.actual_performance'),
        translate('opportunities.summary.estimated_performance'),
    )

    entry(
        23,
        translate('columns.clicks'),
        current_clicks,
        current_clicks + extra_clicks,
    )

    entry(24, translate('columns.impressions'), impressions, impressions)

    entry(
        25,
        translate('columns.ctr'),
        current_clicks / impressions if impressions else None,
        (
            (current_clicks + extra_clicks) / impressions
            if impressions
            else None
        ),
    )

    entry(26, translate('columns.position'), position, position)

    for colname in ('B', 'C'):
        sheet[f'{colname}25'].number_format = '0.0%'
        sheet[f'{colname}26'].number_format = '0.0'

    sheet.merge_cells('A28:C28')

    sheet['A28'] = (
        translate('opportunities.summary.opportunity_impact_note')
    )

    heading(30, translate('opportunities.sections.website_impact'), 3)

    titles(
        31,
        translate('common.metric'),
        translate('opportunities.summary.actual_performance'),
        translate('opportunities.summary.estimated_performance'),
    )

    entry(
        32,
        translate('columns.clicks'),
        site_clicks,
        site_clicks + extra_clicks,
    )

    entry(
        33,
        translate('columns.ctr'),
        site_clicks / site_impressions if site_impressions else None,
        (
            (site_clicks + extra_clicks) / site_impressions
            if site_impressions
            else None
        ),
    )

    for colname in ('B', 'C'):
        sheet[f'{colname}33'].number_format = '0.0%'

    sheet.merge_cells('A35:C35')

    sheet['A35'] = (
        translate('opportunities.summary.website_impact_note')
    )

    for row in (19, 28, 35):

        sheet.cell(row, 1).alignment = get_cell_alignment(writer.options,
            wrap_text=True,
            vertical='center',
        )

        sheet.row_dimensions[row].height = 33

    for row in (5, 6):

        sheet.cell(row, 2).alignment = get_cell_alignment(writer.options,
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

        # Estimation method is shown only in the all-devices report.
        fields = (
            ACTION_FIELDS
            if name == 'Opportunities'
            else DEVICE_FIELDS
        )

        definition = table_definition(name, fields)

        definition = replace(
            definition,
            name=translate(
                'sheets.' + name.lower().replace(' ', '_')
            ),
            columns=tuple(
                replace(
                    column,
                    title=column_text(column.title),
                )
                for column in definition.columns
            ),
        )

        for record in records:
            method = record.get('Estimation Method')
            if method:
                record['Estimation Method'] = translate(
                    'methods.' + method.lower().replace(' ', '_')
                )

        device_sheet = writer.table(
            definition,
            records,
        )

        if not records:

            if name == 'Opportunities':
                device_sheet['A2'] = translate('messages.no_opportunities')

            elif frame is None:
                device_sheet['A2'] = (
                    translate('messages.no_device_data')
                )

            else:
                device_sheet['A2'] = (
                    translate('messages.no_device_opportunities')
                )

        # Display empty-report messages across the full table width.
        if not records:
            device_sheet.merge_cells(
                start_row=2,
                start_column=1,
                end_row=2,
                end_column=len(definition.columns),
            )

            device_sheet['A2'].alignment = get_cell_alignment(
                writer.options,
                wrap_text=True,
                vertical='center',
            )

            device_sheet.row_dimensions[2].height = 30
    glossary = writer.create_sheet(translate('sheets.methodology_glossary'))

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

        glossary.cell(
            r, 1, section_text(
                re.sub(r'[^a-z0-9]+', '_', section_name.lower()).strip('_')
            )
        ).font = Font(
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
            glossary.cell(r, c, translate('common.' + title.lower())).font = Font(bold=True)

        r += 1

        for label, description in items:

            section_key = re.sub(
                r'[^a-z0-9]+', '_', section_name.lower()
            ).strip('_')

            item_key = re.sub(
                r'[^a-z0-9]+', '_', label.lower()
            ).strip('_')

            translation_key = (
                f'opportunities.glossary.{section_key}.{item_key}'
            )

            label = translate(translation_key + '.title')
            description = translate(translation_key + '.definition')

            label_cell = glossary.cell(r, 1, label)

            label_cell.alignment = get_cell_alignment(
                writer.options,
                wrap_text=True,
                vertical='center',
            )

            cell = glossary.cell(r, 2, description)

            cell.alignment = get_cell_alignment(writer.options,
                wrap_text=True,
                vertical='center',
            )

            glossary.row_dimensions[r].height = max(
                30,
                16 * (1 + len(description) // 100),
                16 * (1 + len(label) // 30),
            )

            r += 1

    # Apply language-aware alignment to custom worksheets.
    for custom_sheet in (sheet, glossary):

        for row in custom_sheet.iter_rows():

            for cell in row:

                if cell.value is None:
                    continue

                kind = (
                    'decimal'
                    if isinstance(cell.value, (int, float))
                    else 'text'
                )

                cell.alignment = get_cell_alignment(
                    writer.options,
                    kind=kind,
                    vertical=cell.alignment.vertical or 'center',
                    wrap_text=bool(cell.alignment.wrap_text),
                )

    return writer.save(output_path)
