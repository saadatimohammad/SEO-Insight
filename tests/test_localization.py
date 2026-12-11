"""Validate report translation catalogs."""

from string import Formatter

import pytest

from src.presentation.localization import (
    Translator,
    available_languages,
    load_translations,
)


# Flatten nested translation dictionaries into hierarchical keys.
def flatten_translations(data, prefix=""):

    result = {}

    for key, value in data.items():

        path = f"{prefix}.{key}" if prefix else key

        if isinstance(value, dict):
            result.update(flatten_translations(value, path))
        else:
            result[path] = value

    return result


# Extract formatting placeholders and their format specifications.
def extract_placeholders(value):

    return sorted(
        (field, specification, conversion or "")
        for _, field, specification, conversion
        in Formatter().parse(value)
        if field is not None
    )


# Verify that the required languages are installed.
def test_required_languages():

    assert {"en", "fa"}.issubset(available_languages())


# Verify that all installed languages contain identical translation keys.
@pytest.mark.parametrize("language", available_languages())
def test_translation_keys(language):

    reference = flatten_translations(load_translations("en"))
    translated = flatten_translations(load_translations(language))

    assert translated.keys() == reference.keys()


# Verify that all translation values are nonempty strings.
@pytest.mark.parametrize("language", available_languages())
def test_translation_values(language):

    translations = flatten_translations(load_translations(language))

    for key, value in translations.items():

        assert isinstance(value, str), key
        assert value.strip(), key


# Verify that formatting placeholders remain unchanged.
@pytest.mark.parametrize("language", available_languages())
def test_translation_placeholders(language):

    reference = flatten_translations(load_translations("en"))
    translated = flatten_translations(load_translations(language))

    for key, value in reference.items():

        assert extract_placeholders(value) == extract_placeholders(
            translated[key]
        ), key


# Verify language-specific text direction.
@pytest.mark.parametrize(
    "language, direction, right_to_left",
    [
        ("en", "ltr", False),
        ("fa", "rtl", True),
    ],
)
def test_language_direction(language, direction, right_to_left):

    translator = Translator(language)

    assert translator.direction == direction
    assert translator.right_to_left is right_to_left


# Verify dynamic translation formatting.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "82 of 2,359"),
        ("fa", "82 از 2,359"),
    ],
)
def test_translation_formatting(language, expected):

    translator = Translator(language)

    assert translator(
        "common.count_of_total",
        count=82,
        total=2359,
    ) == expected


# Verify that missing translation keys raise an error.
def test_missing_translation_key():

    with pytest.raises(KeyError):
        Translator("en")("unknown.translation.key")