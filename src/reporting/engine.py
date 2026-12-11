"""Shared reporting engine."""

from src.reporting.exporters.excel import ExcelExporter


# Create an Excel exporter with the selected report language.
def excel_report(options=None, *, language='en'):

    return ExcelExporter(
        options,
        language=language,
    )