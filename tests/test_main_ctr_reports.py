"""Ensure the top-level entry point regenerates both CTR reports."""
from unittest.mock import patch
import main as project_main


def test_main_runs_both_ctr_reports_after_preparation():
    with patch.object(project_main, "DATASETS", {"pages": object()}), \
         patch.object(project_main, "run_chunked_pipeline", return_value={"ok": True}) as prepare, \
         patch.object(project_main, "create_validation_report", return_value="validation.xlsx") as validation, \
         patch.object(project_main, "run_ctr_opportunities") as opportunities, \
         patch.object(project_main, "run_ctr_performance") as performance:
        project_main.main()
    prepare.assert_called_once()
    validation.assert_called_once()
    opportunities.assert_called_once()
    assert opportunities.call_args.kwargs["user_settings"].analysis_period_days == 30
    performance.assert_called_once()
    assert performance.call_args.kwargs["user_settings"].analysis_period_days == 30


def test_main_does_not_run_reports_if_preparation_fails():
    import pytest
    with patch.object(project_main, "DATASETS", {"pages": object()}), \
         patch.object(project_main, "run_chunked_pipeline", side_effect=RuntimeError("bad data")), \
         patch.object(project_main, "run_ctr_opportunities") as opportunities, \
         patch.object(project_main, "run_ctr_performance") as performance:
        with pytest.raises(RuntimeError, match="bad data"):
            project_main.main()
    opportunities.assert_not_called()
    performance.assert_not_called()
