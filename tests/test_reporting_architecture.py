"""Contracts for shared Excel engine and CTR presentation."""
import pandas as pd
from openpyxl import load_workbook
from src.analysis.seo_opportunities.ctr.reporting import write_ctr_workbook
from src.reporting.formatters import readable_url
from src.reporting.schemas import Sheet, Column
from src.reporting.engine import excel_report


def test_readable_url_preserves_link_target(tmp_path):
    url = 'https://example.com/%D8%B3%D8%B1%D8%A7%D9%85%DB%8C%DA%A9/'
    assert readable_url(url) == 'https://example.com/سرامیک/'
    writer = excel_report()
    writer.table(Sheet('Test', (Column('Pages', 'Pages', 'url'),)), [{'Pages': url}])
    path = writer.save(tmp_path / 'url.xlsx')
    cell = load_workbook(path)['Test']['A2']
    assert cell.value == readable_url(url)
    assert cell.hyperlink.target == url
    assert cell.font.underline == 'single'


def test_ctr_summary_page_type_totals_and_glossary(tmp_path):
    analysis = pd.DataFrame({'page_type': ['product', 'article', 'article', 'other']})
    selected = pd.DataFrame([{
        'landing_page': 'https://example.com/a', 'avg_position': 5,
        'impressions': 500, 'clicks': 10, 'CTR': .02, 'expected_ctr': .05,
        'potential_clicks': 15, 'page_type': 'article', 'reference_model': 'general',
        'historical_minimum_ctr': .01, 'historical_peak_ctr': .08,
        'best_historical_ctr': .06,
    }])
    summary = {'evaluation_start': '2026-09-01', 'evaluation_end': '2026-09-30',
               'analyzed_pages': 4, 'training_pages': 100, 'eligible_pages': 2,
               'selected_pages': 1, 'eligible_potential_clicks': 20,
               'selected_potential_clicks': 15, 'coverage_target': .8,
               'achieved_coverage': .75}
    path = write_ctr_workbook(analysis, selected, summary, tmp_path / 'test.xlsx')
    wb = load_workbook(path)
    assert 'Opportunity Details' not in wb.sheetnames
    assert wb.sheetnames == ['Summary', 'Opportunities', 'Mobile Opportunities', 'Desktop Opportunities', 'Methodology & Glossary']
    assert wb['Summary']['A1'].value == 'REPORT INFORMATION'
    assert wb['Summary']['B16'].value == '1 of 4'
    assert wb['Summary']['B17'].value == 15
    assert wb['Summary']['B23'].value == 10
    assert wb['Summary']['C23'].value == 25
    assert wb['Summary']['B25'].value == .02
    assert wb['Summary']['C25'].value == .05
    assert wb['Summary']['B26'].value == 5.0
    assert wb['Summary']['C26'].value == 5.0
    assert wb['Opportunities']['A2'].hyperlink.target == 'https://example.com/a'
    assert wb['Opportunities']['A2'].font.underline == 'single'
    assert wb['Methodology & Glossary']['A1'].value == 'REPORT INFORMATION'
    terms = {row[0].value: row[1].value for row in wb['Methodology & Glossary']}
    assert terms['Cumulative Opportunity Coverage']
    assert terms['User Date Range']
    assert terms['Estimated Performance']
