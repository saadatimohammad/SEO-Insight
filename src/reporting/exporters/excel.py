"""Generic Excel exporter with language-aware presentation."""

from copy import copy
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from src.presentation.localization import Translator
from src.reporting.schemas import Column
from src.reporting.styles import (
    apply_sheet_direction,
    get_cell_alignment,
    style_sheet,
    style_data_cell,
)


class ExcelExporter:

    # Initialize the workbook and language-specific presentation options.
    def __init__(self, options=None, *, language='en'):

        self.translator = Translator(language)

        self.options = dict(options or {})

        self.options['language'] = self.translator.language

        self.options['right_to_left'] = (
            self.translator.right_to_left
        )

        self.options['date_format'] = (
            self.translator.date_format
        )

        self.options['excel_date_format'] = (
            self.translator.excel_date_format
        )

        self.workbook = Workbook()
        self.workbook.remove(self.workbook.active)

    # Retrieve a translated presentation string.
    def translate(self, key, **values):

        return self.translator(key, **values)

    # Create a worksheet with the selected reading direction.
    def create_sheet(self, name):

        sheet = self.workbook.create_sheet(name)

        apply_sheet_direction(sheet, self.options)

        return sheet

    # Write a table using its supplied schema and records.
    def table(self, definition, rows):

        sheet = self.create_sheet(definition.name)

        sheet.append([
            column.title
            for column in definition.columns
        ])

        for record in rows:

            sheet.append([
                record.get(column.key)
                for column in definition.columns
            ])

            for column, cell in zip(
                definition.columns,
                sheet[sheet.max_row],
            ):
                style_data_cell(
                    cell,
                    column,
                    self.options,
                )

        style_sheet(
            sheet,
            definition.columns,
            self.options,
        )

        return sheet

    # Write label/value sections with optional headings and separation.
    def sections(
        self,
        name,
        sections,
        *,
        header=True,
        section_headings=True,
        blank_rows=0,
    ):

        sheet = self.create_sheet(name)

        metric_title = self.translate('common.metric')
        value_title = self.translate('common.value')

        if header:
            sheet.append([metric_title, value_title])

        for section_index, (heading, rows) in enumerate(sections):

            if section_index:

                for _ in range(blank_rows):
                    sheet.append([None, None])

            if section_headings:

                sheet.append([heading, None])

                cell = sheet.cell(sheet.max_row, 1)
                cell.font = Font(bold=True)

                cell.alignment = get_cell_alignment(
                    self.options,
                )

            for label, value in rows:

                sheet.append([label, value])

                label_cell = sheet.cell(sheet.max_row, 1)
                value_cell = sheet.cell(sheet.max_row, 2)

                label_cell.alignment = get_cell_alignment(
                    self.options,
                )

                style_data_cell(
                    value_cell,
                    Column('value', value_title),
                    self.options,
                )

                if isinstance(value, int) and not isinstance(
                    value, bool
                ):
                    value_cell.number_format = '#,##0'

                alignment = copy(value_cell.alignment)
                alignment.wrap_text = True
                value_cell.alignment = alignment

                if isinstance(value, str) and len(value) > 85:

                    sheet.row_dimensions[sheet.max_row].height = min(
                        90,
                        15 * (1 + len(value) // 85),
                    )

        style_sheet(
            sheet,
            (
                Column('metric', metric_title),
                Column('value', value_title),
            ),
            self.options,
        )

        if not header:

            for cell in sheet[1]:
                cell.font = Font(bold=bool(section_headings))

        return sheet

    # Save the workbook to the requested output path.
    def save(self, path):

        path = Path(path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.workbook.save(path)

        return path


# Write the performance overview and glossary with localized headers.
def write_performance_glossary(exporter, sections):

    translate = exporter.translate

    sheet = exporter.create_sheet(
        translate('sheets.methodology_glossary')
    )

    section_keys = {
        'Analysis Overview': 'analysis_overview',
        'Column Dictionary': 'column_dictionary',
        'Reading Notes': 'reading_notes',
    }

    for section_index, (heading, rows) in enumerate(sections):

        section_key = section_keys.get(heading, heading)

        if section_index:

            sheet.append([None] * 4)
            sheet.append([None] * 4)

        translated_heading = translate(
            f'performance.sections.{section_key}'
        )

        sheet.append([translated_heading])

        heading_cell = sheet.cell(sheet.max_row, 1)

        heading_cell.font = Font(
            bold=True,
            size=12,
        )

        heading_cell.alignment = get_cell_alignment(
            exporter.options,
        )

        if section_key == 'column_dictionary':

            headers = [
                'column',
                'meaning',
                'calculation',
                'interpretation',
            ]

        elif section_key == 'analysis_overview':

            headers = [
                'setting',
                'value',
            ]

        else:

            headers = [
                'topic',
                'meaning',
                'calculation',
                'interpretation',
            ]

        sheet.append([
            translate(f'common.{key}')
            for key in headers
        ])

        for cell in sheet[sheet.max_row][:len(headers)]:

            cell.font = Font(bold=True)

            cell.alignment = get_cell_alignment(
                exporter.options,
                vertical='center',
            )

        for row in rows:

            sheet.append(list(row))

            for cell in sheet[sheet.max_row]:

                kind = 'text'

                if isinstance(cell.value, bool):

                    kind = 'text'

                elif isinstance(cell.value, datetime):

                    kind = 'datetime'

                    cell.number_format = (
                        exporter.options['excel_date_format']
                        + ' hh:mm:ss'
                    )

                elif isinstance(cell.value, date):

                    kind = 'date'

                    cell.number_format = (
                        exporter.options['excel_date_format']
                    )

                elif isinstance(cell.value, int):

                    kind = 'integer'
                    cell.number_format = '#,##0'

                elif isinstance(cell.value, float):

                    kind = 'decimal'

                cell.alignment = get_cell_alignment(
                    exporter.options,
                    kind=kind,
                    vertical='top',
                    wrap_text=True,
                )

            if (
                section_key == 'analysis_overview'
                and row[0] in (
                    'Site CTR',
                    translate('performance.overview.site_ctr'),
                )
                and isinstance(row[1], (int, float))
            ):

                sheet.cell(
                    sheet.max_row,
                    2,
                ).number_format = '0.00%'

    for key, width in {
        'A': 39,
        'B': 54,
        'C': 65,
        'D': 75,
    }.items():

        sheet.column_dimensions[key].width = width

    return sheet