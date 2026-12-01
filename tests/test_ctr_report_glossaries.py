from openpyxl import load_workbook

from src.reporting.definitions.ctr_performance import (
    FIELDS,
    GLOSSARY,
    glossary_sections,
)

from src.reporting.exporters.excel import (
    ExcelExporter,
    write_performance_glossary,
)


# Verify that every performance column has a complete glossary definition.
def test_every_performance_column_has_full_glossary():

    assert set(FIELDS) == set(GLOSSARY)

    assert all(
        len(GLOSSARY[k]) == 3 and all(GLOSSARY[k])
        for k in FIELDS
    )

    sections = glossary_sections()

    assert len(sections[1][1]) == len(FIELDS)


# Verify that all performance glossary fields are exported correctly.
def test_performance_glossary_is_exportable(tmp_path):

    writer = ExcelExporter()

    write_performance_glossary(
        writer,
        glossary_sections(),
    )

    path = writer.save(tmp_path / 'test.xlsx')

    wb = load_workbook(path, read_only=True)

    try:

        sheet = wb['Methodology & Glossary']

        keys = [
            row[0]
            for row in sheet.iter_rows(values_only=True)
        ]

        assert all(field in keys for field in FIELDS)

    finally:

        wb.close()


# Verify the four-column glossary structure and excluded fields.
def test_glossary_four_columns(tmp_path):

    writer = ExcelExporter()

    write_performance_glossary(
        writer,
        glossary_sections(),
    )

    path = writer.save(tmp_path / 'four_cols.xlsx')

    wb = load_workbook(path, read_only=True)

    try:

        ws = wb.active

        rows = list(ws.values)

        assert (
            'Column',
            'Meaning',
            'Calculation',
            'Interpretation',
        ) in rows

        assert 'Same-Type Rank-Matched Peer Percentile' not in FIELDS
        assert 'Evaluation Days' not in FIELDS

    finally:

        wb.close()