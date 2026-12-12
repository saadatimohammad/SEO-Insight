
"""Generate all-pages CTR performance with historical and ML estimates."""

import pandas as pd

from config.settings import (
    get_report_language,
    get_effective_config,
)

from config.settings import (
    DATASETS,
    PROJECT_ROOT,
)

from src.data.schemas import col

from src.analysis.ctr_performance.core import (
    analyze_ctr_performance,
)

from src.analysis.seo_opportunities.ctr.url_quality import (
    URLPolicy,
)

from src.reporting.exporters.excel import (
    ExcelExporter,
    write_performance_glossary,
)

from src.reporting.definitions.ctr_performance import PERCENT

from src.reporting.definitions.performance_localization import (
    localized_definition,
    localized_records,
    localized_glossary,
)

from run_ctr_ml import main as run_ctr_ml


# Attach historical and ML estimates to the all-pages performance report.
def attach_ml_predictions(
    report: pd.DataFrame,
    ml_predictions: pd.DataFrame,
) -> pd.DataFrame:

    prediction_columns = [
        'landing_page',
        'evaluation_impressions',
        'historical_expected_ctr',
        'ml_expected_ctr',
        'ml_covered_actual_ctr',
        'ml_ctr_difference',
        'ml_impression_coverage',
    ]

    missing_columns = (
        set(prediction_columns)
        - set(ml_predictions.columns)
    )

    if missing_columns:

        raise ValueError(
            f'Missing CTR prediction columns: '
            f'{sorted(missing_columns)}'
        )

    original_attrs = report.attrs.copy()

    predictions = ml_predictions[prediction_columns].rename(
        columns={
            'landing_page': 'Pages',
            'historical_expected_ctr': 'Historical Expected CTR',
            'ml_expected_ctr': 'ML Expected CTR',
            'ml_covered_actual_ctr': 'ML Actual CTR',
            'ml_ctr_difference': 'CTR Difference vs ML',
            'ml_impression_coverage': 'ML Impression Coverage',
        }
    )

    result = report.merge(
        predictions,
        on='Pages',
        how='left',
        validate='one_to_one',
        sort=False,
    )

    if len(result) != len(report):

        raise ValueError(
            'Prediction merge changed the number of performance report pages.'
        )

    if result['evaluation_impressions'].isna().any():

        raise ValueError(
            'Some performance report pages are missing from prediction results.'
        )

    if not result['Impressions'].eq(
        result['evaluation_impressions']
    ).all():

        raise ValueError(
            'Performance and prediction evaluation impressions do not match.'
        )

    result = result.drop(
        columns=['evaluation_impressions']
    )

    # Preserve analytical context required by the glossary.
    result.attrs = original_attrs

    return result


# Generate the all-pages CTR performance workbook.
def main(
    user_settings=None,
    ml_predictions=None,
):

    if user_settings is None:

        from src.user_inputs import load_user_settings

        user_settings = load_user_settings(
            PROJECT_ROOT / 'User_Inputs.xlsx'
        )

    effective_config = get_effective_config(
        user_settings=user_settings,
    )

    config = effective_config.get(
        'ctr_opportunities',
        {},
    )

    language = get_report_language(effective_config)

    source = DATASETS['pages']['cleaned_path']

    if not source.is_file():

        raise FileNotFoundError(
            f'Prepared pages dataset not found: {source}'
        )

    df = pd.read_csv(
        source,
        parse_dates=[col('date')],
        encoding='utf-8',
    )

    url_settings = config.get(
        'url_quality',
        {},
    )

    policy = URLPolicy(**{
        key: value
        for key, value in url_settings.items()
        if key in URLPolicy.__dataclass_fields__
    })

    evaluation_days = int(
        user_settings.analysis_period_days
    )

    report = analyze_ctr_performance(
        df,
        evaluation_days=evaluation_days,
        page_type_patterns=config.get(
            'page_type_patterns'
        ),
        min_historical_impressions=int(
            config.get('minimum_historical_impressions', 10)
        ),
        min_peer_count=int(
            config.get('minimum_effective_peers', 3)
        ),
        url_policy=policy,
    )

    if report.empty:

        raise ValueError(
            'No pages with positive impressions in evaluation period'
        )

    # Generate predictions only when shared predictions are not supplied.
    if ml_predictions is None:

        ml_predictions = run_ctr_ml(
            user_settings=user_settings,
        )

    # Attach both historical and machine learning estimates.
    report = attach_ml_predictions(
        report,
        ml_predictions,
    )

    historical_covered_pages = int(
        report['Historical Expected CTR'].notna().sum()
    )

    ml_covered_pages = int(
        report['ML Expected CTR'].notna().sum()
    )

    print(
        f'Performance pages with historical estimates: '
        f'{historical_covered_pages:,} of {len(report):,}'
    )

    print(
        f'Performance pages with ML estimates: '
        f'{ml_covered_pages:,} of {len(report):,}'
    )

    # Convert rates and rate differences for Excel percentage display.
    display = report.copy()

    for field in PERCENT:

        display[field] = (
            display[field] * 100
        )

    # Preserve unavailable estimates as blank Excel cells.
    display = display.astype(object).where(
        pd.notna(display),
        None,
    )

    exporter = ExcelExporter(language=language)

    translator = exporter.translator

    exporter.table(
        localized_definition(translator),
        localized_records(display, translator),
    )

    write_performance_glossary(
        exporter,
        localized_glossary(
            report,
            evaluation_days,
            translator,
        ),
    )

    output = (
        PROJECT_ROOT
        / 'reports'
        / 'ctr_performance'
        / 'ctr_performance_analysis.xlsx'
    )

    exporter.save(output)

    print(
        f'CTR performance report saved to: '
        f'{output} ({len(report):,} pages)'
    )


if __name__ == '__main__':
    main()
