import pandas as pd
import pytest

from src.analysis.seo_opportunities.ctr.prioritization import (
    build_summary,
    select_opportunities,
    validate_coverage_target,
)

from src.analysis.seo_opportunities.ctr.reporting import (
    display_value,
    write_ctr_workbook,
)

from src.presentation.localization import load_translations


# Include all eligible opportunities regardless of the coverage target.
def test_dynamic_coverage():

    data = pd.DataFrame({
        "landing_page": ["/a", "/b", "/c", "/d"],
        "potential_clicks": [60.0, 20.0, 15.0, 5.0],
        "opportunity_status": ["primary"] * 4,
        "evidence_of_gap": [True] * 4,
    })

    eligible, selected = select_opportunities(data, 0.80)

    assert len(eligible) == 4

    assert list(selected["landing_page"]) == [
        "/a", "/b", "/c", "/d"
    ]

    assert len(select_opportunities(data, 0.90)[1]) == 4

    assert list(
        selected["cumulative_coverage"].round(2)
    ) == [0.6, 0.8, 0.95, 1.0]


# Exclude unsupported, zero-potential, and out-of-focus pages.
def test_ineligible_pages():

    data = pd.DataFrame({
        "landing_page": ["/a", "/b", "/c", "/d"],
        "potential_clicks": [10.0, 100.0, 50.0, 0.0],
        "opportunity_status": [
            "primary",
            "review",
            "outside_ctr_focus",
            "primary",
        ],
        "evidence_of_gap": [True, False, True, True],
    })

    eligible, selected = select_opportunities(data)

    assert list(eligible["landing_page"]) == ["/a"]
    assert len(selected) == 1


# Keep empty reports valid when no eligible opportunities are found.
def test_empty_opportunities():

    data = pd.DataFrame({
        "landing_page": ["/a"],
        "potential_clicks": [0.0],
        "opportunity_status": ["review"],
        "evidence_of_gap": [False],
        "evaluation_start": ["2026-01-01"],
        "evaluation_end": ["2026-01-30"],
        "training_pages": [4],
    })

    eligible, selected = select_opportunities(data)

    summary = build_summary(
        data,
        eligible,
        selected,
        0.8,
        30,
    )

    assert summary["selected_pages"] == 0
    assert summary["achieved_coverage"] == 0


# Reject nonnumeric and out-of-range coverage targets.
def test_coverage_validation():

    for invalid in (
        0,
        1.1,
        True,
        "0.8",
        float("nan"),
    ):

        with pytest.raises(ValueError):

            validate_coverage_target(invalid)


# Format report values without rounding analytical source values.
def test_display_values():

    assert display_value(0.02567, "actual_ctr") == 2.6
    assert display_value(4.345, "position") == 4.3
    assert display_value(12.6, "potential") == 13

    assert display_value(0.035, "ml_expected_ctr") == 3.5
    assert display_value(0.025, "ml_covered_actual_ctr") == 2.5
    assert display_value(0.75, "ml_impression_coverage") == 75.0


# Load supported languages and reject unsupported language codes.
def test_languages():

    for language in ("en",):

        assert load_translations(language)["priority"]

    with pytest.raises(ValueError):

        load_translations("fr")


# Write a valid workbook even when the shortlist is empty.
def test_workbook_creation(tmp_path):

    analysis = pd.DataFrame()
    selected = pd.DataFrame()

    summary = {
        "evaluation_start": None,
        "evaluation_end": None,
        "evaluation_days": 30,
        "training_pages": 0,
        "analyzed_pages": 0,
        "eligible_pages": 0,
        "selected_pages": 0,
        "not_selected_eligible_pages": 0,
        "eligible_potential_clicks": 0.0,
        "selected_potential_clicks": 0.0,
        "coverage_target": 0.8,
        "achieved_coverage": 0.0,
        "pages_for_80pct": 0,
        "pages_for_90pct": 0,
        "pages_for_95pct": 0,
    }

    output = tmp_path / "report.xlsx"

    write_ctr_workbook(
        analysis,
        selected,
        summary,
        output,
        "en",
    )

    assert output.is_file()
    assert output.stat().st_size > 0


# Check benchmark interpolation and unsupported rank benchmarks.
def test_seo_benchmark_interpolation():

    from src.analysis.seo_opportunities.ctr.benchmark import (
        seo_benchmark_ctr,
    )

    assert seo_benchmark_ctr(1) == pytest.approx(0.285)
    assert seo_benchmark_ctr(4.5) == pytest.approx(0.076)
    assert seo_benchmark_ctr(10) == pytest.approx(0.025)
    assert seo_benchmark_ctr(12) is None


# Verify workbook layout, statistical values, and ML report columns.
def test_workbook_layout(tmp_path):

    from openpyxl import load_workbook

    from src.analysis.seo_opportunities.ctr.reporting import (
        ACTION_FIELDS,
    )

    selected = pd.DataFrame([{
        "landing_page": "https://example.com/a",
        "avg_position": 4.5,
        "impressions": 1000,
        "clicks": 20,
        "CTR": 0.02,
        "expected_ctr": 0.05,
        "potential_clicks": 30,
        "priority_rank": 1,
        "opportunity_status": "primary",
        "page_type": "article",
        "reference_model": "general",
        "ml_expected_ctr": 0.00014401555,
        "ml_covered_actual_ctr": 0.025,
        "ml_impression_coverage": 0.8,
    }])

    summary = {
        "evaluation_start": "2026-01-01",
        "evaluation_end": "2026-01-30",
        "analyzed_pages": 1,
        "training_pages": 4,
        "eligible_pages": 1,
        "selected_pages": 1,
        "eligible_potential_clicks": 30,
        "selected_potential_clicks": 30,
        "coverage_target": 0.8,
        "achieved_coverage": 1.0,
    }

    path = tmp_path / "layout.xlsx"

    write_ctr_workbook(
        pd.DataFrame(),
        selected,
        summary,
        path,
    )

    wb = load_workbook(path)

    assert wb.sheetnames == [
        "Summary",
        "Opportunities",
        "Mobile Opportunities",
        "Desktop Opportunities",
        "Methodology & Glossary",
    ]

    sheet = wb['Opportunities']

    assert [
        c.value for c in sheet[1]
    ] == list(ACTION_FIELDS)

    # Resolve column positions using report headers.
    headers = {
        cell.value: cell.column
        for cell in sheet[1]
    }

    expected_values = {
        'Expected CTR': 5.0,
        'Clicks': 20,
        'CTR': 2.0,
        'ML Expected CTR': 0.014401555,
        'ML Actual CTR': 2.5,
        'ML Impression Coverage': 80.0,
    }

    for field, expected in expected_values.items():

        cell = sheet.cell(
            row=2,
            column=headers[field],
        )

        assert cell.value == pytest.approx(expected)

    # Verify three-decimal CTR formatting.
    for field in (
        'CTR',
        'Expected CTR',
        'ML Expected CTR',
        'ML Actual CTR',
    ):

        cell = sheet.cell(
            row=2,
            column=headers[field],
        )

        assert cell.number_format == '0.000"%"'

    # Keep coverage columns at one decimal place.
    for field in (
        'ML Impression Coverage',
        'Cumulative Opportunity Coverage',
    ):
        cell = sheet.cell(row=2, column=headers[field])
        assert cell.number_format == '0.0"%"'

    # Device reports must not contain site-level ML estimates.
    for sheet_name in (
        'Mobile Opportunities',
        'Desktop Opportunities',
    ):

        device_headers = [
            cell.value for cell in wb[sheet_name][1]
        ]

        assert 'ML Expected CTR' not in device_headers
        assert 'ML Actual CTR' not in device_headers
        assert 'ML Impression Coverage' not in device_headers

    assert wb['Summary']['A1'].value == 'REPORT INFORMATION'

    assert 'Analysis Scope & Assumptions' not in [
        r[0].value
        for r in wb['Summary'].iter_rows()
    ]

    assert (
        wb['Mobile Opportunities']['A2'].value
        == 'No device data supplied for analysis.'
    )

    assert sheet['A2'].hyperlink.target == 'https://example.com/a'
    assert sheet['A2'].font.underline == 'single'
    assert sheet['A1'].fill.patternType is None

    wb.close()


# Verify glossary completeness and grouping.
def test_glossary_complete_and_grouped(tmp_path):

    from openpyxl import load_workbook

    summary = {
        "evaluation_start": None,
        "evaluation_end": None,
        "analyzed_pages": 0,
        "training_pages": 0,
        "eligible_pages": 0,
        "selected_pages": 0,
        "eligible_potential_clicks": 0,
        "selected_potential_clicks": 0,
        "coverage_target": 0.8,
        "achieved_coverage": 0.0,
    }

    output = tmp_path / 'glossary.xlsx'

    write_ctr_workbook(
        pd.DataFrame(),
        pd.DataFrame(),
        summary,
        output,
    )

    wb = load_workbook(output)

    terms = {
        row[0].value: row[1].value
        for row in wb['Methodology & Glossary'].iter_rows(
            min_row=2
        )
    }

    for term in (
        'Position',
        'CTR (Click-Through Rate)',
        'Expected CTR',
        'Potential Extra Clicks',
        'Reliable Evidence',
        'Device Reports',
        'Cumulative Opportunity Coverage',
        'ML Expected CTR',
        'ML Actual CTR',
        'ML Impression Coverage',
    ):

        assert terms[term]

    wb.close()