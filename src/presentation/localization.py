"""Manage report translations in source and portable executable modes."""

import json
import re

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


# Manage translations and language-specific presentation settings.
class Translator:

    # Initialize the translator for an installed language.
    def __init__(self, language=DEFAULT_LANGUAGE):

        self.language = normalize_language(language)

        self.translations = load_translations(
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
            return result.format(**values)

        return result

    # Provide a shorter interface for retrieving translations.
    def __call__(self, key, **values):

        return self.translate(key, **values)