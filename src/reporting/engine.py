"""One entry point for Excel reporting; future exporters can use the same data contracts."""
from src.reporting.exporters.excel import ExcelExporter


def excel_report(options=None):
    return ExcelExporter(options)
