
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
    'Historical Expected CTR',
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
    'Position',
    'Impressions',
    'Clicks',
    'CTR',
    'Expected CTR (Historical Peers)',
    'Historical Expected CTR',
    'ML Expected CTR',
    'Page Type',
    'First Seen Date',
    'Last Seen Date',
    'Historical Minimum CTR',
    'Historical Median CTR',
    'Historical Maximum CTR',
    'Best Rank-Comparable Historical CTR',
    'Valid Historical Windows',
    'Rank-Comparable Windows',
    'Same-Type CTR',
    'CTR Difference vs Same-Type',
    'Same-Type Rank-Matched Peer CTR',
    'Site Rank-Matched Peer CTR',
    'CTR Difference vs Site',
    'Reference Model',
    'CTR Difference vs Expected',
    'ML Actual CTR',
    'CTR Difference vs ML',
    'ML Impression Coverage',
    'CTR Difference vs Historical Median',
)


# Define all performance report columns and formatting types.
def definition():

    return Sheet(
        'All Pages',
        tuple(
            Column(
                key=k,
                title=k,
                precision=1 if k in PERCENT else None,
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
        'Statistical CTR estimate from other pages',
        'Historical peer CTR weighted by rank similarity and impressions',
        'Excludes the target page from its peer reference; '
        'not a future forecast.',
    ),

    'CTR Difference vs Expected': (
        'Current CTR compared with statistical expectation',
        'CTR − Expected CTR (Historical Peers)',
        'Positive means above the statistical estimate; not proof of cause.',
    ),

    'Reference Model': (
        'Historical peer reference used',
        'Same-type, general, or insufficient',
        'Insufficient means no supported statistical Expected CTR.',
    ),

    'Historical Expected CTR': (
        'CTR estimated using rolling historical performance',
        'Daily impression-weighted CTR from the preceding 84 calendar '
        'days, aggregated using evaluation-period impressions',
        'Falls back to the historical page-type CTR and then the overall '
        'historical CTR when page-level history is unavailable. '
        'Fallback references use pre-evaluation data. '
        'This estimate is not a historical median, a guaranteed '
        'improvement target or a future forecast.',
    ),

    'ML Expected CTR': (
        'CTR estimated by the HistGradientBoostingRegressor model',
        'Sum of estimated daily clicks divided by covered impressions',
        'Uses available daily observations within the evaluation period '
        'and historical features calculated without current or future '
        'observations. A diagnostic estimate, not a guaranteed '
        'improvement target or future forecast.',
    ),

    'ML Actual CTR': (
        'Observed CTR within the ML evaluation scope',
        'Covered actual clicks / covered impressions',
        'Uses exactly the same observations as ML Expected CTR. '
        'May differ from full-period CTR if coverage is incomplete.',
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
        'Full coverage means all evaluation-period impressions '
        'are represented in the ML estimate. Partial coverage means '
        'some impressions are not represented. '
        'Zero means no impressions are covered.',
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

        (
            'Historical Estimation Window',
            'Preceding 84 calendar days for each evaluation observation',
        ),

        (
            'Historical Estimation Fallback',
            'Pre-evaluation page-type CTR, then overall historical CTR',
        ),

        (
            'ML Model',
            'HistGradientBoostingRegressor',
        ),

        (
            'ML Training Scope',
            'Eligible daily historical observations before evaluation start',
        ),

        (
            'ML Evaluation Scope',
            'Available daily observations within the evaluation period',
        ),

        (
            'ML Estimation Method',
            'Daily CTR estimation using historical features '
            'and observed search conditions, aggregated by impressions',
        ),

        (
            'ML Historical Feature Windows',
            '28, 84, 182 and 364 calendar days',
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
                'Historical CTR estimation',
                'Rolling CTR over the preceding 84 calendar days.',
                'Calculated separately for each evaluation day and '
                'aggregated using covered impressions.',
                'Different from the nonoverlapping historical windows '
                'used for minimum, median and maximum CTR.',
            ),

            (
                'Historical fallback',
                'Used when the page has no usable rolling historical CTR.',
                'Uses pre-evaluation page-type CTR, then overall CTR.',
                'Fallback estimates do not represent the page\'s own history.',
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
                'For example, 5% − 2% is displayed as 3.0%; '
                'this is 3 percentage points, not a 150% relative change.',
            ),

            (
                'Display precision',
                'CTR values and rate differences are displayed '
                'with one decimal place.',
                'Display formatting does not reduce the precision '
                'of underlying calculations.',
                'Small nonzero rates or differences may appear as 0.0%.',
            ),

            (
                'Machine learning',
                'HistGradientBoostingRegressor trained on daily '
                'historical observations.',
                'Uses current impressions, position, page type, calendar '
                'features and rolling historical features covering '
                '28, 84, 182 and 364 calendar days.',
                'Provides complementary expected CTR estimates, '
                'not guaranteed improvement targets.',
            ),

            (
                'ML comparison',
                'ML Actual CTR and ML Expected CTR use identical observations.',
                'CTR Difference vs ML is calculated only over '
                'covered daily observations.',
                'Do not compare partial-period ML estimates directly '
                'with full-period CTR.',
            ),

            (
                'ML coverage',
                'Daily observations within the evaluation period are used.',
                'Coverage measures the share of evaluation impressions '
                'included in ML estimates.',
                'Lower coverage means the ML estimate represents '
                'a smaller share of the evaluation period.',
            ),

            (
                'Estimation methods',
                'Statistical, Historical and Machine Learning estimates '
                'are displayed independently.',
                'Each method provides a different reference for CTR '
                'under observed search conditions.',
                'The estimates do not establish causal effects or '
                'guaranteed achievable improvements.',
            ),

            (
                'Performance report scope',
                'Includes all analyzed pages with positive impressions.',
                'The absolute and relative minimum potential clicks '
                'thresholds and the minimum CTR improvement threshold '
                'are not applied to this report.',
                'Opportunity eligibility and prioritization are handled '
                'separately in the CTR Opportunities report.',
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
