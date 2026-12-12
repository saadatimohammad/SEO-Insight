"""Manage report translations and language-specific presentation settings."""

import json
import re

from datetime import date, datetime
from string import Formatter

from config.paths import PROJECT_ROOT


# Define the directory containing installed report translations.
TRANSLATIONS_DIR = (
    PROJECT_ROOT
    / "src"
    / "presentation"
    / "translations"
)

DEFAULT_LANGUAGE = "en"

RTL_LANGUAGES = frozenset({
    "fa",
    "ar",
    "he",
    "ur",
})


# Define language-specific numeric separators.
NUMBER_SEPARATORS = {
    "en": (",", "."),
    "de": (".", ","),
    "fa": ("٬", "٫"),
}


# Define language-specific Gregorian date formats.
DATE_FORMATS = {
    "en": "%Y-%m-%d",
    "de": "%d.%m.%Y",
    "fa": "%Y/%m/%d",
}


# Define language-specific Excel date formats.
EXCEL_DATE_FORMATS = {
    "en": "yyyy-mm-dd",
    "de": "dd.mm.yyyy",
    "fa": "yyyy/mm/dd",
}


# Validate and normalize a report language code.
def normalize_language(language=DEFAULT_LANGUAGE):

    if (
        not isinstance(language, str)
        or re.fullmatch(r"[a-zA-Z]{2,8}", language) is None
    ):
        raise ValueError("Invalid report language code.")

    return language.lower()


# Discover installed report translation files.
def available_languages():

    if not TRANSLATIONS_DIR.is_dir():
        return ()

    return tuple(sorted(
        path.stem
        for path in TRANSLATIONS_DIR.glob("*.json")
        if (
            path.is_file()
            and re.fullmatch(r"[a-z]{2,8}", path.stem)
        )
    ))


# Load and validate an installed report translation file.
def load_translations(language=DEFAULT_LANGUAGE):

    language = normalize_language(language)

    path = TRANSLATIONS_DIR / f"{language}.json"

    if not path.is_file():
        raise ValueError(
            f"Translation file not installed for language: {language}"
        )

    with path.open(encoding="utf-8") as source:
        translations = json.load(source)

    if not isinstance(translations, dict):
        raise ValueError(
            f"Invalid translation structure for language: {language}"
        )

    return translations


# Format numeric placeholders using language-specific separators.
class LocalizedFormatter(Formatter):

    # Initialize the formatter for the selected language.
    def __init__(self, language=DEFAULT_LANGUAGE):

        self.language = normalize_language(language)

        self.thousands_separator, self.decimal_separator = (
            NUMBER_SEPARATORS.get(
                self.language,
                NUMBER_SEPARATORS[DEFAULT_LANGUAGE],
            )
        )

    # Format numeric values without changing their underlying values.
    def format_field(self, value, format_spec):

        result = super().format_field(
            value,
            format_spec,
        )

        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
        ):
            result = result.translate(
                str.maketrans({
                    ",": self.thousands_separator,
                    ".": self.decimal_separator,
                })
            )

        return result


# Manage translations and language-specific presentation settings.
class Translator:

    # Initialize the translator for an installed language.
    def __init__(self, language=DEFAULT_LANGUAGE):

        self.language = normalize_language(language)

        self.translations = load_translations(
            self.language
        )

        self.formatter = LocalizedFormatter(
            self.language
        )

    # Determine whether the selected language uses right-to-left layout.
    @property
    def right_to_left(self):

        return self.language in RTL_LANGUAGES

    # Return the selected language's text direction.
    @property
    def direction(self):

        return "rtl" if self.right_to_left else "ltr"

    # Return the language-specific date format.
    @property
    def date_format(self):

        return DATE_FORMATS.get(
            self.language,
            DATE_FORMATS[DEFAULT_LANGUAGE],
        )

    # Return the language-specific Excel date format.
    @property
    def excel_date_format(self):

        return EXCEL_DATE_FORMATS.get(
            self.language,
            EXCEL_DATE_FORMATS[DEFAULT_LANGUAGE],
        )

    # Format a numeric value for use in report text.
    def format_number(
        self,
        value,
        precision=0,
        grouping=True,
    ):

        format_spec = (
            f",.{precision}f"
            if grouping
            else f".{precision}f"
        )

        return self.formatter.format_field(
            value,
            format_spec,
        )

    # Format a percentage proportion for use in report text.
    def format_percent(self, value, precision=1):

        result = self.formatter.format_field(
            value,
            f".{precision}%",
        )

        if self.language == "de":
            result = result.replace("%", " %")

        elif self.language == "fa":
            result = result.replace("%", "٪")

        return result

    # Format a Gregorian date without changing its calendar.
    def format_date(self, value):

        if value is None:
            return self.translate("common.not_available")

        if isinstance(value, datetime):
            value = value.date()

        elif isinstance(value, str):
            value = date.fromisoformat(value)

        if not isinstance(value, date):
            raise TypeError("Invalid report date value.")

        return value.strftime(self.date_format)

    # Retrieve a translation using a hierarchical key.
    def translate(self, key, **values):

        if not isinstance(key, str) or not key.strip():
            raise ValueError("Invalid translation key.")

        result = self.translations

        for part in key.split("."):

            if (
                not isinstance(result, dict)
                or part not in result
            ):
                raise KeyError(
                    f"Missing translation '{key}' "
                    f"for language '{self.language}'."
                )

            result = result[part]

        if not isinstance(result, str):
            raise ValueError(
                f"Translation '{key}' must be a string."
            )

        if values:
            return self.formatter.format(
                result,
                **values,
            )

        return result

    # Provide a shorter interface for retrieving translations.
    def __call__(self, key, **values):

        return self.translate(key, **values)