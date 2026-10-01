"""All CTR report-specific sheet/column definitions live here."""
from src.reporting.schemas import Column, Sheet


def columns(*items):
    kinds = {
        'Pages': 'url', 'Clicks': 'integer', 'Impressions': 'integer',
        'CTR': 'percent', 'Position': 'decimal', 'Expected CTR': 'percent',
        'Potential Extra Clicks': 'integer', 'Cumulative Opportunity Coverage': 'percent', 'SEO Benchmark CTR': 'percent',
        'Historical Minimum CTR': 'percent', 'Historical Peak CTR': 'percent',
        'Best Historical CTR Performance': 'percent',
    }
    return tuple(Column(key=name, title=name, kind=kinds.get(name, 'text')) for name in items)


ACTION_FIELDS = ('Pages', 'Expected CTR', 'Potential Extra Clicks', 'Cumulative Opportunity Coverage', 'Clicks', 'Impressions', 'CTR', 'Position')
DEVICE_FIELDS = ACTION_FIELDS


def table_definition(name, fields):
    return Sheet(name, columns(*fields))


SISTRIX_DESCRIPTION = ('External mobile organic CTR reference from SISTRIX (2020); '
                      'context only, not used for Expected CTR or eligibility.')
