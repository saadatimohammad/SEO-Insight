"""User-facing entry point for selected reports."""
from config.settings import DATASETS, PROJECT_ROOT
from src.user_inputs import load_user_settings
from src.data.preparation.pipeline import run_chunked_pipeline
from src.data.validation.validation_report import create_validation_report
from run_ctr_opportunities import main as run_ctr_opportunities
from run_ctr_performance import main as run_ctr_performance

SAVE_OUTPUT = True
OVERWRITE = True

def main():
    user = load_user_settings(PROJECT_ROOT / 'User_Inputs.xlsx')
    print('SEO Intelligence - Selected Analyses')
    print('=' * 40)
    if not (user.run_ctr_opportunities or user.run_ctr_performance):
        print('No analyses selected. Existing reports remain untouched.')
        return
    # Both currently supported analyses require the same prepared pages dataset.
    # Avoid unrelated site/query preprocessing when only CTR reports are requested.
    required_datasets = ('pages',)
    results = []
    for dataset_type in required_datasets:
        results.append(run_chunked_pipeline(dataset_type=dataset_type,
                                            save=SAVE_OUTPUT, overwrite=OVERWRITE))
    report_path = create_validation_report(results)
    print(f'Validation report: {report_path}')
    if user.run_ctr_opportunities:
        run_ctr_opportunities(device_csv_paths=[], user_settings=user)
    if user.run_ctr_performance:
        run_ctr_performance(user_settings=user)
    print('Selected analyses completed successfully.')

if __name__ == '__main__':
    main()
