"""Verify end-user overrides reach the CTR report runners."""

from unittest.mock import Mock, sentinel

import pandas as pd
import pytest

import main as project_main
import run_ctr_opportunities as opportunities
import run_ctr_performance as performance

from config.settings import load_config

from src.user_inputs import UserSettings

from src.reporting.definitions.ctr_performance import PERCENT


# Provide non-default end-user settings.
@pytest.fixture
def user_settings():

    return UserSettings(
        analysis_period_days=30,
        run_ctr_opportunities=True,
        run_ctr_performance=True,
        export_ctr_excel=True,
        export_ctr_csv=False,
        export_performance_excel=True,
        report_language="de",
        minimum_potential_clicks_absolute=75,
        minimum_potential_clicks_ratio=0.003,
        minimum_ctr_improvement=0.015,
    )


# Isolate report execution from production datasets and configuration.
@pytest.fixture
def runner_environment(tmp_path, monkeypatch):

    config = load_config()

    config.setdefault("reporting", {})[
        "report_language"
    ] = "en"

    config["ctr_opportunities"].update({
        "minimum_potential_clicks_absolute": 25,
        "minimum_potential_clicks_ratio": 0.001,
        "minimum_ctr_improvement": 0.005,
    })

    monkeypatch.setattr(
        "config.settings.load_config",
        lambda: config,
    )

    source = tmp_path / "pages_clean.csv"
    source.touch()

    datasets = {
        "pages": {
            "cleaned_path": source,
        },
    }

    for runner in (opportunities, performance):

        monkeypatch.setattr(
            runner,
            "PROJECT_ROOT",
            tmp_path,
        )

        monkeypatch.setattr(
            runner,
            "DATASETS",
            datasets,
        )

    monkeypatch.setattr(
        pd,
        "read_csv",
        Mock(return_value=pd.DataFrame()),
    )

    return tmp_path


# Verify the opportunity runner forwards all configured thresholds.
@pytest.mark.parametrize("standalone", [False, True])
def test_opportunities_receive_overrides(
    monkeypatch,
    user_settings,
    runner_environment,
    standalone,
):

    analysis = pd.DataFrame({
        "historical_expected_ctr": [0.03],
        "ml_expected_ctr": [0.04],
        "page_type": ["article"],
        "minimum_potential_clicks": [75],
        "statistical_eligible": [True],
        "historical_eligible": [True],
        "ml_eligible": [True],
        "estimation_method": ["Machine Learning"],
        "potential_clicks": [100.0],
    })

    monkeypatch.setattr(
        opportunities,
        "filter_urls",
        Mock(return_value=(
            pd.DataFrame(),
            {
                "retained_rows": 1,
                "input_rows": 1,
                "excluded_by_reason": {},
                "canonical_key_collisions": 0,
            },
        )),
    )

    monkeypatch.setattr(
        opportunities,
        "analyze_ctr_opportunities",
        Mock(return_value=analysis),
    )

    monkeypatch.setattr(
        opportunities,
        "attach_ml_predictions",
        Mock(return_value=analysis),
    )

    combine = Mock(return_value=analysis)

    monkeypatch.setattr(
        opportunities,
        "combine_ctr_estimates",
        combine,
    )

    select = Mock(return_value=(analysis, analysis))

    monkeypatch.setattr(
        opportunities,
        "select_opportunities",
        select,
    )

    monkeypatch.setattr(
        opportunities,
        "build_summary",
        Mock(return_value={
            "selected_potential_clicks": 100.0,
            "analyzed_pages": 1,
            "eligible_pages": 1,
            "selected_pages": 1,
        }),
    )

    writer = Mock()

    monkeypatch.setattr(
        opportunities,
        "write_ctr_workbook",
        writer,
    )

    ml = Mock(return_value=sentinel.predictions)

    monkeypatch.setattr(
        opportunities,
        "run_ctr_ml",
        ml,
    )

    loader = Mock(return_value=user_settings)

    monkeypatch.setattr(
        "src.user_inputs.load_user_settings",
        loader,
    )

    opportunities.main(
        device_csv_paths=[],
        user_settings=None if standalone else user_settings,
        ml_predictions=None if standalone else sentinel.predictions,
    )

    kwargs = combine.call_args.kwargs

    assert kwargs["absolute_threshold"] == 75
    assert kwargs["relative_threshold"] == pytest.approx(0.003)
    assert kwargs["minimum_ctr_improvement"] == pytest.approx(0.015)

    combine.assert_called_once()

    writer.assert_called_once()

    assert writer.call_args.args[4] == "de"

    # Preserve the all-eligible-opportunities policy.
    assert select.call_args.args[1] is None

    if standalone:

        loader.assert_called_once_with(
            runner_environment / "User_Inputs.xlsx"
        )

        ml.assert_called_once_with(
            user_settings=user_settings,
        )

    else:

        loader.assert_not_called()
        ml.assert_not_called()


# Verify the performance runner forwards the selected language.
@pytest.mark.parametrize("standalone", [False, True])
def test_performance_receives_language_override(
    monkeypatch,
    user_settings,
    runner_environment,
    standalone,
):

    report = pd.DataFrame({
        field: [0.02]
        for field in PERCENT
    })

    report["Historical Expected CTR"] = 0.03
    report["ML Expected CTR"] = 0.04

    monkeypatch.setattr(
        performance,
        "analyze_ctr_performance",
        Mock(return_value=report),
    )

    monkeypatch.setattr(
        performance,
        "attach_ml_predictions",
        Mock(return_value=report),
    )

    exporter = Mock()

    exporter_factory = Mock(
        return_value=exporter,
    )

    monkeypatch.setattr(
        performance,
        "ExcelExporter",
        exporter_factory,
    )

    for name in (
        "localized_definition",
        "localized_records",
        "localized_glossary",
        "write_performance_glossary",
    ):

        monkeypatch.setattr(
            performance,
            name,
            Mock(),
        )

    ml = Mock(return_value=sentinel.predictions)

    monkeypatch.setattr(
        performance,
        "run_ctr_ml",
        ml,
    )

    loader = Mock(return_value=user_settings)

    monkeypatch.setattr(
        "src.user_inputs.load_user_settings",
        loader,
    )

    performance.main(
        user_settings=None if standalone else user_settings,
        ml_predictions=None if standalone else sentinel.predictions,
    )

    exporter_factory.assert_called_once_with(
        language="de",
    )

    exporter.save.assert_called_once()

    if standalone:

        loader.assert_called_once_with(
            runner_environment / "User_Inputs.xlsx"
        )

        ml.assert_called_once_with(
            user_settings=user_settings,
        )

    else:

        loader.assert_not_called()
        ml.assert_not_called()


# Verify the main entry point shares the complete user settings.
def test_main_forwards_user_overrides(
    monkeypatch,
    user_settings,
):

    monkeypatch.setattr(
        project_main,
        "load_user_settings",
        Mock(return_value=user_settings),
    )

    monkeypatch.setattr(
        project_main,
        "run_chunked_pipeline",
        Mock(return_value={"ok": True}),
    )

    monkeypatch.setattr(
        project_main,
        "create_validation_report",
        Mock(),
    )

    monkeypatch.setattr(
        project_main,
        "run_ctr_ml",
        Mock(return_value=sentinel.predictions),
    )

    opportunities_runner = Mock()
    performance_runner = Mock()

    monkeypatch.setattr(
        project_main,
        "run_ctr_opportunities",
        opportunities_runner,
    )

    monkeypatch.setattr(
        project_main,
        "run_ctr_performance",
        performance_runner,
    )

    project_main.main()

    opportunities_runner.assert_called_once_with(
        device_csv_paths=[],
        user_settings=user_settings,
        ml_predictions=sentinel.predictions,
    )

    performance_runner.assert_called_once_with(
        user_settings=user_settings,
        ml_predictions=sentinel.predictions,
    )

    for runner in (
        opportunities_runner,
        performance_runner,
    ):

        received = runner.call_args.kwargs["user_settings"]

        assert received is user_settings
        assert received.report_language == "de"
        assert received.minimum_potential_clicks_absolute == 75
        assert received.minimum_potential_clicks_ratio == 0.003
        assert received.minimum_ctr_improvement == 0.015
