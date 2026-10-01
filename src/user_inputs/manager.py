"""Single entry point for end-user inputs; analysis modules never open Excel."""
from dataclasses import dataclass
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'p': 'http://schemas.openxmlformats.org/package/2006/relationships'}

class InputValidationError(ValueError):
    pass

@dataclass(frozen=True)
class UserSettings:
    analysis_period_days: int
    run_ctr_opportunities: bool
    run_ctr_performance: bool
    export_ctr_excel: bool
    export_ctr_csv: bool
    export_performance_excel: bool

# This deliberately uses only the standard library. No additional Excel dependency.
def _read_inputs(path):
    with zipfile.ZipFile(path) as z:
        workbook = ET.fromstring(z.read('xl/workbook.xml'))
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        mapping = {r.attrib['Id']: r.attrib['Target'] for r in rels}
        sheet = next((s for s in workbook.findall('x:sheets/x:sheet', NS)
                      if s.attrib.get('name') == 'Input Parameters'), None)
        if sheet is None:
            raise InputValidationError('Missing sheet: Input Parameters')
        target = mapping[sheet.attrib['{%s}id' % NS['r']]].lstrip('/')
        if not target.startswith('xl/'):
            target = 'xl/' + target
        strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            root = ET.fromstring(z.read('xl/sharedStrings.xml'))
            strings = [''.join(t.text or '' for t in si.findall('.//x:t', NS))
                       for si in root.findall('x:si', NS)]
        root = ET.fromstring(z.read(target))
        entries = []
        for row in root.findall('.//x:sheetData/x:row', NS):
            cells = {}
            for cell in row.findall('x:c', NS):
                col = ''.join(c for c in cell.attrib['r'] if c.isalpha())
                val = cell.find('x:v', NS)
                inline = cell.find('x:is', NS)
                if val is not None:
                    raw = val.text or ''
                    cells[col] = strings[int(raw)] if cell.attrib.get('t') == 's' else raw
                elif inline is not None:
                    cells[col] = ''.join(t.text or '' for t in inline.findall('.//x:t', NS))
            if cells.get('A', '').strip() and cells.get('A') != 'Parameter':
                entries.append((cells.get('A', '').strip(), cells.get('B', '').strip()))
        return entries

# Public workbook names map to stable internal fields. Analysis modules stay unchanged.
PUBLIC_TO_INTERNAL = {
    'analysis_period_days': 'analysis_period_days',
    'run_ctr_opportunities_analysis': 'run_ctr_opportunities',
    'run_ctr_performance_analysis': 'run_ctr_performance',
    'export_ctr_opportunities_excel': 'export_ctr_excel',
    'export_ctr_opportunities_csv': 'export_ctr_csv',
    'export_ctr_performance_excel': 'export_performance_excel',
}
PARAMETERS = tuple(PUBLIC_TO_INTERNAL)


def load_user_settings(path):
    path = Path(path)
    if not path.is_file():
        raise InputValidationError(f'User input file not found: {path}')
    try:
        entries = _read_inputs(path)
    except InputValidationError:
        raise
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        raise InputValidationError(f'Cannot read User_Inputs.xlsx: {exc}') from exc
    errors, values = [], {}
    for name, value in entries:
        if name in values:
            errors.append(f'Duplicate parameter: {name}')
        elif name not in PARAMETERS:
            errors.append(f'Unknown parameter: {name}')
        else:
            values[name] = value
    for name in PARAMETERS:
        if name not in values:
            errors.append(f'Missing parameter: {name}')
    parsed = {}
    if 'analysis_period_days' in values:
        try:
            value = int(values['analysis_period_days'])
            if not 7 <= value <= 90:
                raise ValueError()
            parsed['analysis_period_days'] = value
        except ValueError:
            errors.append('analysis_period_days must be an integer from 7 to 90')
    for name in PARAMETERS[1:]:
        if name in values:
            val = values[name].strip().lower()
            if val not in ('yes', 'no'):
                errors.append(f'{name} must be Yes or No')
            else:
                parsed[PUBLIC_TO_INTERNAL[name]] = val == 'yes'
    if not errors and parsed['run_ctr_opportunities'] and not (parsed['export_ctr_excel'] or parsed['export_ctr_csv']):
        errors.append('CTR Opportunities is enabled but both CTR outputs are disabled')
    if not errors and parsed['run_ctr_performance'] and not parsed['export_performance_excel']:
        errors.append('CTR Performance is enabled but its Excel output is disabled')
    if errors:
        raise InputValidationError('Invalid Input Parameters:\n - ' + '\n - '.join(errors))
    return UserSettings(**parsed)
