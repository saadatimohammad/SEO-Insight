"""Generic Excel exporter; no CTR-specific fields or calculations belong here."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from src.reporting.styles import style_sheet, style_data_cell


class ExcelExporter:
    def __init__(self, options=None):
        self.options = options or {}
        self.workbook = Workbook()
        self.workbook.remove(self.workbook.active)

    def table(self, definition, rows):
        sheet = self.workbook.create_sheet(definition.name)
        sheet.append([column.title for column in definition.columns])
        for record in rows:
            sheet.append([record.get(column.key) for column in definition.columns])
            for column, cell in zip(definition.columns, sheet[sheet.max_row]):
                style_data_cell(cell, column, self.options)
        style_sheet(sheet, definition.columns, self.options)
        return sheet

    def sections(self, name, sections, *, header=True, section_headings=True, blank_rows=0):
        """Write plain label/value sections, with optional headings and separation."""
        sheet = self.workbook.create_sheet(name)
        if header:
            sheet.append(['Metric', 'Value'])
        for section_index, (heading, rows) in enumerate(sections):
            if section_index:
                for _ in range(blank_rows):
                    sheet.append([None, None])
            if section_headings:
                sheet.append([heading, None])
                sheet.cell(sheet.max_row, 1).font = Font(bold=True)
            for label, value in rows:
                sheet.append([label, value])
                if isinstance(value, int):
                    sheet.cell(sheet.max_row, 2).number_format = '#,##0'
                sheet.cell(sheet.max_row, 2).alignment = Alignment(vertical='top', wrap_text=True)
                if isinstance(value, str) and len(value) > 85:
                    sheet.row_dimensions[sheet.max_row].height = min(90, 15 * (1 + len(value) // 85))
        from src.reporting.schemas import Column
        style_sheet(sheet, (Column('metric', 'Metric'), Column('value', 'Value')), self.options)
        if not header:
            # First row is actual content, not a table header.
            for cell in sheet[1]:
                cell.font = Font(bold=bool(section_headings))
        return sheet

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.workbook.save(path)
        return path


def write_performance_glossary(exporter, sections):
    """A concise overview followed by a four-column dictionary."""
    sheet = exporter.workbook.create_sheet('Methodology & Glossary')
    for section_index, (heading, rows) in enumerate(sections):
        if section_index:
            sheet.append([None] * 4)
            sheet.append([None] * 4)
        sheet.append([heading])
        sheet.cell(sheet.max_row, 1).font = Font(bold=True, size=12)
        if heading == 'Column Dictionary':
            sheet.append(['Column', 'Meaning', 'Calculation', 'Interpretation'])
            for cell in sheet[sheet.max_row]:
                cell.font = Font(bold=True)
        elif heading == 'Analysis Overview':
            sheet.append(['Setting', 'Value'])
            for cell in sheet[sheet.max_row][:2]:
                cell.font = Font(bold=True)
        else:
            sheet.append(['Topic', 'Meaning', 'Calculation', 'Interpretation'])
            for cell in sheet[sheet.max_row]:
                cell.font = Font(bold=True)
        for row in rows:
            sheet.append(list(row))
            for cell in sheet[sheet.max_row]:
                cell.alignment = Alignment(vertical='top', wrap_text=True)
            if heading == 'Analysis Overview' and row[0] == 'Site CTR' and isinstance(row[1], (int, float)):
                sheet.cell(sheet.max_row, 2).number_format = '0.00%'
    for key, width in {'A': 39, 'B': 54, 'C': 65, 'D': 75}.items():
        sheet.column_dimensions[key].width = width
    return sheet
