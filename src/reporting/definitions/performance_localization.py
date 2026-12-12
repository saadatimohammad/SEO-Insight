"""Localize CTR performance report presentation."""

import re
from dataclasses import replace
from datetime import date

from src.reporting.definitions.ctr_performance import (
    definition,
    glossary_sections,
)


# Convert English report labels into translation keys.
def make_key(label):

    return re.sub(
        r'[^a-z0-9]+',
        '_',
        label.lower(),
    ).strip('_')


# Localize worksheet names and column titles.
def localized_definition(translator):

    schema = definition()

    return replace(
        schema,
        name=translator('sheets.all_pages'),
        columns=tuple(
            replace(
                column,
                title=translator(
                    f'columns.{make_key(column.title)}'
                ),
            )
            for column in schema.columns
        ),
    )


# Convert ISO date strings into native date values for Excel.
def normalize_record_date(value):

    if isinstance(value, str):

        value = value.strip()

        if not value:
            return None

        return date.fromisoformat(value)

    return value


# Localize categorical values and prepare dates for Excel export.
def localized_records(display, translator):

    records = display.to_dict('records')

    for record in records:

        # Preserve native date values and convert ISO date strings.
        for field in (
            'First Seen Date',
            'Last Seen Date',
        ):

            if field in record:

                record[field] = normalize_record_date(
                    record[field]
                )

        # Preserve original English categorical values.
        if translator.language == 'en':
            continue

        for field, namespace in (
            ('Page Type', 'page_types'),
            ('Reference Model', 'reference_models'),
        ):

            value = record.get(field)

            if isinstance(value, str) and value:

                record[field] = translator(
                    f'{namespace}.{make_key(value)}'
                )

    return records


# Localize analytical overview labels and descriptive values.
def localized_overview(rows, translator):

    result = []

    text_values = translator.translations[
        'performance'
    ]['overview_values']

    for label, value in rows:

        key = make_key(label)

        translated_label = translator(
            f'performance.overview.{key}'
        )

        if key in text_values:

            value = translator(
                f'performance.overview_values.{key}'
            )

        elif key in (
            'evaluation_start',
            'evaluation_end',
        ):

            if value is None or value in (
                '',
                'Not available',
                'No data',
            ):

                value = translator(
                    'common.not_available'
                )

            elif isinstance(value, str):

                value = translator.format_date(value)

        result.append((translated_label, value))

    return result


# Localize glossary definitions and reading notes.
def localized_dictionary(rows, namespace, translator):

    result = []

    for row in rows:

        key = make_key(row[0])

        prefix = f'performance.{namespace}.{key}'

        result.append(
            tuple(
                translator(f'{prefix}.{field}')
                for field in (
                    'title',
                    'meaning',
                    'calculation',
                    'interpretation',
                )
            )
        )

    return result


# Build localized glossary content using stable section identifiers.
def localized_glossary(
    report,
    evaluation_days,
    translator,
):

    sections = glossary_sections(
        report,
        evaluation_days,
    )

    result = []

    for heading, rows in sections:

        if heading == 'Analysis Overview':

            translated_rows = localized_overview(
                rows,
                translator,
            )

        elif heading == 'Column Dictionary':

            translated_rows = localized_dictionary(
                rows,
                'glossary',
                translator,
            )

        elif heading == 'Reading Notes':

            translated_rows = localized_dictionary(
                rows,
                'reading_notes',
                translator,
            )

        else:

            raise ValueError(
                f'Unknown performance section: {heading}'
            )

        result.append((heading, translated_rows))

    return result