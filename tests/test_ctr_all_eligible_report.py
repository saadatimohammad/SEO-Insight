import pandas as pd

from openpyxl import load_workbook

from src.analysis.seo_opportunities.ctr.prioritization import (
    select_opportunities,
    build_summary,
)

from src.analysis.seo_opportunities.ctr.reporting import (
    write_ctr_workbook,
)


# Verify that all eligible opportunities and cumulative coverage are preserved.
def test_all_eligible_and_cumulative_coverage(tmp_path):

    rows = []

    for name, potential, kind in [
        ('a', 60, 'article'),
        ('b', 20, 'product'),
        ('c', 15, 'category'),
        ('d', 5, 'other'),
    ]:

        rows.append(dict(
            landing_page=f'https://example.com/{name}',
            potential_clicks=potential,
            opportunity_status='primary',
            evidence_of_gap=True,
            clicks=10,
            impressions=1000,
            avg_position=5,
            CTR=.01,
            expected_ctr=.01 + potential / 1000,
            page_type=kind,
            reference_model='general',
            evaluation_start='2026-09-01',
            evaluation_end='2026-09-30',
            training_pages=10,
            historical_start='2025-06-01',
            historical_end='2026-08-31',
        ))

    analysis = pd.DataFrame(rows)

    eligible, selected = select_opportunities(
        analysis,
        .8,
    )

    assert len(selected) == 4

    assert list(
        selected.cumulative_coverage.round(2)
    ) == [.6, .8, .95, 1.0]

    summary = build_summary(
        analysis,
        eligible,
        selected,
        None,
        30,
    )

    path = write_ctr_workbook(
        analysis,
        selected,
        summary,
        tmp_path / 'report.xlsx',
    )

    wb = load_workbook(path)

    assert wb.sheetnames == [
        'Summary',
        'Opportunities',
        'Mobile Opportunities',
        'Desktop Opportunities',
        'Methodology & Glossary',
    ]

    sh = wb['Summary']

    assert sh['B16'].value == '4 of 4'
    assert sh['B17'].value == 100
    assert sh['B23'].value == 40 and sh['C23'].value == 140
    assert sh['B25'].value == .01 and sh['C25'].value == .035
    assert sh['B32'].value == 40 and sh['C32'].value == 140
    assert sh['B4'].value == '2025-06-01 to 2026-08-31'

    o = wb['Opportunities']

    # Resolve column positions using report headers.
    headers = {
        cell.value: cell.column
        for cell in o[1]
    }

    coverage_column = headers[
        'Cumulative Opportunity Coverage'
    ]

    coverage_cell = o.cell(
        row=5,
        column=coverage_column,
    )

    assert coverage_cell.value == 100.0
    assert coverage_cell.number_format == '0.0"%"'

    assert o['A2'].hyperlink.target == 'https://example.com/a'
    assert o['A2'].font.underline == 'single'
    assert o['A2'].font.color.rgb[-6:].lower() == '0563c1'

    glossary = wb['Methodology & Glossary']

    assert glossary['A1'].value == 'REPORT INFORMATION'

    assert 'Data Scope & Quality' not in [
        r[0].value for r in glossary
    ]

    wb.close()