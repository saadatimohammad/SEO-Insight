"""Shared Excel appearance; change this module for all Excel reports."""

from datetime import date, datetime

from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.reporting.formatters import readable_url


# Return the approximate displayed Excel value without changing the source value.
def get_display_text(cell, column, options=None):

    options = options or {}

    value = cell.value

    if value is None:
        return ''

    precision = (
        column.precision
        if column.precision is not None
        else 1
    )

    if isinstance(value, bool):
        return str(value).upper()

    if isinstance(value, (int, float)):

        if column.kind == 'percent':
            return f'{value:.{precision}f}%'

        if column.kind == 'integer':
            return f'{value:,.0f}'

        if column.kind == 'decimal':
            return f'{value:.{precision}f}'

        if cell.number_format == '#,##0':
            return f'{value:,.0f}'

    date_format = options.get(
        'date_format',
        '%Y-%m-%d',
    )

    if isinstance(value, datetime):
        return value.strftime(
            date_format + ' %H:%M:%S'
        )

    if isinstance(value, date):
        return value.strftime(date_format)

    return str(value)


# Calculate the longest visible line of a displayed value.
def get_display_length(text):

    return max(
        (len(line) for line in text.splitlines()),
        default=0,
    )


# Calculate column width using displayed values and configured limits.
def calculate_column_width(sheet, column, index, options):

    if column.width is not None:
        return column.width

    min_width = options.get('min_width', 5)
    max_width = options.get('max_width', 70)
    padding = options.get('width_padding', 2)

    if column.kind == 'url':
        max_width = min(
            max_width,
            options.get('url_width', 68),
        )

    content_width = get_display_length(str(column.title))

    for cells in sheet.iter_cols(
        min_col=index,
        max_col=index,
        min_row=2,
    ):

        for cell in cells:

            display_text = get_display_text(
                cell,
                column,
                options,
            )

            content_width = max(
                content_width,
                get_display_length(display_text),
            )

    return min(
        max_width,
        max(
            min_width,
            content_width + padding,
        ),
    )


# Apply the configured worksheet reading direction.
def apply_sheet_direction(sheet, options):

    sheet.sheet_view.rightToLeft = options.get(
        'right_to_left',
        False,
    )


# Create language-aware alignment while preserving URL and numeric direction.
def get_cell_alignment(
    options,
    *,
    kind='text',
    vertical='top',
    wrap_text=False,
):

    right_to_left = options.get('right_to_left', False)

    if kind == 'url':

        horizontal = 'left'
        reading_order = 1

    elif kind in (
        'integer',
        'decimal',
        'percent',
        'date',
        'datetime',
    ):

        horizontal = 'right'
        reading_order = 1

    else:

        horizontal = 'right' if right_to_left else 'left'
        reading_order = 2 if right_to_left else 1

    return Alignment(
        horizontal=horizontal,
        vertical=vertical,
        wrap_text=wrap_text,
        readingOrder=reading_order,
    )


# Apply shared worksheet layout and dynamic column widths.
def style_sheet(sheet, columns, options):

    apply_sheet_direction(sheet, options)

    sheet.freeze_panes = None
    sheet.row_dimensions[1].height = 27

    for cell in sheet[1]:

        cell.fill = PatternFill(fill_type=None)
        cell.font = Font(bold=True)

        cell.alignment = get_cell_alignment(
            options,
            vertical='center',
        )

    for index, column in enumerate(columns, 1):

        width = calculate_column_width(
            sheet,
            column,
            index,
            options,
        )

        sheet.column_dimensions[
            get_column_letter(index)
        ].width = width


# Build a numeric display format with the requested precision.
def decimal_format(precision):

    return '0' if precision == 0 else '0.' + '0' * precision


# Apply formatting without modifying numeric or date source values.
def style_data_cell(cell, column, options):

    kind = column.kind

    if isinstance(cell.value, datetime):

        kind = 'datetime'

    elif isinstance(cell.value, date):

        kind = 'date'

    elif isinstance(cell.value, (int, float)) and not isinstance(
        cell.value, bool
    ):

        if kind == 'text':
            kind = 'decimal'

    cell.alignment = get_cell_alignment(
        options,
        kind=kind,
        vertical='top',
        wrap_text=(
            column.kind == 'text'
            and len(str(cell.value or '')) > 100
        ),
    )

    precision = (
        column.precision
        if column.precision is not None
        else 1
    )

    if isinstance(cell.value, datetime):

        cell.number_format = (
            options.get(
                'excel_date_format',
                'yyyy-mm-dd',
            )
            + ' hh:mm:ss'
        )

    elif isinstance(cell.value, date):

        cell.number_format = options.get(
            'excel_date_format',
            'yyyy-mm-dd',
        )

    elif (
        column.kind == 'url'
        and isinstance(cell.value, str)
        and cell.value.startswith(('https://', 'http://'))
    ):

        destination = cell.value
        cell.hyperlink = destination
        cell.value = readable_url(destination)

        cell.font = Font(
            color=options.get('hyperlink_color', '0563C1'),
            underline='single',
        )

    elif (
        column.kind == 'percent'
        and isinstance(cell.value, (int, float))
    ):

        cell.number_format = decimal_format(precision) + '"%"'

    elif column.kind == 'integer':

        cell.number_format = '#,##0'

    elif column.kind == 'decimal':

        cell.number_format = decimal_format(precision)