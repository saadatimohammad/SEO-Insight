from unittest.mock import patch, sentinel

import pytest

from config.settings import PROJECT_ROOT

from src.user_inputs import (
    load_user_settings,
    InputValidationError,
    UserSettings,
)

import main as app


# Verify the supplied user settings workbook.
def test_user_inputs_workbook():

    settings = load_user_settings(
        PROJECT_ROOT / 'User_Inputs.xlsx'
    )

    assert settings.analysis_period_days == 30
    assert settings.run_ctr_opportunities
    assert settings.export_ctr_csv
    assert settings.run_ctr_performance
    assert settings.export_ctr_excel
    assert settings.export_performance_excel


# Reject a missing user settings workbook.
def test_missing_workbook_fails(tmp_path):

    with pytest.raises(
        InputValidationError,
        match='not found',
    ):

        load_user_settings(
            tmp_path / 'missing.xlsx'
        )


# Run ML once and generate only the selected performance report.
def test_selective_execution_skips_unselected_report():

    user = UserSettings(
        30,
        False,
        True,
        False,
        False,
        True,
    )

    predictions = sentinel.ml_predictions

    with patch.object(
        app,
        'load_user_settings',
        return_value=user,
    ), patch.object(
        app,
        'run_chunked_pipeline',
        return_value={},
    ) as prep, patch.object(
        app,
        'create_validation_report',
    ) as validation, patch.object(
        app,
        'run_ctr_ml',
        return_value=predictions,
    ) as ml, patch.object(
        app,
        'run_ctr_opportunities',
    ) as ctr, patch.object(
        app,
        'run_ctr_performance',
    ) as perf:

        app.main()

    prep.assert_called_once()
    validation.assert_called_once()

    ml.assert_called_once_with(
        user_settings=user,
    )

    ctr.assert_not_called()

    perf.assert_called_once_with(
        user_settings=user,
        ml_predictions=predictions,
    )


# Skip preparation, validation, ML, and reports when nothing is selected.
def test_no_selection_skips_preparation():

    user = UserSettings(
        30,
        False,
        False,
        False,
        False,
        False,
    )

    with patch.object(
        app,
        'load_user_settings',
        return_value=user,
    ), patch.object(
        app,
        'run_chunked_pipeline',
    ) as prep, patch.object(
        app,
        'create_validation_report',
    ) as validation, patch.object(
        app,
        'run_ctr_ml',
    ) as ml, patch.object(
        app,
        'run_ctr_opportunities',
    ) as ctr, patch.object(
        app,
        'run_ctr_performance',
    ) as perf:

        app.main()

    prep.assert_not_called()
    validation.assert_not_called()
    ml.assert_not_called()
    ctr.assert_not_called()
    perf.assert_not_called()