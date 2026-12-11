"""Validate shared report language configuration."""

import pytest

from config.settings import get_report_language


# Verify the shared report language configuration.
@pytest.mark.parametrize("language", ["en", "fa"])
def test_shared_report_language(language):

    config = {
        "reporting": {
            "report_language": language,
        },
    }

    assert get_report_language(config) == language


# Verify backward compatibility with legacy configuration.
def test_legacy_report_language():

    config = {
        "ctr_opportunities": {
            "report_language": "fa",
        },
    }

    assert get_report_language(config) == "fa"


# Verify that shared configuration takes precedence.
def test_shared_language_precedence():

    config = {
        "reporting": {
            "report_language": "en",
        },
        "ctr_opportunities": {
            "report_language": "fa",
        },
    }

    assert get_report_language(config) == "en"


# Verify the default language when no setting is supplied.
def test_default_report_language():

    assert get_report_language({}) == "en"


# Verify legacy fallback when the shared language is missing.
def test_missing_shared_language():

    config = {
        "reporting": {},
        "ctr_opportunities": {
            "report_language": "fa",
        },
    }

    assert get_report_language(config) == "fa"


# Verify normalization of uppercase language codes.
def test_report_language_normalization():

    config = {
        "reporting": {
            "report_language": "FA",
        },
    }

    assert get_report_language(config) == "fa"


# Verify rejection of invalid language codes.
@pytest.mark.parametrize(
    "language",
    ["", "123", "../fa", None, 123, True],
)
def test_invalid_report_language(language):

    config = {
        "reporting": {
            "report_language": language,
        },
    }

    with pytest.raises(ValueError):
        get_report_language(config)


# Verify rejection of languages that are not installed.
def test_uninstalled_report_language():

    config = {
        "reporting": {
            "report_language": "zzzzzzzz",
        },
    }

    with pytest.raises(ValueError, match="not installed"):
        get_report_language(config)