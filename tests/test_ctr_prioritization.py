
import pandas as pd
import pytest

from src.analysis.seo_opportunities.ctr.prioritization import (
    build_summary,
    select_opportunities,
    validate_coverage_target,
    calculate_minimum_potential_clicks,
    combine_ctr_estimates,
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

    assert display_value(0.045, "historical_expected_ctr") == 4.5
    assert display_value(0.055, "statistical_expected_ctr") == 5.5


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


# Verify workbook layout, selected estimates, and report formatting.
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
        "expected_ctr": 0.050123456,
        "potential_clicks": 30.123456,
        "priority_rank": 1,
        "opportunity_status": "primary",
        "page_type": "article",
        "reference_model": "general",
        "estimation_method": "Historical",
        "historical_expected_ctr": 0.050123456,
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
        "eligible_potential_clicks": 30.123456,
        "selected_potential_clicks": 30.123456,
        "coverage_target": 0.8,
        "achieved_coverage": 1.0,
    }

    path = tmp_path / "layout.xlsx"

    write_ctr_workbook(
        selected.copy(),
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

    expected_headers = [
        'Pages',
        'Position',
        'Impressions',
        'Clicks',
        'CTR',
        'Expected CTR',
        'Estimation Method',
        'Potential Extra Clicks',
        'Cumulative Coverage',
    ]

    assert [
        c.value for c in sheet[1]
    ] == expected_headers

    assert list(ACTION_FIELDS) == expected_headers

    # Resolve column positions using report headers.
    headers = {
        cell.value: cell.column
        for cell in sheet[1]
    }

    expected_values = {
        'Expected CTR': 5.0123456,
        'Potential Extra Clicks': 30,
        'Cumulative Coverage': 100.0,
        'Clicks': 20,
        'Impressions': 1000,
        'CTR': 2.0,
        'Position': 4.5,
    }

    for field, expected in expected_values.items():

        cell = sheet.cell(
            row=2,
            column=headers[field],
        )

        assert cell.value == pytest.approx(expected)

    assert sheet.cell(
        row=2,
        column=headers['Estimation Method'],
    ).value == 'Historical'

    # Verify one-decimal CTR formatting.
    for field in (
        'CTR',
        'Expected CTR',
    ):

        cell = sheet.cell(
            row=2,
            column=headers[field],
        )

        assert cell.number_format == '0.0"%"'

    # Keep cumulative coverage at one decimal place.
    assert sheet.cell(
        row=2,
        column=headers['Cumulative Coverage'],
    ).number_format == '0.0"%"'

    # Display click and impression counts as integers.
    for field in (
        'Potential Extra Clicks',
        'Clicks',
        'Impressions',
    ):

        cell = sheet.cell(
            row=2,
            column=headers[field],
        )

        assert cell.number_format == '#,##0'

    # Device reports must not contain all-devices estimation methods.
    for sheet_name in (
        'Mobile Opportunities',
        'Desktop Opportunities',
    ):

        device_headers = [
            cell.value for cell in wb[sheet_name][1]
        ]

        assert device_headers == [
            field
            for field in expected_headers
            if field != 'Estimation Method'
        ]

        assert 'Historical Expected CTR' not in device_headers
        assert 'ML Expected CTR' not in device_headers
        assert 'ML Actual CTR' not in device_headers
        assert 'ML Impression Coverage' not in device_headers

    assert wb['Summary']['A1'].value == 'REPORT INFORMATION'

    # Verify one-decimal summary formatting.
    for colname in ('B', 'C'):

        assert wb['Summary'][f'{colname}25'].number_format == '0.0%'
        assert wb['Summary'][f'{colname}26'].number_format == '0.0'
        assert wb['Summary'][f'{colname}33'].number_format == '0.0%'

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
        "eligible_potential_clicks": 0.0,
        "selected_potential_clicks": 0.0,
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
        'Display Precision',
        'Expected CTR',
        'Estimation Method',
        'Potential Extra Clicks',
        'Cumulative Coverage',
        'Statistical Method',
        'Statistical Eligibility',
        'Historical Method',
        'Historical Fallback',
        'Machine Learning Model',
        'Daily Estimation',
        'Historical and ML Eligibility',
        'Position Requirements',
        'Minimum Potential Clicks',
        'Minimum CTR Improvement',
        'Opportunity Identification',
        'Opportunity Ordering',
        'Model Interpretation',
        'Device Reports',
    ):

        assert terms[term]

    wb.close()


# Calculate separate thresholds using total clicks from each page type.
def test_minimum_potential_clicks_by_page_type():

    data = pd.DataFrame({
        'page_type': [
            'article',
            'article',
            'category',
            'product',
            'other',
        ],
        'clicks': [
            15000,
            12598,
            4706,
            236,
            2119,
        ],
    })

    thresholds = calculate_minimum_potential_clicks(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
    )

    assert thresholds.tolist() == [
        28,
        28,
        25,
        25,
        25,
    ]


# Apply the absolute minimum even for zero-click groups.
def test_minimum_potential_clicks_floor():

    data = pd.DataFrame({
        'page_type': ['article', 'product', 'other'],
        'clicks': [0, 1, 0],
    })

    thresholds = calculate_minimum_potential_clicks(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
    )

    assert thresholds.tolist() == [25, 25, 25]


# Verify that the configured ratio changes the threshold.
def test_minimum_potential_clicks_configurable_ratio():

    data = pd.DataFrame({
        'page_type': ['article', 'article'],
        'clicks': [20000, 30000],
    })

    first = calculate_minimum_potential_clicks(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
    )

    second = calculate_minimum_potential_clicks(
        data,
        relative_threshold=0.002,
        absolute_threshold=25,
    )

    assert first.tolist() == [50, 50]
    assert second.tolist() == [100, 100]


# Verify that the absolute minimum is configurable.
def test_minimum_potential_clicks_configurable_absolute():

    data = pd.DataFrame({
        'page_type': ['article', 'product'],
        'clicks': [1000, 100],
    })

    first = calculate_minimum_potential_clicks(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
    )

    second = calculate_minimum_potential_clicks(
        data,
        relative_threshold=0.001,
        absolute_threshold=50,
    )

    assert first.tolist() == [25, 25]
    assert second.tolist() == [50, 50]


# Reject invalid minimum potential clicks ratios.
@pytest.mark.parametrize(
    'ratio',
    [
        0,
        -0.001,
        1.1,
        True,
        '0.001',
        float('nan'),
        float('inf'),
    ],
)
def test_invalid_minimum_potential_clicks_ratio(ratio):

    data = pd.DataFrame({
        'page_type': ['article'],
        'clicks': [1000],
    })

    with pytest.raises(ValueError):

        calculate_minimum_potential_clicks(
            data,
            relative_threshold=ratio,
            absolute_threshold=25,
        )


# Reject invalid absolute minimum potential clicks thresholds.
@pytest.mark.parametrize(
    'absolute_threshold',
    [
        0,
        -1,
        True,
        25.5,
        '25',
        None,
        float('nan'),
        float('inf'),
    ],
)
def test_invalid_absolute_threshold(absolute_threshold):

    data = pd.DataFrame({
        'page_type': ['article'],
        'clicks': [1000],
    })

    with pytest.raises(ValueError):

        calculate_minimum_potential_clicks(
            data,
            relative_threshold=0.001,
            absolute_threshold=absolute_threshold,
        )


# Build a valid page record with three independent CTR estimates.
def make_estimate_record(**overrides):

    record = {
        'landing_page': 'https://example.com/a',
        'page_type': 'article',
        'impressions': 10000,
        'clicks': 200,
        'CTR': 0.02,
        'avg_position': 5.0,
        'expected_ctr': 0.05,
        'benchmark_effective_pages': 10.0,
        'evidence_of_gap': True,
        'potential_clicks': 300.0,
        'opportunity_status': 'primary',
        'historical_expected_ctr': 0.03,
        'historical_impression_coverage': 1.0,
        'ml_expected_ctr': 0.025,
        'ml_impression_coverage': 1.0,
    }

    record.update(overrides)

    return record


# Select the smallest CTR estimate when all methods are eligible.
def test_combined_estimates_select_smallest():

    data = pd.DataFrame([
        make_estimate_record(),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['statistical_eligible'])
    assert bool(row['historical_eligible'])
    assert bool(row['ml_eligible'])
    assert bool(row['combined_eligible'])

    assert row['estimation_method'] == 'Machine Learning'
    assert row['expected_ctr'] == pytest.approx(0.025)
    assert row['potential_clicks'] == pytest.approx(50.0)

    assert row['statistical_expected_ctr'] == pytest.approx(0.05)


# Reject estimates below the click threshold before selecting a method.
def test_combined_estimates_threshold_before_selection():

    data = pd.DataFrame([
        make_estimate_record(
            impressions=2000,
            clicks=40,
            potential_clicks=60.0,
            historical_expected_ctr=0.04,
            ml_expected_ctr=0.03,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert row['minimum_potential_clicks'] == 25

    assert bool(row['statistical_eligible'])
    assert bool(row['historical_eligible'])
    assert not bool(row['ml_eligible'])

    assert row['estimation_method'] == 'Historical'
    assert row['expected_ctr'] == pytest.approx(0.04)
    assert row['potential_clicks'] == pytest.approx(40.0)


# Include all analyzed pages when calculating the page-type threshold.
def test_combined_threshold_uses_all_analyzed_pages():

    data = pd.DataFrame([
        make_estimate_record(),
        make_estimate_record(
            landing_page='https://example.com/b',
            impressions=1000000,
            clicks=59800,
            CTR=0.0598,
            avg_position=20.0,
            expected_ctr=0.0598,
            potential_clicks=0.0,
            opportunity_status='outside_ctr_focus',
            evidence_of_gap=False,
            historical_expected_ctr=0.0598,
            ml_expected_ctr=0.0598,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    rows = result.set_index('landing_page')

    first = rows.loc['https://example.com/a']
    second = rows.loc['https://example.com/b']

    assert first['minimum_potential_clicks'] == 60
    assert second['minimum_potential_clicks'] == 60

    assert not bool(first['ml_eligible'])
    assert first['estimation_method'] == 'Historical'
    assert bool(first['combined_eligible'])

    assert not bool(second['combined_eligible'])


# Allow historical and ML estimates independently of statistical evidence.
def test_combined_estimates_independent_eligibility():

    data = pd.DataFrame([
        make_estimate_record(
            evidence_of_gap=False,
            benchmark_effective_pages=1.0,
            opportunity_status='review',
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert not bool(row['statistical_eligible'])
    assert bool(row['historical_eligible'])
    assert bool(row['ml_eligible'])
    assert bool(row['combined_eligible'])

    assert row['estimation_method'] == 'Machine Learning'

    eligible, selected = select_opportunities(result)

    assert len(eligible) == 1
    assert len(selected) == 1


# Exclude nonpositive estimates from the method selection.
def test_combined_estimates_positive_gap_required():

    data = pd.DataFrame([
        make_estimate_record(
            expected_ctr=0.01,
            potential_clicks=0.0,
            historical_expected_ctr=0.02,
            ml_expected_ctr=0.04,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert not bool(row['statistical_eligible'])
    assert not bool(row['historical_eligible'])
    assert bool(row['ml_eligible'])

    assert row['estimation_method'] == 'Machine Learning'
    assert row['potential_clicks'] == pytest.approx(200.0)


# Require complete impression coverage for historical and ML estimates.
def test_combined_estimates_full_coverage_required():

    data = pd.DataFrame([
        make_estimate_record(
            historical_impression_coverage=0.9,
            ml_impression_coverage=0.8,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['statistical_eligible'])
    assert not bool(row['historical_eligible'])
    assert not bool(row['ml_eligible'])

    assert row['estimation_method'] == 'Statistical'
    assert row['potential_clicks'] == pytest.approx(300.0)


# Exclude a page when every estimate falls below the click threshold.
def test_combined_estimates_no_eligible_method():

    data = pd.DataFrame([
        make_estimate_record(
            impressions=1000,
            clicks=20,
            expected_ctr=0.03,
            potential_clicks=10.0,
            historical_expected_ctr=0.035,
            ml_expected_ctr=0.04,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert not bool(row['statistical_eligible'])
    assert not bool(row['historical_eligible'])
    assert not bool(row['ml_eligible'])
    assert not bool(row['combined_eligible'])

    assert pd.isna(row['expected_ctr'])
    assert row['potential_clicks'] == 0

    eligible, selected = select_opportunities(result)

    assert eligible.empty
    assert selected.empty


# Reject pages outside the permitted average position range.
@pytest.mark.parametrize(
    'position',
    [0.5, 15.1, 20.0],
)
def test_combined_estimates_position_limit(position):

    data = pd.DataFrame([
        make_estimate_record(
            avg_position=position,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert not bool(row['statistical_eligible'])
    assert not bool(row['historical_eligible'])
    assert not bool(row['ml_eligible'])
    assert not bool(row['combined_eligible'])


# Keep opportunities at positions above 10 and up to 15 conditional.
def test_combined_estimates_conditional_position():

    data = pd.DataFrame([
        make_estimate_record(
            avg_position=15.0,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['combined_eligible'])
    assert row['opportunity_status'] == 'conditional'


# Preserve deterministic method selection when estimates are identical.
def test_combined_estimates_tie_breaking():

    data = pd.DataFrame([
        make_estimate_record(
            expected_ctr=0.03,
            potential_clicks=100.0,
            historical_expected_ctr=0.03,
            ml_expected_ctr=0.03,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['combined_eligible'])
    assert row['estimation_method'] == 'Statistical'
    assert row['potential_clicks'] == pytest.approx(100.0)


# Preserve the original analysis when combining CTR estimates.
def test_combined_estimates_preserve_original_data():

    data = pd.DataFrame([
        make_estimate_record(),
    ])

    original = data.copy(deep=True)

    combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    pd.testing.assert_frame_equal(
        data,
        original,
    )


# Reject insufficient CTR improvement even with enough potential clicks.
def test_combined_estimates_minimum_ctr_improvement():

    data = pd.DataFrame([
        make_estimate_record(
            impressions=100000,
            clicks=2000,
            potential_clicks=3000.0,
            historical_expected_ctr=0.03,
            ml_expected_ctr=0.024,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['statistical_eligible'])
    assert bool(row['historical_eligible'])
    assert not bool(row['ml_eligible'])

    assert row['estimation_method'] == 'Historical'
    assert row['potential_clicks'] == pytest.approx(1000.0)


# Verify the absolute click threshold boundary for every method.
@pytest.mark.parametrize(
    'expected_rate, eligible',
    [
        (0.044, False),
        (0.045, True),
        (0.046, True),
    ],
)
def test_combined_estimates_absolute_click_boundary(
    expected_rate,
    eligible,
):

    data = pd.DataFrame([
        make_estimate_record(
            impressions=1000,
            clicks=20,
            expected_ctr=expected_rate,
            potential_clicks=1000 * expected_rate - 20,
            historical_expected_ctr=expected_rate,
            ml_expected_ctr=expected_rate,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['statistical_eligible']) == eligible
    assert bool(row['historical_eligible']) == eligible
    assert bool(row['ml_eligible']) == eligible
    assert bool(row['combined_eligible']) == eligible


# Verify the minimum CTR improvement boundary for every method.
@pytest.mark.parametrize(
    'expected_rate, eligible',
    [
        (0.0249, False),
        (0.0250, True),
        (0.0251, True),
    ],
)
def test_combined_estimates_ctr_improvement_boundary(
    expected_rate,
    eligible,
):

    data = pd.DataFrame([
        make_estimate_record(
            expected_ctr=expected_rate,
            potential_clicks=10000 * expected_rate - 200,
            historical_expected_ctr=expected_rate,
            ml_expected_ctr=expected_rate,
        ),
    ])

    result = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    row = result.iloc[0]

    assert bool(row['statistical_eligible']) == eligible
    assert bool(row['historical_eligible']) == eligible
    assert bool(row['ml_eligible']) == eligible
    assert bool(row['combined_eligible']) == eligible


# Verify that the minimum CTR improvement is configurable.
def test_combined_estimates_configurable_ctr_improvement():

    data = pd.DataFrame([
        make_estimate_record(),
    ])

    first = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.005,
    )

    second = combine_ctr_estimates(
        data,
        relative_threshold=0.001,
        absolute_threshold=25,
        minimum_ctr_improvement=0.01,
    )

    assert first.iloc[0]['estimation_method'] == 'Machine Learning'
    assert second.iloc[0]['estimation_method'] == 'Historical'

    assert first.iloc[0]['potential_clicks'] == pytest.approx(50.0)
    assert second.iloc[0]['potential_clicks'] == pytest.approx(100.0)


# Reject invalid minimum CTR improvement thresholds.
@pytest.mark.parametrize(
    'minimum_ctr_improvement',
    [
        -0.005,
        1.1,
        True,
        '0.005',
        None,
        float('nan'),
        float('inf'),
    ],
)
def test_invalid_minimum_ctr_improvement(
    minimum_ctr_improvement,
):

    data = pd.DataFrame([
        make_estimate_record(),
    ])

    with pytest.raises(ValueError):

        combine_ctr_estimates(
            data,
            relative_threshold=0.001,
            absolute_threshold=25,
            minimum_ctr_improvement=minimum_ctr_improvement,
        )
