"""Validate language-aware Excel workbook exports."""

from datetime import date, datetime

import pandas as pd
import pytest

from openpyxl import load_workbook

from src.reporting.schemas import Column, Sheet

from src.reporting.exporters.excel import (
    ExcelExporter,
    write_performance_glossary,
)

from src.reporting.definitions.performance_localization import (
    localized_glossary,
)


LANGUAGES = ["en", "fa", "de"]

DATE_FORMATS = {
    "en": "yyyy-mm-dd",
    "fa": "yyyy/mm/dd",
    "de": "dd.mm.yyyy",
}


# Verify worksheet direction and cell alignment after saving.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_direction(tmp_path, language):

    exporter = ExcelExporter(language=language)

    schema = Sheet(
        "Test",
        (
            Column("url", "URL", kind="url"),
            Column("text", "Text"),
            Column("number", "Number", kind="integer"),
            Column("date", "Date"),
        ),
    )

    exporter.table(
        schema,
        [
            {
                "url": "https://example.com/blog/1",
                "text": "Example",
                "number": 1000,
                "date": datetime(2026, 9, 1),
            }
        ],
    )

    path = exporter.save(tmp_path / "direction.xlsx")

    workbook = load_workbook(path)
    sheet = workbook["Test"]

    rtl = language == "fa"
    text_order = 2 if rtl else 1

    assert sheet.sheet_view.rightToLeft == rtl
    assert sheet["A1"].alignment.readingOrder == text_order
    assert sheet["A2"].alignment.readingOrder == 1
    assert sheet["A2"].alignment.horizontal == "left"
    assert sheet["B2"].alignment.readingOrder == text_order
    assert sheet["C2"].alignment.readingOrder == 1
    assert sheet["D2"].alignment.readingOrder == 1

    workbook.close()


# Verify numerical values and formats survive localization.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_numeric_values(tmp_path, language):

    exporter = ExcelExporter(language=language)

    schema = Sheet(
        "Test",
        (
            Column("clicks", "Clicks", kind="integer"),
            Column("ctr", "CTR", kind="percent", precision=1),
            Column("position", "Position", kind="decimal"),
            Column("missing", "Missing", kind="percent"),
        ),
    )

    exporter.table(
        schema,
        [
            {
                "clicks": 1234,
                "ctr": 2.56789,
                "position": 5.87654,
                "missing": None,
            }
        ],
    )

    path = exporter.save(tmp_path / "numbers.xlsx")

    workbook = load_workbook(path)
    sheet = workbook["Test"]

    assert sheet["A2"].value == 1234
    assert sheet["B2"].value == pytest.approx(2.56789)
    assert sheet["C2"].value == pytest.approx(5.87654)
    assert sheet["D2"].value is None

    for address in ("A2", "B2", "C2"):
        assert sheet[address].data_type == "n"

    assert sheet["A2"].number_format == "#,##0"
    assert sheet["B2"].number_format == '0.0"%"'
    assert sheet["C2"].number_format == "0.0"

    workbook.close()


# Verify that page hyperlinks retain their original destination.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_hyperlinks(tmp_path, language):

    exporter = ExcelExporter(language=language)

    url = "https://example.com/blog/123"

    schema = Sheet(
        "Test",
        (
            Column("page", "Page", kind="url"),
        ),
    )

    exporter.table(schema, [{"page": url}])

    path = exporter.save(tmp_path / "links.xlsx")

    workbook = load_workbook(path)
    cell = workbook["Test"]["A2"]

    assert cell.hyperlink is not None
    assert cell.hyperlink.target == url
    assert cell.alignment.readingOrder == 1

    workbook.close()


# Verify localized glossary content and site CTR formatting.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_performance_glossary(tmp_path, language):

    exporter = ExcelExporter(language=language)

    report = pd.DataFrame()
    report.attrs["site_ctr"] = 0.032

    sections = localized_glossary(
        report,
        30,
        exporter.translator,
    )

    write_performance_glossary(exporter, sections)

    path = exporter.save(tmp_path / "glossary.xlsx")

    workbook = load_workbook(path)

    sheet_name = exporter.translate(
        "sheets.methodology_glossary"
    )

    sheet = workbook[sheet_name]

    assert sheet.sheet_view.rightToLeft == (language == "fa")

    assert sheet["A1"].value == exporter.translate(
        "performance.sections.analysis_overview"
    )

    assert sheet["A2"].value == exporter.translate(
        "common.setting"
    )

    site_ctr_label = exporter.translate(
        "performance.overview.site_ctr"
    )

    matching_rows = [
        row
        for row in sheet.iter_rows()
        if row[0].value == site_ctr_label
    ]

    assert len(matching_rows) == 1

    value_cell = matching_rows[0][1]

    assert value_cell.value == pytest.approx(0.032)
    assert value_cell.number_format == "0.00%"
    assert value_cell.alignment.readingOrder == 1
    assert value_cell.data_type == "n"

    workbook.close()


# Verify localized dates retain their original Excel data type.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_date_values(tmp_path, language):

    exporter = ExcelExporter(language=language)

    original_date = date(2026, 9, 1)

    original_datetime = datetime(
        2026, 9, 30, 14, 25, 36
    )

    schema = Sheet(
        "Dates",
        (
            Column("date", "Date"),
            Column("datetime", "Date and Time"),
            Column("missing", "Missing Date"),
        ),
    )

    exporter.table(
        schema,
        [
            {
                "date": original_date,
                "datetime": original_datetime,
                "missing": None,
            }
        ],
    )

    path = exporter.save(tmp_path / "dates.xlsx")

    workbook = load_workbook(path)

    try:

        sheet = workbook["Dates"]

        date_cell = sheet["A2"]
        datetime_cell = sheet["B2"]

        assert date_cell.is_date
        assert datetime_cell.is_date

        assert date_cell.data_type == "d"
        assert datetime_cell.data_type == "d"

        assert date_cell.value == datetime(2026, 9, 1)

        assert datetime_cell.value == original_datetime

        assert date_cell.number_format == DATE_FORMATS[language]

        assert datetime_cell.number_format == (
            DATE_FORMATS[language] + " hh:mm:ss"
        )

        assert date_cell.alignment.readingOrder == 1
        assert datetime_cell.alignment.readingOrder == 1

        assert date_cell.alignment.horizontal == "right"
        assert datetime_cell.alignment.horizontal == "right"

        assert sheet["C2"].value is None

    finally:

        workbook.close()


# Verify date formatting in generic label/value sections.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_section_dates(tmp_path, language):

    exporter = ExcelExporter(language=language)

    exporter.sections(
        "Sections",
        [
            (
                "Period",
                [
                    ("Start", date(2026, 9, 1)),
                    ("End", datetime(2026, 9, 30, 12, 30)),
                    ("Count", 1234),
                ],
            )
        ],
    )

    path = exporter.save(tmp_path / "sections.xlsx")

    workbook = load_workbook(path)

    try:

        sheet = workbook["Sections"]

        assert sheet["B3"].is_date
        assert sheet["B4"].is_date

        assert sheet["B3"].value == datetime(2026, 9, 1)

        assert sheet["B4"].value == datetime(
            2026, 9, 30, 12, 30
        )

        assert sheet["B3"].number_format == DATE_FORMATS[language]

        assert sheet["B4"].number_format == (
            DATE_FORMATS[language] + " hh:mm:ss"
        )

        assert sheet["B5"].value == 1234
        assert sheet["B5"].data_type == "n"
        assert sheet["B5"].number_format == "#,##0"

    finally:

        workbook.close()


# Verify native dates and numbers in the performance glossary.
@pytest.mark.parametrize("language", LANGUAGES)
def test_excel_glossary_date_values(tmp_path, language):

    exporter = ExcelExporter(language=language)

    translate = exporter.translate

    sections = [
        (
            "Analysis Overview",
            [
                (
                    translate("performance.overview.evaluation_start"),
                    date(2026, 9, 1),
                ),
                (
                    translate("performance.overview.evaluation_end"),
                    datetime(2026, 9, 30, 12, 30),
                ),
                (
                    translate("performance.overview.evaluation_days"),
                    30,
                ),
                (
                    translate("performance.overview.site_ctr"),
                    0.032,
                ),
            ],
        )
    ]

    write_performance_glossary(exporter, sections)

    path = exporter.save(tmp_path / "glossary_dates.xlsx")

    workbook = load_workbook(path)

    try:

        sheet = workbook[
            translate("sheets.methodology_glossary")
        ]

        assert sheet["B3"].is_date
        assert sheet["B4"].is_date

        assert sheet["B3"].value == datetime(2026, 9, 1)

        assert sheet["B4"].value == datetime(
            2026, 9, 30, 12, 30
        )

        assert sheet["B3"].number_format == DATE_FORMATS[language]

        assert sheet["B4"].number_format == (
            DATE_FORMATS[language] + " hh:mm:ss"
        )

        assert sheet["B3"].alignment.readingOrder == 1
        assert sheet["B4"].alignment.readingOrder == 1

        assert sheet["B5"].value == 30
        assert sheet["B5"].number_format == "#,##0"

        assert sheet["B6"].value == pytest.approx(0.032)
        assert sheet["B6"].number_format == "0.00%"

    finally:

        workbook.close()