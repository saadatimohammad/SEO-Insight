"""User-facing entry point for selected SEO Insight reports."""

from config.settings import PROJECT_ROOT

from src.user_inputs import load_user_settings

from src.data.preparation.pipeline import (
    run_chunked_pipeline,
)

from src.data.validation.validation_report import (
    create_validation_report,
)

from run_ctr_opportunities import (
    main as run_ctr_opportunities,
)

from run_ctr_performance import (
    main as run_ctr_performance,
)

from run_ctr_ml import (
    main as run_ctr_ml,
)


SAVE_OUTPUT = True
OVERWRITE = True


# Prepare data and execute the selected analyses.
def main():

    user = load_user_settings(
        PROJECT_ROOT / 'User_Inputs.xlsx'
    )

    print('SEO Insight - Selected Analyses')
    print('=' * 40)

    if not (
        user.run_ctr_opportunities
        or user.run_ctr_performance
    ):

        print(
            'No analyses selected. '
            'Existing reports remain untouched.'
        )

        return

    required_datasets = ('pages',)

    results = []

    # Prepare the datasets required by the selected reports.
    for dataset_type in required_datasets:

        results.append(
            run_chunked_pipeline(
                dataset_type=dataset_type,
                save=SAVE_OUTPUT,
                overwrite=OVERWRITE,
            )
        )

    report_path = create_validation_report(
        results
    )

    print(f'Validation report: {report_path}')

    # Train the ML model once and reuse its page-level predictions.
    print('\nGenerating shared ML predictions...')

    ml_predictions = run_ctr_ml(
        user_settings=user,
    )

    # Generate the CTR opportunities report if selected.
    if user.run_ctr_opportunities:

        print('\nRunning CTR Opportunities analysis...')

        run_ctr_opportunities(
            device_csv_paths=[],
            user_settings=user,
            ml_predictions=ml_predictions,
        )

    # Generate the all-pages CTR performance report if selected.
    if user.run_ctr_performance:

        print('\nRunning CTR Performance analysis...')

        run_ctr_performance(
            user_settings=user,
            ml_predictions=ml_predictions,
        )

    print('\nSelected analyses completed successfully.')


if __name__ == '__main__':
    main()