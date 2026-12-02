import pytest

from openpyxl import Workbook

from src.reporting.schemas import Column
from src.reporting.styles import style_sheet, style_data_cell


# Create a formatted worksheet and return its calculated column width.
def get_column_width(column, values, options=None):

    workbook = Workbook()
    sheet = workbook.active
    options = options or {}

    try:
        sheet.append([column.title])

        for value in values:
            sheet.append([value])
            style_data_cell(
                sheet.cell(sheet.max_row, 1),
                column,
                options,
            )

        style_sheet(sheet, (column,), options)

        return sheet.column_dimensions['A'].width

    finally:
        workbook.close()


# Verify that percentage width uses displayed precision.
def test_percentage_display_width():

    column = Column(
        'ctr',
        'CTR',
        kind='percent',
        precision=1,
    )

    width = get_column_width(
        column,
        [5.012345678912],
    )

    assert width == 6


# Verify that decimal width ignores hidden decimal places.
def test_decimal_display_width():

    column = Column(
        'value',
        'Value',
        kind='decimal',
        precision=1,
    )

    width = get_column_width(
        column,
        [12345.123456789],
    )

    assert width == 9


# Verify that integer width includes thousands separators.
def test_integer_display_width():

    column = Column(
        'clicks',
        'Clicks',
        kind='integer',
    )

    width = get_column_width(
        column,
        [123456789],
    )

    assert width == 13


# Verify that the column title is included in width calculation.
def test_header_width():

    column = Column(
        'ctr',
        'Expected CTR',
        kind='percent',
    )

    width = get_column_width(column, [1.5])

    assert width == 14


# Verify that the configured minimum width is respected.
def test_minimum_width():

    column = Column('x', 'X')

    width = get_column_width(
        column,
        ['A'],
        {'min_width': 5},
    )

    assert width == 5


# Verify that the configured maximum width is respected.
def test_maximum_width():

    column = Column('text', 'Text')

    width = get_column_width(
        column,
        ['A' * 150],
        {'max_width': 70},
    )

    assert width == 70


# Verify that URL columns use dynamic width.
def test_dynamic_url_width():

    column = Column('pages', 'Pages', kind='url')

    width = get_column_width(
        column,
        ['/blog/example'],
        {'url_width': 68},
    )

    assert width == 15


# Verify that URL columns respect their maximum width.
def test_url_maximum_width():

    column = Column('pages', 'Pages', kind='url')

    width = get_column_width(
        column,
        ['/blog/' + 'a' * 100],
        {'url_width': 68},
    )

    assert width == 68


# Verify that explicit column width overrides dynamic sizing.
def test_explicit_column_width():

    column = Column(
        'text',
        'Text',
        width=25,
    )

    width = get_column_width(
        column,
        ['A' * 100],
    )

    assert width == 25


# Verify that configured padding affects calculated width.
@pytest.mark.parametrize('padding', [1, 2, 4])
def test_configurable_padding(padding):

    column = Column('text', 'Text')

    width = get_column_width(
        column,
        ['Example'],
        {'width_padding': padding},
    )

    assert width == 7 + padding


# Verify that an empty report still receives a valid width.
def test_empty_report_width():

    column = Column('ctr', 'CTR', kind='percent')

    width = get_column_width(column, [])

    assert width == 5


# Verify that multiline text uses its longest individual line.
def test_multiline_content_width():

    column = Column('text', 'Text')

    width = get_column_width(
        column,
        ['Short\nLonger line'],
    )

    assert width == 13