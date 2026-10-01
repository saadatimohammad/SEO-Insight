import json
from pathlib import Path

TRANSLATIONS_DIR = Path(__file__).resolve().parent / "translations"


# Load any installed report language, defaulting to English.
def load_translations(language="en"):
    if not isinstance(language, str) or not language.isalpha() or not 2 <= len(language) <= 8:
        raise ValueError("Invalid report language code.")
    path = TRANSLATIONS_DIR / f"{language.lower()}.json"
    if not path.is_file():
        raise ValueError(f"Translation file not installed for language: {language}")
    with path.open(encoding="utf-8") as source:
        return json.load(source)
