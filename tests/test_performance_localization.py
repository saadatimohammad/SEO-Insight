"""Validate localized CTR performance report content."""

from datetime import date, datetime

import pandas as pd
import pytest
from openpyxl import load_workbook

from src.presentation.localization import Translator

from src.reporting.definitions.ctr_performance import (
    definition,
    FIELDS,
)

from src.reporting.definitions.performance_localization import (
    localized_definition,
    localized_records,
    localized_overview,
    localized_glossary,
)

from src.reporting.exporters.excel import ExcelExporter


LANGUAGES = ["en", "fa", "de"]

EXPECTED_DATES = {
    "en": ("2026-09-01", "2026-09-30"),
    "fa": ("2026/09/01", "2026/09/30"),
    "de": ("01.09.2026", "30.09.2026"),
}

EXPECTED_EXCEL_DATE_FORMATS = {
    "en": "yyyy-mm-dd",
    "fa": "yyyy/mm/dd",
    "de": "dd.mm.yyyy",
}


# Verify localized schemas preserve internal column definitions.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_schema(language):

    translator = Translator(language)

    original = definition()
    localized = localized_definition(translator)

    assert len(localized.columns) == 28
    assert localized.name == translator("sheets.all_pages")

    for source, target in zip(
        original.columns,
        localized.columns,
    ):

        assert source.key == target.key
        assert source.kind == target.kind
        assert source.precision == target.precision
        assert source.width == target.width


# Verify English column titles remain unchanged.
def test_english_column_titles():

    schema = localized_definition(Translator("en"))

    assert tuple(
        column.title for column in schema.columns
    ) == FIELDS


# Verify Persian column titles are translated.
def test_persian_column_titles():

    schema = localized_definition(Translator("fa"))

    assert schema.name == "تمام صفحات"
    assert schema.columns[0].title == "صفحات"


# Verify German column titles are translated.
def test_german_column_titles():

    translator = Translator("de")

    schema = localized_definition(translator)

    assert schema.name == translator("sheets.all_pages")

    assert schema.columns[0].title == translator(
        "columns.pages"
    )

    assert schema.name != "All Pages"
    assert schema.columns[0].title != "Pages"


# Verify translation preserves analytical values and source data.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_records(language):

    display = pd.DataFrame([
        {
            "Pages": "https://example.com/blog/1",
            "Page Type": "article",
            "Reference Model": "same_type",
            "Clicks": 25,
            "Impressions": 1000,
            "CTR": 2.5,
            "Position": 5.8,
            "ML Expected CTR": 4.2,
            "Historical Expected CTR": None,
        }
    ])

    original = display.copy(deep=True)

    translator = Translator(language)

    records = localized_records(display, translator)

    assert len(records) == 1

    record = records[0]

    for field in (
        "Pages",
        "Clicks",
        "Impressions",
        "CTR",
        "Position",
        "ML Expected CTR",
        "Historical Expected CTR",
    ):

        assert record[field] == original.iloc[0][field]

    if language == "en":

        assert record["Page Type"] == "article"
        assert record["Reference Model"] == "same_type"

    else:

        assert record["Page Type"] == translator(
            "page_types.article"
        )

        assert record["Reference Model"] == translator(
            "reference_models.same_type"
        )

    pd.testing.assert_frame_equal(display, original)


# Verify complete glossary translation and numerical context.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_glossary(language):

    report = pd.DataFrame()

    report.attrs["site_ctr"] = 0.032
    report.attrs["min_historical_impressions"] = 10
    report.attrs["min_peer_count"] = 3

    translator = Translator(language)

    sections = dict(
        localized_glossary(report, 30, translator)
    )

    assert len(sections["Analysis Overview"]) == 16
    assert len(sections["Column Dictionary"]) == 28
    assert len(sections["Reading Notes"]) == 12

    overview = dict(sections["Analysis Overview"])

    assert overview[
        translator("performance.overview.site_ctr")
    ] == 0.032

    assert overview[
        translator("performance.overview.evaluation_days")
    ] == 30

    assert overview[
        translator(
            "performance.overview.historical_minimum_impressions"
        )
    ] == 10


# Verify localized text dates in the analytical overview.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_overview_text_dates(language):

    translator = Translator(language)

    rows = [
        ("Evaluation Start", "2026-09-01"),
        ("Evaluation End", "2026-09-30"),
        ("Evaluation Days", 30),
        ("Site CTR", 0.032),
    ]

    original = rows.copy()

    overview = dict(
        localized_overview(rows, translator)
    )

    expected_start, expected_end = EXPECTED_DATES[language]

    assert overview[
        translator("performance.overview.evaluation_start")
    ] == expected_start

    assert overview[
        translator("performance.overview.evaluation_end")
    ] == expected_end

    assert overview[
        translator("performance.overview.evaluation_days")
    ] == 30

    assert overview[
        translator("performance.overview.site_ctr")
    ] == 0.032

    assert rows == original


# Verify native date values remain unchanged before Excel export.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_overview_native_dates(language):

    translator = Translator(language)

    start = date(2026, 9, 1)
    end = datetime(2026, 9, 30, 14, 30)

    rows = [
        ("Evaluation Start", start),
        ("Evaluation End", end),
    ]

    overview = dict(
        localized_overview(rows, translator)
    )

    start_value = overview[
        translator("performance.overview.evaluation_start")
    ]

    end_value = overview[
        translator("performance.overview.evaluation_end")
    ]

    assert start_value == start
    assert end_value == end

    assert type(start_value) is date
    assert type(end_value) is datetime


# Verify missing date messages are translated consistently.
@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize(
    "missing_value",
    [None, "", "Not available", "No data"],
)
def test_localized_overview_missing_dates(
    language,
    missing_value,
):

    translator = Translator(language)

    rows = [
        ("Evaluation Start", missing_value),
        ("Evaluation End", missing_value),
    ]

    overview = dict(
        localized_overview(rows, translator)
    )

    expected = translator("common.not_available")

    assert overview[
        translator("performance.overview.evaluation_start")
    ] == expected

    assert overview[
        translator("performance.overview.evaluation_end")
    ] == expected


# Verify page-level date values survive record localization.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_record_dates(language):

    translator = Translator(language)

    display = pd.DataFrame([
        {
            "Pages": "https://example.com/blog/1",
            "Page Type": "article",
            "Reference Model": "same_type",
            "First Seen Date": date(2025, 6, 1),
            "Last Seen Date": date(2026, 9, 30),
        }
    ])

    original = display.copy(deep=True)

    records = localized_records(display, translator)

    assert len(records) == 1

    record = records[0]

    assert record["First Seen Date"] == date(2025, 6, 1)

    assert record["Last Seen Date"] == date(2026, 9, 30)

    assert type(record["First Seen Date"]) is date
    assert type(record["Last Seen Date"]) is date

    pd.testing.assert_frame_equal(display, original)


# Verify ISO date strings become native dates in every language.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_record_iso_dates(language):

    translator = Translator(language)

    display = pd.DataFrame([
        {
            "Pages": "https://example.com/blog/1",
            "First Seen Date": "2025-06-01",
            "Last Seen Date": "2026-09-30",
            "Clicks": 25,
            "Impressions": 1000,
            "CTR": 2.5,
        }
    ])

    original = display.copy(deep=True)

    records = localized_records(display, translator)

    record = records[0]

    assert record["First Seen Date"] == date(2025, 6, 1)
    assert record["Last Seen Date"] == date(2026, 9, 30)

    assert type(record["First Seen Date"]) is date
    assert type(record["Last Seen Date"]) is date

    assert record["Clicks"] == 25
    assert record["Impressions"] == 1000
    assert record["CTR"] == 2.5

    pd.testing.assert_frame_equal(display, original)


# Verify surrounding whitespace is removed from valid date strings.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_record_date_whitespace(language):

    translator = Translator(language)

    display = pd.DataFrame([
        {
            "First Seen Date": " 2025-06-01 ",
            "Last Seen Date": " 2026-09-30 ",
        }
    ])

    original = display.copy(deep=True)

    record = localized_records(display, translator)[0]

    assert record["First Seen Date"] == date(2025, 6, 1)
    assert record["Last Seen Date"] == date(2026, 9, 30)

    pd.testing.assert_frame_equal(display, original)


# Verify missing page-level dates remain empty.
@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize(
    "missing_value",
    [None, "", "   "],
)
def test_localized_record_missing_dates(
    language,
    missing_value,
):

    translator = Translator(language)

    display = pd.DataFrame([
        {
            "First Seen Date": missing_value,
            "Last Seen Date": missing_value,
        }
    ])

    original = display.copy(deep=True)

    record = localized_records(display, translator)[0]

    assert record["First Seen Date"] is None
    assert record["Last Seen Date"] is None

    pd.testing.assert_frame_equal(display, original)


# Verify invalid date strings are rejected instead of hidden.
@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize(
    "invalid_value",
    [
        "invalid-date",
        "2026-02-30",
        "2026-13-01",
        "30.09.2026",
    ],
)
def test_localized_record_invalid_dates(
    language,
    invalid_value,
):

    translator = Translator(language)

    display = pd.DataFrame([
        {
            "First Seen Date": invalid_value,
            "Last Seen Date": "2026-09-30",
        }
    ])

    original = display.copy(deep=True)

    with pytest.raises(ValueError):

        localized_records(display, translator)

    pd.testing.assert_frame_equal(display, original)


# Verify native Excel dates and language-specific display formats.
@pytest.mark.parametrize("language", LANGUAGES)
def test_localized_record_dates_excel_export(
    language,
    tmp_path,
):

    translator = Translator(language)

    row = dict.fromkeys(FIELDS, None)

    row.update({
        "Pages": "https://example.com/blog/1",
        "Page Type": "article",
        "Reference Model": "same_type",
        "First Seen Date": "2025-06-01",
        "Last Seen Date": "2026-09-30",
        "Clicks": 25,
        "Impressions": 1000,
        "CTR": 2.5,
        "Position": 5.8,
    })

    display = pd.DataFrame([row])

    original = display.copy(deep=True)

    exporter = ExcelExporter(language=language)

    schema = localized_definition(translator)

    records = localized_records(display, translator)

    exporter.table(schema, records)

    output_path = tmp_path / "performance_dates.xlsx"

    exporter.save(output_path)

    workbook = load_workbook(output_path)

    try:

        sheet = workbook[schema.name]

        expected_format = EXPECTED_EXCEL_DATE_FORMATS[
            language
        ]

        for field, expected_date in (
            ("First Seen Date", date(2025, 6, 1)),
            ("Last Seen Date", date(2026, 9, 30)),
        ):

            column_index = FIELDS.index(field) + 1

            cell = sheet.cell(
                row=2,
                column=column_index,
            )

            assert cell.data_type == "d"
            assert cell.is_date
            assert isinstance(cell.value, datetime)
            assert cell.value.date() == expected_date
            assert cell.value.time() == datetime.min.time()
            assert cell.number_format == expected_format

        for field, expected_value in (
            ("Clicks", 25),
            ("Impressions", 1000),
            ("CTR", 2.5),
            ("Position", 5.8),
        ):

            cell = sheet.cell(
                row=2,
                column=FIELDS.index(field) + 1,
            )

            assert cell.data_type == "n"
            assert cell.value == pytest.approx(
                expected_value
            )

    finally:

        workbook.close()

    pd.testing.assert_frame_equal(display, original)