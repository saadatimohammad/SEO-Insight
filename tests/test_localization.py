"""Validate report translation catalogs and localized formatting."""

from datetime import date, datetime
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

    assert {"en", "fa", "de"}.issubset(available_languages())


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
        ("de", "ltr", False),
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
        ("fa", "82 از 2٬359"),
        ("de", "82 von 2.359"),
    ],
)
def test_translation_formatting(language, expected):

    translator = Translator(language)

    assert translator(
        "common.count_of_total",
        count=82,
        total=2359,
    ) == expected


# Verify language-specific thousands separators.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "1,234,567"),
        ("fa", "1٬234٬567"),
        ("de", "1.234.567"),
    ],
)
def test_integer_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_number(
        1234567,
        precision=0,
    ) == expected


# Verify language-specific decimal separators.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "3.75"),
        ("fa", "3٫75"),
        ("de", "3,75"),
    ],
)
def test_decimal_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_number(
        3.75,
        precision=2,
    ) == expected


# Verify combined thousands and decimal separators.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "1,234.56"),
        ("fa", "1٬234٫56"),
        ("de", "1.234,56"),
    ],
)
def test_grouped_decimal_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_number(
        1234.56,
        precision=2,
    ) == expected


# Verify numeric formatting without thousands grouping.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "1234.56"),
        ("fa", "1234٫56"),
        ("de", "1234,56"),
    ],
)
def test_number_formatting_without_grouping(language, expected):

    translator = Translator(language)

    assert translator.format_number(
        1234.56,
        precision=2,
        grouping=False,
    ) == expected


# Verify formatting of negative numeric values.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "-1,234.50"),
        ("fa", "-1٬234٫50"),
        ("de", "-1.234,50"),
    ],
)
def test_negative_number_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_number(
        -1234.5,
        precision=2,
    ) == expected


# Verify formatting of zero values.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "0.0"),
        ("fa", "0٫0"),
        ("de", "0,0"),
    ],
)
def test_zero_number_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_number(
        0,
        precision=1,
    ) == expected


# Verify language-specific percentage formatting.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "3.7%"),
        ("fa", "3٫7٪"),
        ("de", "3,7 %"),
    ],
)
def test_percentage_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_percent(
        0.037,
        precision=1,
    ) == expected


# Verify formatting of negative percentages.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "-3.7%"),
        ("fa", "-3٫7٪"),
        ("de", "-3,7 %"),
    ],
)
def test_negative_percentage_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_percent(
        -0.037,
        precision=1,
    ) == expected


# Verify formatting of zero percentages.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "0.0%"),
        ("fa", "0٫0٪"),
        ("de", "0,0 %"),
    ],
)
def test_zero_percentage_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_percent(
        0,
        precision=1,
    ) == expected


# Verify formatting of complete percentage coverage.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "100.0%"),
        ("fa", "100٫0٪"),
        ("de", "100,0 %"),
    ],
)
def test_full_percentage_formatting(language, expected):

    translator = Translator(language)

    assert translator.format_percent(
        1,
        precision=1,
    ) == expected


# Verify language-specific Gregorian date formatting.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "2026-09-30"),
        ("fa", "2026/09/30"),
        ("de", "30.09.2026"),
    ],
)
@pytest.mark.parametrize(
    "value",
    [
        date(2026, 9, 30),
        datetime(2026, 9, 30, 12, 30),
        "2026-09-30",
    ],
)
def test_date_formatting(language, expected, value):

    translator = Translator(language)

    assert translator.format_date(value) == expected


# Verify formatting of missing date values.
@pytest.mark.parametrize("language", available_languages())
def test_missing_date_formatting(language):

    translator = Translator(language)

    assert translator.format_date(None) == translator(
        "common.not_available"
    )


# Verify that invalid date strings raise an error.
@pytest.mark.parametrize("language", available_languages())
def test_invalid_date_string(language):

    translator = Translator(language)

    with pytest.raises(ValueError):
        translator.format_date("invalid-date")


# Verify that unsupported date types raise an error.
@pytest.mark.parametrize("language", available_languages())
def test_invalid_date_type(language):

    translator = Translator(language)

    with pytest.raises(TypeError):
        translator.format_date(20260930)


# Verify language-specific Python date format definitions.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "%Y-%m-%d"),
        ("fa", "%Y/%m/%d"),
        ("de", "%d.%m.%Y"),
    ],
)
def test_date_format_definition(language, expected):

    translator = Translator(language)

    assert translator.date_format == expected


# Verify language-specific Excel date format definitions.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "yyyy-mm-dd"),
        ("fa", "yyyy/mm/dd"),
        ("de", "dd.mm.yyyy"),
    ],
)
def test_excel_date_format_definition(language, expected):

    translator = Translator(language)

    assert translator.excel_date_format == expected


# Verify localized date-range translation.
@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "2026-09-01 - 2026-09-30"),
        ("fa", None),
        ("de", "01.09.2026 bis 30.09.2026"),
    ],
)
def test_date_range_formatting(language, expected):

    translator = Translator(language)

    start = translator.format_date("2026-09-01")
    end = translator.format_date("2026-09-30")

    result = translator(
        "common.date_range",
        start=start,
        end=end,
    )

    assert start in result
    assert end in result

    if expected is not None:
        assert result == expected


# Verify that numeric text formatting preserves source values.
@pytest.mark.parametrize("language", available_languages())
def test_numeric_source_values_preserved(language):

    translator = Translator(language)

    integer_value = 1234567
    decimal_value = 1234.56789
    percentage_value = 0.03712345

    formatted_integer = translator.format_number(
        integer_value
    )

    formatted_decimal = translator.format_number(
        decimal_value,
        precision=2,
    )

    formatted_percentage = translator.format_percent(
        percentage_value,
        precision=1,
    )

    assert isinstance(formatted_integer, str)
    assert isinstance(formatted_decimal, str)
    assert isinstance(formatted_percentage, str)

    assert isinstance(integer_value, int)
    assert isinstance(decimal_value, float)
    assert isinstance(percentage_value, float)

    assert integer_value == 1234567
    assert decimal_value == 1234.56789
    assert percentage_value == 0.03712345


# Verify that date formatting preserves the source date.
@pytest.mark.parametrize("language", available_languages())
def test_date_source_value_preserved(language):

    translator = Translator(language)

    source_date = date(2026, 9, 30)

    formatted_date = translator.format_date(source_date)

    assert isinstance(formatted_date, str)
    assert isinstance(source_date, date)
    assert source_date == date(2026, 9, 30)


# Verify that missing translation keys raise an error.
def test_missing_translation_key():

    with pytest.raises(KeyError):
        Translator("en")("unknown.translation.key")