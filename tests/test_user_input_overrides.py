"""Validate end-user configuration overrides."""

from copy import deepcopy

import pytest
from openpyxl import Workbook

from config.settings import (
    get_effective_config,
    get_report_language,
)

from src.user_inputs import (
    UserSettings,
    InputValidationError,
    load_user_settings,
)


BASE_INPUTS = {
    "analysis_period_days": 30,
    "run_ctr_opportunities_analysis": "Yes",
    "run_ctr_performance_analysis": "Yes",
    "export_ctr_opportunities_excel": "Yes",
    "export_ctr_opportunities_csv": "Yes",
    "export_ctr_performance_excel": "Yes",
}


OVERRIDE_INPUTS = {
    "report_language": "de",
    "minimum_potential_clicks_absolute": 50,
    "minimum_potential_clicks_ratio": 0.002,
    "minimum_ctr_improvement": 0.01,
}


# Create an independent workbook for each test.
def create_workbook(tmp_path, overrides=None):

    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Input Parameters"

    sheet.append([
        "Parameter",
        "Value",
        "Description",
    ])

    inputs = BASE_INPUTS.copy()

    if overrides is not None:
        inputs.update(overrides)

    for name, value in inputs.items():

        sheet.append([name, value, ""])

        if name in (
            "minimum_potential_clicks_ratio",
            "minimum_ctr_improvement",
        ):
            sheet.cell(
                row=sheet.max_row,
                column=2,
            ).number_format = "0.0%"

    path = tmp_path / "User_Inputs.xlsx"

    workbook.save(path)
    workbook.close()

    return path


# Provide independent developer configuration.
@pytest.fixture
def developer_config():

    return {
        "reporting": {
            "report_language": "en",
        },
        "ctr_opportunities": {
            "minimum_potential_clicks_absolute": 25,
            "minimum_potential_clicks_ratio": 0.001,
            "minimum_ctr_improvement": 0.005,
            "minimum_effective_peers": 3,
            "minimum_historical_impressions": 10,
            "page_type_patterns": {
                "article": ["/blog/"],
            },
        },
        "machine_learning": {
            "random_state": 42,
            "train_ratio": 0.70,
            "validation_ratio": 0.15,
        },
        "database": {
            "engine": "mysql",
        },
    }


# Verify all four overrides are read correctly.
def test_read_all_overrides(tmp_path):

    path = create_workbook(
        tmp_path,
        OVERRIDE_INPUTS,
    )

    user = load_user_settings(path)

    assert user.report_language == "de"
    assert user.minimum_potential_clicks_absolute == 50
    assert user.minimum_potential_clicks_ratio == pytest.approx(0.002)
    assert user.minimum_ctr_improvement == pytest.approx(0.01)


# Verify installed languages and normalization.
@pytest.mark.parametrize(
    "raw, expected",
    [
        ("en", "en"),
        ("de", "de"),
        ("fa", "fa"),
        ("EN", "en"),
        ("DE", "de"),
        ("FA", "fa"),
        (" fa ", "fa"),
    ],
)
def test_valid_report_languages(tmp_path, raw, expected):

    path = create_workbook(
        tmp_path,
        {"report_language": raw},
    )

    user = load_user_settings(path)

    assert user.report_language == expected


# Reject invalid or unavailable report languages.
@pytest.mark.parametrize(
    "raw",
    [
        "123",
        "../fa",
        "English",
        "zzzzzzzz",
        123,
        "en-US",
    ],
)
def test_invalid_report_languages(tmp_path, raw):

    path = create_workbook(
        tmp_path,
        {"report_language": raw},
    )

    with pytest.raises(
        InputValidationError,
        match="report_language",
    ):
        load_user_settings(path)


# Accept positive integer click thresholds.
@pytest.mark.parametrize(
    "raw, expected",
    [
        (1, 1),
        (25, 25),
        (50, 50),
        (1000, 1000),
        ("75", 75),
    ],
)
def test_valid_absolute_threshold(tmp_path, raw, expected):

    path = create_workbook(
        tmp_path,
        {"minimum_potential_clicks_absolute": raw},
    )

    user = load_user_settings(path)

    assert user.minimum_potential_clicks_absolute == expected


# Reject invalid absolute click thresholds.
@pytest.mark.parametrize(
    "raw",
    [
        0,
        -1,
        2.5,
        "abc",
        "NaN",
        "inf",
    ],
)
def test_invalid_absolute_threshold(tmp_path, raw):

    path = create_workbook(
        tmp_path,
        {"minimum_potential_clicks_absolute": raw},
    )

    with pytest.raises(
        InputValidationError,
        match="minimum_potential_clicks_absolute",
    ):
        load_user_settings(path)


# Accept native Excel ratios and explicit percentage strings.
@pytest.mark.parametrize(
    "raw, expected",
    [
        (0.001, 0.001),
        (0.01, 0.01),
        (1, 1.0),
        ("0.1%", 0.001),
        ("1%", 0.01),
        ("100%", 1.0),
    ],
)
def test_valid_relative_threshold(tmp_path, raw, expected):

    path = create_workbook(
        tmp_path,
        {"minimum_potential_clicks_ratio": raw},
    )

    user = load_user_settings(path)

    assert user.minimum_potential_clicks_ratio == pytest.approx(
        expected
    )


# Reject invalid relative click thresholds.
@pytest.mark.parametrize(
    "raw",
    [
        0,
        -0.01,
        1.01,
        "0%",
        "-1%",
        "101%",
        "abc",
        "NaN",
        "inf",
        "-inf",
    ],
)
def test_invalid_relative_threshold(tmp_path, raw):

    path = create_workbook(
        tmp_path,
        {"minimum_potential_clicks_ratio": raw},
    )

    with pytest.raises(
        InputValidationError,
        match="minimum_potential_clicks_ratio",
    ):
        load_user_settings(path)


# Accept zero and valid CTR improvement thresholds.
@pytest.mark.parametrize(
    "raw, expected",
    [
        (0, 0.0),
        (0.005, 0.005),
        (0.01, 0.01),
        (1, 1.0),
        ("0%", 0.0),
        ("0.5%", 0.005),
        ("1%", 0.01),
        ("100%", 1.0),
    ],
)
def test_valid_ctr_improvement(tmp_path, raw, expected):

    path = create_workbook(
        tmp_path,
        {"minimum_ctr_improvement": raw},
    )

    user = load_user_settings(path)

    assert user.minimum_ctr_improvement == pytest.approx(
        expected
    )


# Reject invalid CTR improvement thresholds.
@pytest.mark.parametrize(
    "raw",
    [
        -0.01,
        1.01,
        "-1%",
        "101%",
        "abc",
        "NaN",
        "inf",
        "-inf",
    ],
)
def test_invalid_ctr_improvement(tmp_path, raw):

    path = create_workbook(
        tmp_path,
        {"minimum_ctr_improvement": raw},
    )

    with pytest.raises(
        InputValidationError,
        match="minimum_ctr_improvement",
    ):
        load_user_settings(path)


# Preserve compatibility with older workbooks.
def test_legacy_workbook(tmp_path):

    path = create_workbook(tmp_path)

    user = load_user_settings(path)

    assert user.report_language is None
    assert user.minimum_potential_clicks_absolute is None
    assert user.minimum_potential_clicks_ratio is None
    assert user.minimum_ctr_improvement is None


# Treat blank optional cells as missing overrides.
@pytest.mark.parametrize("blank", [None, "", "   "])
def test_blank_optional_parameters(tmp_path, blank):

    path = create_workbook(
        tmp_path,
        {
            name: blank
            for name in OVERRIDE_INPUTS
        },
    )

    user = load_user_settings(path)

    assert user.report_language is None
    assert user.minimum_potential_clicks_absolute is None
    assert user.minimum_potential_clicks_ratio is None
    assert user.minimum_ctr_improvement is None


# Give explicit workbook values priority over TOML defaults.
def test_workbook_override_precedence(
    tmp_path,
    developer_config,
):

    path = create_workbook(
        tmp_path,
        OVERRIDE_INPUTS,
    )

    user = load_user_settings(path)

    effective = get_effective_config(
        user_settings=user,
        config=developer_config,
    )

    settings = effective["ctr_opportunities"]

    assert get_report_language(effective) == "de"
    assert settings["minimum_potential_clicks_absolute"] == 50
    assert settings["minimum_potential_clicks_ratio"] == pytest.approx(0.002)
    assert settings["minimum_ctr_improvement"] == pytest.approx(0.01)


# Fall back to developer configuration when overrides are absent.
def test_configuration_fallback(
    tmp_path,
    developer_config,
):

    path = create_workbook(tmp_path)

    user = load_user_settings(path)

    effective = get_effective_config(
        user_settings=user,
        config=developer_config,
    )

    assert effective == developer_config


# Apply only explicitly supplied overrides.
def test_partial_override(
    tmp_path,
    developer_config,
):

    path = create_workbook(
        tmp_path,
        {"report_language": "fa"},
    )

    user = load_user_settings(path)

    effective = get_effective_config(
        user_settings=user,
        config=developer_config,
    )

    assert get_report_language(effective) == "fa"

    assert (
        effective["ctr_opportunities"]
        == developer_config["ctr_opportunities"]
    )


# Preserve zero as an explicit CTR improvement override.
def test_zero_override(
    tmp_path,
    developer_config,
):

    path = create_workbook(
        tmp_path,
        {"minimum_ctr_improvement": 0},
    )

    user = load_user_settings(path)

    effective = get_effective_config(
        user_settings=user,
        config=developer_config,
    )

    assert (
        effective["ctr_opportunities"]["minimum_ctr_improvement"]
        == 0
    )


# Preserve developer-owned settings.
def test_preserve_developer_settings(
    tmp_path,
    developer_config,
):

    path = create_workbook(
        tmp_path,
        OVERRIDE_INPUTS,
    )

    user = load_user_settings(path)

    effective = get_effective_config(
        user_settings=user,
        config=developer_config,
    )

    assert (
        effective["machine_learning"]
        == developer_config["machine_learning"]
    )

    assert (
        effective["database"]
        == developer_config["database"]
    )

    for name in (
        "minimum_effective_peers",
        "minimum_historical_impressions",
        "page_type_patterns",
    ):

        assert (
            effective["ctr_opportunities"][name]
            == developer_config["ctr_opportunities"][name]
        )


# Prevent modification of the original developer configuration.
def test_original_configuration_unchanged(
    tmp_path,
    developer_config,
):

    original = deepcopy(developer_config)

    path = create_workbook(
        tmp_path,
        OVERRIDE_INPUTS,
    )

    user = load_user_settings(path)

    get_effective_config(
        user_settings=user,
        config=developer_config,
    )

    assert developer_config == original


# Prevent shared nested configuration references.
def test_effective_configuration_is_independent(
    developer_config,
):

    effective = get_effective_config(
        config=developer_config,
    )

    effective["machine_learning"]["random_state"] = 100

    assert developer_config["machine_learning"]["random_state"] == 42


# Preserve compatibility with existing UserSettings constructors.
def test_legacy_user_settings_constructor():

    user = UserSettings(
        30,
        True,
        True,
        True,
        True,
        True,
    )

    assert user.report_language is None
    assert user.minimum_potential_clicks_absolute is None
    assert user.minimum_potential_clicks_ratio is None
    assert user.minimum_ctr_improvement is None


# Preserve legacy language configuration fallback.
def test_legacy_language_fallback():

    config = {
        "ctr_opportunities": {
            "report_language": "fa",
        },
    }

    effective = get_effective_config(
        config=config,
    )

    assert get_report_language(effective) == "fa"


# Give the workbook language priority over legacy configuration.
def test_override_legacy_language(tmp_path):

    path = create_workbook(
        tmp_path,
        {"report_language": "de"},
    )

    user = load_user_settings(path)

    config = {
        "ctr_opportunities": {
            "report_language": "fa",
        },
    }

    effective = get_effective_config(
        user_settings=user,
        config=config,
    )

    assert get_report_language(effective) == "de"
