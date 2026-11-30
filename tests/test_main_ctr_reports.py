"""Ensure the entry point generates selected CTR reports correctly."""

from unittest.mock import Mock, patch, sentinel

import pytest

import main as project_main

from src.user_inputs import UserSettings


# Verify preparation, validation, shared ML execution, and report order.
def test_main_runs_both_ctr_reports_after_preparation():

    user = UserSettings(
        30,
        True,
        True,
        True,
        True,
        True,
    )

    predictions = sentinel.ml_predictions

    execution = Mock()

    with patch.object(
        project_main,
        "load_user_settings",
        return_value=user,
    ), patch.object(
        project_main,
        "run_chunked_pipeline",
        return_value={"ok": True},
    ) as prepare, patch.object(
        project_main,
        "create_validation_report",
        return_value="validation.xlsx",
    ) as validation, patch.object(
        project_main,
        "run_ctr_ml",
        return_value=predictions,
    ) as ml, patch.object(
        project_main,
        "run_ctr_opportunities",
    ) as opportunities, patch.object(
        project_main,
        "run_ctr_performance",
    ) as performance:

        execution.attach_mock(prepare, "prepare")
        execution.attach_mock(validation, "validation")
        execution.attach_mock(ml, "ml")
        execution.attach_mock(opportunities, "opportunities")
        execution.attach_mock(performance, "performance")

        project_main.main()

    prepare.assert_called_once_with(
        dataset_type="pages",
        save=project_main.SAVE_OUTPUT,
        overwrite=project_main.OVERWRITE,
    )

    validation.assert_called_once_with(
        [{"ok": True}]
    )

    ml.assert_called_once_with(
        user_settings=user,
    )

    opportunities.assert_called_once_with(
        device_csv_paths=[],
        user_settings=user,
        ml_predictions=predictions,
    )

    performance.assert_called_once_with(
        user_settings=user,
        ml_predictions=predictions,
    )

    # Verify both reports receive the same prediction object.
    assert (
        opportunities.call_args.kwargs["ml_predictions"]
        is predictions
    )

    assert (
        performance.call_args.kwargs["ml_predictions"]
        is predictions
    )

    # Verify the complete execution order.
    assert [
        call[0] for call in execution.mock_calls
    ] == [
        "prepare",
        "validation",
        "ml",
        "opportunities",
        "performance",
    ]


# Prevent validation, ML execution, and reports after preparation failure.
def test_main_does_not_run_reports_if_preparation_fails():

    user = UserSettings(
        30,
        True,
        True,
        True,
        True,
        True,
    )

    with patch.object(
        project_main,
        "load_user_settings",
        return_value=user,
    ), patch.object(
        project_main,
        "run_chunked_pipeline",
        side_effect=RuntimeError("bad data"),
    ) as prepare, patch.object(
        project_main,
        "create_validation_report",
    ) as validation, patch.object(
        project_main,
        "run_ctr_ml",
    ) as ml, patch.object(
        project_main,
        "run_ctr_opportunities",
    ) as opportunities, patch.object(
        project_main,
        "run_ctr_performance",
    ) as performance:

        with pytest.raises(
            RuntimeError,
            match="bad data",
        ):

            project_main.main()

    prepare.assert_called_once()

    validation.assert_not_called()
    ml.assert_not_called()
    opportunities.assert_not_called()
    performance.assert_not_called()