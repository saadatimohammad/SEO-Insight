"""Validate localized CTR opportunities workbooks."""

import pandas as pd
import pytest

from openpyxl import load_workbook

from src.presentation.localization import Translator

from src.analysis.seo_opportunities.ctr.prioritization import (
    select_opportunities,
    build_summary,
)

from src.analysis.seo_opportunities.ctr.reporting import (
    write_ctr_workbook,
)


LANGUAGES = ["en", "fa", "de"]

EXPECTED_DATES = {
    "en": (
        "2026-09-01",
        "2026-09-30",
        "2025-06-01",
        "2026-08-31",
    ),
    "fa": (
        "2026/09/01",
        "2026/09/30",
        "2025/06/01",
        "2026/08/31",
    ),
    "de": (
        "01.09.2026",
        "30.09.2026",
        "01.06.2025",
        "31.08.2026",
    ),
}


# Create shared analytical data for localized workbook tests.
@pytest.fixture
def opportunity_data():

    rows = []

    for name, potential, kind in [
        ("a", 60, "article"),
        ("b", 20, "product"),
        ("c", 15, "category"),
        ("d", 5, "other"),
    ]:

        rows.append(dict(
            landing_page=f"https://example.com/{name}",
            potential_clicks=potential,
            opportunity_status="primary",
            evidence_of_gap=True,
            clicks=10,
            impressions=1000,
            avg_position=5,
            CTR=.01,
            expected_ctr=.01 + potential / 1000,
            page_type=kind,
            reference_model="general",
            evaluation_start="2026-09-01",
            evaluation_end="2026-09-30",
            training_pages=10,
            historical_start="2025-06-01",
            historical_end="2026-08-31",
        ))

    analysis = pd.DataFrame(rows)

    eligible, selected = select_opportunities(
        analysis,
        .8,
    )

    summary = build_summary(
        analysis,
        eligible,
        selected,
        None,
        30,
    )

    return analysis, selected, summary


# Verify localized sheet names and reading direction.
@pytest.mark.parametrize("language", LANGUAGES)
def test_opportunity_workbook_direction(
    tmp_path,
    opportunity_data,
    language,
):

    analysis, selected, summary = opportunity_data

    translator = Translator(language)

    path = write_ctr_workbook(
        analysis,
        selected,
        summary,
        tmp_path / f"report_{language}.xlsx",
        language=language,
    )

    workbook = load_workbook(path)

    try:

        assert workbook.sheetnames == [
            translator("sheets.summary"),
            translator("sheets.opportunities"),
            translator("sheets.mobile_opportunities"),
            translator("sheets.desktop_opportunities"),
            translator("sheets.methodology_glossary"),
        ]

        for sheet in workbook:

            assert (
                sheet.sheet_view.rightToLeft
                == translator.right_to_left
            )

    finally:

        workbook.close()


# Verify numerical results and hyperlinks remain unchanged.
@pytest.mark.parametrize("language", LANGUAGES)
def test_opportunity_workbook_values(
    tmp_path,
    opportunity_data,
    language,
):

    analysis, selected, summary = opportunity_data

    translator = Translator(language)

    path = write_ctr_workbook(
        analysis,
        selected,
        summary,
        tmp_path / f"values_{language}.xlsx",
        language=language,
    )

    workbook = load_workbook(path)

    try:

        sheet = workbook[
            translator("sheets.opportunities")
        ]

        assert sheet.max_row == 5

        headers = {
            cell.value: cell.column
            for cell in sheet[1]
        }

        coverage_column = headers[
            translator("columns.cumulative_coverage")
        ]

        potential_column = headers[
            translator("columns.potential_extra_clicks")
        ]

        coverage = [
            sheet.cell(row, coverage_column).value
            for row in range(2, 6)
        ]

        potential = [
            sheet.cell(row, potential_column).value
            for row in range(2, 6)
        ]

        assert coverage == pytest.approx(
            [60, 80, 95, 100]
        )

        assert potential == pytest.approx(
            [60, 20, 15, 5]
        )

        assert sheet["A2"].hyperlink.target == (
            "https://example.com/a"
        )

        assert sheet["A2"].alignment.readingOrder == 1

        assert sheet.cell(
            5,
            coverage_column,
        ).number_format == '0.0"%"'

        for row in range(2, 6):

            assert sheet.cell(
                row,
                coverage_column,
            ).data_type == "n"

            assert sheet.cell(
                row,
                potential_column,
            ).data_type == "n"

        summary_sheet = workbook[
            translator("sheets.summary")
        ]

        assert summary_sheet["B16"].value == translator(
            "common.count_of_total",
            count=4,
            total=4,
        )

        assert summary_sheet["B17"].value == 100

        assert summary_sheet["B23"].value == 40
        assert summary_sheet["C23"].value == 140

        assert summary_sheet["B25"].value == pytest.approx(.01)
        assert summary_sheet["C25"].value == pytest.approx(.035)

        for address in (
            "B17",
            "B23",
            "C23",
            "B25",
            "C25",
        ):

            assert summary_sheet[address].data_type == "n"

        assert summary_sheet["B25"].number_format == "0.0%"
        assert summary_sheet["C25"].number_format == "0.0%"

    finally:

        workbook.close()


# Verify translated methodology headings and empty device reports.
@pytest.mark.parametrize("language", LANGUAGES)
def test_opportunity_workbook_text(
    tmp_path,
    opportunity_data,
    language,
):

    analysis, selected, summary = opportunity_data

    translator = Translator(language)

    path = write_ctr_workbook(
        analysis,
        selected,
        summary,
        tmp_path / f"text_{language}.xlsx",
        language=language,
    )

    workbook = load_workbook(path)

    try:

        glossary = workbook[
            translator("sheets.methodology_glossary")
        ]

        assert glossary["A1"].value == translator(
            "opportunities.sections.report_information"
        )

        for key in (
            "sheets.mobile_opportunities",
            "sheets.desktop_opportunities",
        ):

            sheet = workbook[translator(key)]

            assert sheet.max_row == 2

            assert sheet["A2"].value == translator(
                "messages.no_device_data"
            )

            assert sheet["A2"].alignment.readingOrder == (
                2 if language == "fa" else 1
            )

            assert "A2:H2" in sheet.merged_cells

            assert sheet["A2"].alignment.wrap_text

            assert sheet["A2"].alignment.vertical == "center"

            assert sheet.row_dimensions[2].height == 30

    finally:

        workbook.close()


# Verify localized evaluation and historical date ranges.
@pytest.mark.parametrize("language", LANGUAGES)
def test_opportunity_workbook_dates(
    tmp_path,
    opportunity_data,
    language,
):

    analysis, selected, summary = opportunity_data

    translator = Translator(language)

    original_summary = summary.copy()

    path = write_ctr_workbook(
        analysis,
        selected,
        summary,
        tmp_path / f"dates_{language}.xlsx",
        language=language,
    )

    workbook = load_workbook(path)

    try:

        sheet = workbook[
            translator("sheets.summary")
        ]

        start, end, historical_start, historical_end = (
            EXPECTED_DATES[language]
        )

        assert sheet["B3"].value == translator(
            "common.date_range",
            start=start,
            end=end,
        )

        assert sheet["B4"].value == translator(
            "common.historical_date_range",
            start=historical_start,
            end=historical_end,
        )

        assert sheet["B3"].data_type == "s"
        assert sheet["B4"].data_type == "s"

        assert summary == original_summary

    finally:

        workbook.close()


# Verify localized messages when date ranges are unavailable.
@pytest.mark.parametrize("language", LANGUAGES)
def test_opportunity_workbook_missing_dates(
    tmp_path,
    opportunity_data,
    language,
):

    analysis, selected, summary = opportunity_data

    translator = Translator(language)

    summary = summary.copy()

    for key in (
        "evaluation_start",
        "evaluation_end",
        "historical_start",
        "historical_end",
    ):

        summary[key] = None

    path = write_ctr_workbook(
        analysis,
        selected,
        summary,
        tmp_path / f"missing_dates_{language}.xlsx",
        language=language,
    )

    workbook = load_workbook(path)

    try:

        sheet = workbook[
            translator("sheets.summary")
        ]

        expected = translator("common.not_available")

        assert sheet["B3"].value == expected
        assert sheet["B4"].value == expected

    finally:

        workbook.close()


# Verify empty all-device and device-specific opportunity reports.
@pytest.mark.parametrize("language", LANGUAGES)
def test_opportunity_workbook_empty_reports(
    tmp_path,
    opportunity_data,
    language,
):

    analysis, selected, summary = opportunity_data

    translator = Translator(language)

    empty = selected.iloc[0:0].copy()

    path = write_ctr_workbook(
        analysis,
        empty,
        summary,
        tmp_path / f"empty_{language}.xlsx",
        language=language,
        device_reports={
            "mobile": empty.copy(),
            "desktop": empty.copy(),
        },
    )

    workbook = load_workbook(path)

    try:

        cases = [
            (
                "sheets.opportunities",
                "messages.no_opportunities",
                "A2:I2",
            ),
            (
                "sheets.mobile_opportunities",
                "messages.no_device_opportunities",
                "A2:H2",
            ),
            (
                "sheets.desktop_opportunities",
                "messages.no_device_opportunities",
                "A2:H2",
            ),
        ]

        for sheet_key, message_key, merged_range in cases:

            sheet = workbook[translator(sheet_key)]

            assert sheet.max_row == 2

            assert sheet["A2"].value == translator(
                message_key
            )

            assert merged_range in sheet.merged_cells

            assert sheet["A2"].alignment.wrap_text

            assert sheet["A2"].alignment.vertical == "center"

            assert sheet["A2"].alignment.readingOrder == (
                2 if language == "fa" else 1
            )

            assert sheet.row_dimensions[2].height == 30

    finally:

        workbook.close()