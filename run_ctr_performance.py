"""Run independently of run_ctr_opportunities.py; no opportunity model changes."""
from pathlib import Path
import pandas as pd

from config.settings import DATASETS, PROJECT_ROOT, load_config
from src.data.schemas import col
from src.analysis.ctr_performance.core import analyze_ctr_performance
from src.analysis.seo_opportunities.ctr.url_quality import URLPolicy
from src.reporting.exporters.excel import ExcelExporter
from src.reporting.definitions.ctr_performance import definition, PERCENT, glossary_sections
from src.reporting.exporters.excel import write_performance_glossary


def main(user_settings=None):
    if user_settings is None:
        from src.user_inputs import load_user_settings
        user_settings = load_user_settings(PROJECT_ROOT / 'User_Inputs.xlsx')
    config = load_config().get('ctr_opportunities', {})
    source = DATASETS['pages']['cleaned_path']
    if not source.is_file():
        raise FileNotFoundError(f'Prepared pages dataset not found: {source}')
    df = pd.read_csv(source, parse_dates=[col('date')], encoding='utf-8')
    url_settings = config.get('url_quality', {})
    policy = URLPolicy(**{key: value for key, value in url_settings.items()
                          if key in URLPolicy.__dataclass_fields__})
    report = analyze_ctr_performance(df,
        evaluation_days=int(user_settings.analysis_period_days),
        page_type_patterns=config.get('page_type_patterns'),
        min_historical_impressions=int(config.get('minimum_historical_impressions', 10)),
        min_peer_count=int(config.get('minimum_effective_peers', 3)),
        url_policy=policy)
    if report.empty:
        raise ValueError('No pages with positive impressions in evaluation period')
    # All rate and rate-difference columns use numeric percentage-point display.
    display = report.copy()
    for field in PERCENT:
        display[field] = display[field] * 100
    display = display.astype(object).where(pd.notna(display), None)
    exporter = ExcelExporter()
    exporter.table(definition(), display.to_dict('records'))
    write_performance_glossary(exporter, glossary_sections(report, int(user_settings.analysis_period_days)))
    output = PROJECT_ROOT / 'reports' / 'ctr_performance' / 'ctr_performance_analysis.xlsx'
    exporter.save(output)
    print(f'CTR performance report saved to: {output} ({len(report):,} pages)')


if __name__ == '__main__':
    main()
