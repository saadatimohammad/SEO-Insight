"""Validate localized CTR performance report content."""

import pandas as pd
import pytest

from src.presentation.localization import Translator

from src.reporting.definitions.ctr_performance import (
    definition,
    FIELDS,
)

from src.reporting.definitions.performance_localization import (
    localized_definition,
    localized_records,
    localized_glossary,
)


# Verify localized schemas preserve internal column definitions.
@pytest.mark.parametrize("language", ["en", "fa"])
def test_localized_schema(language):

    translator = Translator(language)

    original = definition()
    localized = localized_definition(translator)

    assert len(localized.columns) == 28
    assert localized.name == translator("sheets.all_pages")

    for source, target in zip(
        original.columns,
        localized.columns,
    ):

        assert source.key == target.key
        assert source.kind == target.kind
        assert source.precision == target.precision
        assert source.width == target.width


# Verify English column titles remain unchanged.
def test_english_column_titles():

    schema = localized_definition(Translator("en"))

    assert tuple(
        column.title for column in schema.columns
    ) == FIELDS


# Verify Persian column titles are translated.
def test_persian_column_titles():

    schema = localized_definition(Translator("fa"))

    assert schema.name == "تمام صفحات"
    assert schema.columns[0].title == "صفحات"


# Verify translation preserves analytical values and source data.
@pytest.mark.parametrize("language", ["en", "fa"])
def test_localized_records(language):

    display = pd.DataFrame([
        {
            "Pages": "https://example.com/blog/1",
            "Page Type": "article",
            "Reference Model": "same_type",
            "Clicks": 25,
            "Impressions": 1000,
            "CTR": 2.5,
            "Position": 5.8,
            "ML Expected CTR": 4.2,
            "Historical Expected CTR": None,
        }
    ])

    original = display.copy(deep=True)

    translator = Translator(language)

    records = localized_records(display, translator)

    assert len(records) == 1

    record = records[0]

    for field in (
        "Pages",
        "Clicks",
        "Impressions",
        "CTR",
        "Position",
        "ML Expected CTR",
        "Historical Expected CTR",
    ):

        assert record[field] == original.iloc[0][field]

    if language == "en":

        assert record["Page Type"] == "article"
        assert record["Reference Model"] == "same_type"

    else:

        assert record["Page Type"] == translator(
            "page_types.article"
        )

        assert record["Reference Model"] == translator(
            "reference_models.same_type"
        )

    pd.testing.assert_frame_equal(display, original)


# Verify complete glossary translation and numerical context.
@pytest.mark.parametrize("language", ["en", "fa"])
def test_localized_glossary(language):

    report = pd.DataFrame()

    report.attrs["site_ctr"] = 0.032
    report.attrs["min_historical_impressions"] = 10
    report.attrs["min_peer_count"] = 3

    translator = Translator(language)

    sections = dict(
        localized_glossary(report, 30, translator)
    )

    assert len(sections["Analysis Overview"]) == 16
    assert len(sections["Column Dictionary"]) == 28
    assert len(sections["Reading Notes"]) == 12

    overview = dict(sections["Analysis Overview"])

    assert overview[
        translator("performance.overview.site_ctr")
    ] == 0.032

    assert overview[
        translator("performance.overview.evaluation_days")
    ] == 30

    assert overview[
        translator(
            "performance.overview.historical_minimum_impressions"
        )
    ] == 10