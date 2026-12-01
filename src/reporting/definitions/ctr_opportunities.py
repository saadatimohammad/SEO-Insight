
"""All CTR report-specific sheet/column definitions live here."""

from src.reporting.schemas import Column, Sheet


CTR_FIELDS = {
    'CTR',
    'Expected CTR',
    'ML Expected CTR',
    'ML Actual CTR',
    'SEO Benchmark CTR',
    'Historical Minimum CTR',
    'Historical Peak CTR',
    'Best Historical CTR Performance',
}


# Define report columns and their formatting types.
def columns(*items):

    kinds = {
        'Pages': 'url',
        'Clicks': 'integer',
        'Impressions': 'integer',
        'CTR': 'percent',
        'Position': 'decimal',
        'Expected CTR': 'percent',
        'Estimation Method': 'text',
        'ML Expected CTR': 'percent',
        'ML Actual CTR': 'percent',
        'ML Impression Coverage': 'percent',
        'Potential Extra Clicks': 'integer',
        'Cumulative Coverage': 'percent',
        'Cumulative Opportunity Coverage': 'percent',
        'SEO Benchmark CTR': 'percent',
        'Historical Minimum CTR': 'percent',
        'Historical Peak CTR': 'percent',
        'Best Historical CTR Performance': 'percent',
    }

    return tuple(
        Column(
            key=name,
            title=name,
            kind=kinds.get(name, 'text'),
            precision=3 if name in CTR_FIELDS else None,
        )
        for name in items
    )


ACTION_FIELDS = (
    'Pages',
    'Expected CTR',
    'Estimation Method',
    'Potential Extra Clicks',
    'Cumulative Coverage',
    'Clicks',
    'Impressions',
    'CTR',
    'Position',
)


DEVICE_FIELDS = (
    'Pages',
    'Expected CTR',
    'Potential Extra Clicks',
    'Cumulative Coverage',
    'Clicks',
    'Impressions',
    'CTR',
    'Position',
)


# Build a sheet definition from the requested fields.
def table_definition(name, fields):

    return Sheet(
        name,
        columns(*fields),
    )


SISTRIX_DESCRIPTION = (
    'External mobile organic CTR reference from SISTRIX (2020); '
    'context only, not used for Expected CTR or eligibility.'
)
