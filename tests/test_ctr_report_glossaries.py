from src.reporting.definitions.ctr_performance import FIELDS, GLOSSARY, glossary_sections
from src.reporting.exporters.excel import ExcelExporter, write_performance_glossary

def test_every_performance_column_has_full_glossary():
    assert set(FIELDS) == set(GLOSSARY)
    assert all(len(GLOSSARY[k]) == 3 and all(GLOSSARY[k]) for k in FIELDS)
    sections = glossary_sections()
    assert len(sections[1][1]) == len(FIELDS)

def test_performance_glossary_is_exportable(tmp_path):
    writer = ExcelExporter()
    write_performance_glossary(writer, glossary_sections())
    path = writer.save(tmp_path / 'test.xlsx')
    from openpyxl import load_workbook
    sheet = load_workbook(path, read_only=True)['Methodology & Glossary']
    keys = [r[0] for r in sheet.iter_rows(values_only=True)]
    assert all(field in keys for field in FIELDS)


def test_glossary_four_columns(tmp_path):
    writer = ExcelExporter()
    write_performance_glossary(writer, glossary_sections())
    from openpyxl import load_workbook
    path = writer.save(tmp_path / 'four_cols.xlsx')
    ws = load_workbook(path, read_only=True).active
    rows = list(ws.values)
    assert ('Column', 'Meaning', 'Calculation', 'Interpretation') in rows
    assert 'Same-Type Rank-Matched Peer Percentile' not in FIELDS
    assert 'Evaluation Days' not in FIELDS
