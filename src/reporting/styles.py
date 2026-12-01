"""Shared Excel appearance; change this module for all Excel reports."""

from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from src.reporting.formatters import readable_url


# Apply shared worksheet layout and column widths.
def style_sheet(sheet, columns, options):
    sheet.sheet_view.rightToLeft = False
    sheet.freeze_panes = None
    sheet.row_dimensions[1].height = 27

    for cell in sheet[1]:
        cell.fill = PatternFill(fill_type=None)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(vertical='center')

    for index, column in enumerate(columns, 1):
        if column.kind == 'url':
            width = column.width or options.get('url_width', 68)
        else:
            content_lengths = [len(str(column.title))]

            for cells in sheet.iter_cols(
                min_col=index,
                max_col=index,
                min_row=2,
            ):
                for cell in cells:
                    if cell.value is not None:
                        content_lengths.append(len(str(cell.value)))

            width = min(
                options.get('max_width', 70),
                max(
                    options.get('min_width', 10),
                    max(content_lengths) + 2,
                ),
            )

            if column.width is not None:
                width = column.width

        sheet.column_dimensions[get_column_letter(index)].width = width


# Build a numeric display format with the requested precision.
def decimal_format(precision):
    return '0' if precision == 0 else '0.' + '0' * precision


# Apply formatting without modifying numeric source values.
def style_data_cell(cell, column, options):
    cell.alignment = Alignment(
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

    if (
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