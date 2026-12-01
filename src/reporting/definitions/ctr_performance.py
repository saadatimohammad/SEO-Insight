"""All-pages CTR performance: column contract and human-readable glossary."""

from src.reporting.schemas import Column, Sheet


PERCENT = {
    'CTR',
    'Historical Minimum CTR',
    'Historical Median CTR',
    'Historical Maximum CTR',
    'Best Rank-Comparable Historical CTR',
    'Same-Type CTR',
    'Same-Type Rank-Matched Peer CTR',
    'Site Rank-Matched Peer CTR',
    'Expected CTR (Historical Peers)',
    'CTR Difference vs Historical Median',
    'CTR Difference vs Same-Type',
    'CTR Difference vs Site',
    'CTR Difference vs Expected',
    'ML Expected CTR',
    'ML Actual CTR',
    'CTR Difference vs ML',
    'ML Impression Coverage',
}

INTEGER = {
    'Clicks',
    'Impressions',
    'Valid Historical Windows',
    'Rank-Comparable Windows',
}

DECIMAL = {
    'Position',
}

FIELDS = (
    'Pages',
    'Page Type',
    'Clicks',
    'Impressions',
    'CTR',
    'Position',
    'Historical Median CTR',
    'Historical Minimum CTR',
    'Historical Maximum CTR',
    'Best Rank-Comparable Historical CTR',
    'First Seen Date',
    'Last Seen Date',
    'Valid Historical Windows',
    'Rank-Comparable Windows',
    'CTR Difference vs Historical Median',
    'Same-Type CTR',
    'CTR Difference vs Same-Type',
    'Same-Type Rank-Matched Peer CTR',
    'CTR Difference vs Site',
    'Site Rank-Matched Peer CTR',
    'Expected CTR (Historical Peers)',
    'CTR Difference vs Expected',
    'Reference Model',
    'ML Expected CTR',
    'ML Actual CTR',
    'CTR Difference vs ML',
    'ML Impression Coverage',
)


# Define all performance report columns and formatting types.
def definition():

    return Sheet(
        'All Pages',
        tuple(
            Column(
                key=k,
                title=k,
                precision=3 if k in PERCENT and k != 'ML Impression Coverage' else None,
                kind=(
                    'url' if k == 'Pages'
                    else 'percent' if k in PERCENT
                    else 'integer' if k in INTEGER
                    else 'decimal' if k in DECIMAL
                    else 'text'
                ),
            )
            for k in FIELDS
        ),
    )


# Meaning, calculation and interpretation of report columns.
GLOSSARY = {
    'Pages': (
        'Landing page URL',
        'URL after quality filtering',
        'One row per page with evaluation-period impressions.',
    ),

    'Page Type': (
        'Page classification',
        'URL rules: product, category, article or other',
        'Depends on configured URL patterns.',
    ),

    'Clicks': (
        'Clicks in evaluation period',
        'Sum of page clicks',
        'Observed clicks.',
    ),

    'Impressions': (
        'Impressions in evaluation period',
        'Sum of page impressions',
        'Observed impressions.',
    ),

    'CTR': (
        'Current page click-through rate',
        'Clicks / Impressions',
        'CTR over the full evaluation period.',
    ),

    'Position': (
        'Current average search position',
        'Impression-weighted average position',
        'Lower position number generally means higher rank.',
    ),

    'Historical Median CTR': (
        'Typical historical period CTR',
        'Median CTR of valid historical windows',
        'Not the CTR of all historical impressions pooled.',
    ),

    'Historical Minimum CTR': (
        'Lowest historical period CTR',
        'Minimum CTR across valid historical windows',
        'All historical ranks considered.',
    ),

    'Historical Maximum CTR': (
        'Highest historical period CTR',
        'Maximum CTR across valid historical windows',
        'Not a guaranteed repeatable CTR.',
    ),

    'Best Rank-Comparable Historical CTR': (
        'Best historical CTR at a similar position',
        'Highest historical window CTR within ±2 positions '
        'of current position',
        'Only valid historical windows with comparable rank.',
    ),

    'First Seen Date': (
        'First observed date for this page',
        'Earliest date with positive impressions in supplied cleaned data',
        'Not necessarily publication date.',
    ),

    'Last Seen Date': (
        'Most recent observed date for this page',
        'Latest date with positive impressions in supplied cleaned data',
        'Not necessarily the last day indexed.',
    ),

    'Valid Historical Windows': (
        'Number of valid historical periods',
        'Full, nonoverlapping windows meeting the minimum impression rule',
        'Each window has the same length as evaluation.',
    ),

    'Rank-Comparable Windows': (
        'Historical windows with similar rank',
        'Valid windows within ±2 positions of current position',
        'Subset of valid historical windows.',
    ),

    'CTR Difference vs Historical Median': (
        'Current CTR compared with historical median CTR',
        'CTR − Historical Median CTR',
        'Positive means current CTR is higher; direct difference of rates.',
    ),

    'Same-Type CTR': (
        'CTR of all pages of the same type',
        'Same-type total clicks / total impressions',
        'Includes this page; does not control for rank.',
    ),

    'CTR Difference vs Same-Type': (
        'Current CTR compared with same-type CTR',
        'CTR − Same-Type CTR',
        'Positive means above same-type aggregate; not rank-adjusted.',
    ),

    'Same-Type Rank-Matched Peer CTR': (
        'CTR of other same-type pages with similar rank',
        'Peer total clicks / total impressions; rank within ±2 positions',
        'Excludes target page; blank if too few peers.',
    ),

    'CTR Difference vs Site': (
        'Current CTR compared with overall site CTR',
        'CTR − site CTR',
        'Site CTR is based on all analyzed pages; not rank-adjusted.',
    ),

    'Site Rank-Matched Peer CTR': (
        'CTR of other site pages with similar rank',
        'Peer total clicks / total impressions; rank within ±2 positions',
        'All page types; excludes target; blank if too few peers.',
    ),

    'Expected CTR (Historical Peers)': (
        'Model-estimated CTR from other pages',
        'Historical peer CTR weighted by rank similarity and impressions',
        'Does not use target page history; not a forecast.',
    ),

    'CTR Difference vs Expected': (
        'Current CTR compared with model expectation',
        'CTR − Expected CTR (Historical Peers)',
        'Positive means above model estimate; not proof of cause.',
    ),

    'Reference Model': (
        'Historical peer reference used',
        'Same-type, general, or insufficient',
        'Insufficient means no supported Expected CTR.',
    ),

    'ML Expected CTR': (
        'CTR estimated by the Random Forest regression model',
        'Sum of estimated weekly clicks divided by covered impressions',
        'Uses complete calendar weeks within the evaluation period. '
        'A complementary diagnostic estimate, not a target CTR '
        'or future forecast.',
    ),

    'ML Actual CTR': (
        'Observed CTR within the ML evaluation scope',
        'Covered actual clicks / covered impressions',
        'Uses exactly the same observations as ML Expected CTR. '
        'May differ from full-period CTR.',
    ),

    'CTR Difference vs ML': (
        'Observed CTR compared with the ML estimate',
        'ML Actual CTR − ML Expected CTR',
        'Positive means above the ML estimate; negative means below. '
        'Expressed in percentage points; not proof of achievable uplift.',
    ),

    'ML Impression Coverage': (
        'Share of evaluation impressions covered by ML',
        'Covered impressions / total evaluation impressions',
        'Partial coverage occurs when the evaluation period includes '
        'incomplete calendar weeks. Zero means no ML estimate is available.',
    ),
}


# Build shared analytical context for the workbook.
def analysis_context(report, evaluation_days):

    end = report.attrs.get('evaluation_end')
    start = report.attrs.get('evaluation_start')
    site_ctr = report.attrs.get('site_ctr')

    return [
        ('Evaluation Start', start),

        ('Evaluation End', end),

        ('Evaluation Days', int(evaluation_days)),

        ('Historical Window Length (days)', int(evaluation_days)),

        (
            'Historical Window Method',
            'Nonoverlapping, anchored backward from evaluation start',
        ),

        (
            'Historical Minimum Impressions',
            report.attrs.get('min_historical_impressions'),
        ),

        (
            'Rank Similarity Tolerance',
            '±2 positions (configured analytical rule)',
        ),

        (
            'Minimum Rank-Matched Peer Pages',
            report.attrs.get('min_peer_count'),
        ),

        ('Site CTR', site_ctr),

        ('ML Model', 'Random Forest Regressor'),

        (
            'ML Training Scope',
            'Complete historical weeks before evaluation start',
        ),

        (
            'ML Evaluation Scope',
            'Complete Monday-to-Sunday weeks within evaluation period',
        ),

        (
            'ML Estimation Method',
            'Weekly CTR estimation using historical features '
            'and observed search conditions',
        ),
    ]


# Build glossary sections and validate column documentation.
def glossary_sections(report=None, evaluation_days=30):

    missing = set(FIELDS) - set(GLOSSARY)

    if missing:
        raise ValueError(
            f'Missing glossary definitions: {sorted(missing)}'
        )

    context = (
        analysis_context(report, evaluation_days)
        if report is not None
        else []
    )

    return [
        ('Analysis Overview', context),

        (
            'Column Dictionary',
            [(field, *GLOSSARY[field]) for field in FIELDS],
        ),

        ('Reading Notes', [
            (
                'Historical windows',
                'Nonoverlapping periods strictly before evaluation.',
                'Each lasts the same number of days as evaluation.',
                'Missing/low-impression periods are not treated as zero CTR.',
            ),

            (
                'Rank matching',
                'Pages/windows within ±2 average positions.',
                'Position is impression-weighted.',
                'A ±2 threshold is a model rule, not a statistical constant.',
            ),

            (
                'Rate differences',
                'Observed CTR minus the reference CTR.',
                'Stored as numeric proportions; formatted as percentages.',
                'For example, 5% − 2% is displayed as +3%; '
                'this is 3 percentage points, not a 150% relative change.',
            ),

            (
                'Machine learning',
                'Random Forest regression trained on historical weekly data.',
                'Uses historical CTR, impressions, position, page type '
                'and calendar features.',
                'Provides complementary expected CTR estimates, '
                'not guaranteed improvement targets.',
            ),

            (
                'ML comparison',
                'ML Actual CTR and ML Expected CTR use identical observations.',
                'CTR Difference vs ML is calculated only over covered weeks.',
                'Do not compare partial-period ML estimates directly '
                'with full-period CTR.',
            ),

            (
                'ML coverage',
                'Only complete calendar weeks are included.',
                'Coverage measures the share of evaluation impressions '
                'included in ML estimates.',
                'Lower coverage means the ML estimate represents '
                'a smaller share of the evaluation period.',
            ),

            (
                'No data',
                'Empty means insufficient or unavailable evidence.',
                'Do not interpret blank as 0%.',
                'Historical window counts and ML impression coverage '
                'can legitimately be zero.',
            ),
        ]),
    ]