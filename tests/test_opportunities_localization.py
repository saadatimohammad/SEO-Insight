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
@pytest.mark.parametrize("language", ["en", "fa"])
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
@pytest.mark.parametrize("language", ["en", "fa"])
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

    finally:

        workbook.close()


# Verify translated methodology headings and empty device reports.
@pytest.mark.parametrize("language", ["en", "fa"])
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

    finally:

        workbook.close()