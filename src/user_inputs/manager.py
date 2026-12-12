"""Single entry point for end-user inputs; analysis modules never open Excel."""

from dataclasses import dataclass
from pathlib import Path
import math
import zipfile
import xml.etree.ElementTree as ET


NS = {
    'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'p': 'http://schemas.openxmlformats.org/package/2006/relationships',
}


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

    # Optional end-user overrides.
    report_language: str | None = None
    minimum_potential_clicks_absolute: int | None = None
    minimum_potential_clicks_ratio: float | None = None
    minimum_ctr_improvement: float | None = None


# Read the workbook using only the Python standard library.
def _read_inputs(path):

    with zipfile.ZipFile(path) as z:

        workbook = ET.fromstring(
            z.read('xl/workbook.xml')
        )

        rels = ET.fromstring(
            z.read('xl/_rels/workbook.xml.rels')
        )

        mapping = {
            r.attrib['Id']: r.attrib['Target']
            for r in rels
        }

        sheet = next(
            (
                s
                for s in workbook.findall('x:sheets/x:sheet', NS)
                if s.attrib.get('name') == 'Input Parameters'
            ),
            None,
        )

        if sheet is None:
            raise InputValidationError(
                'Missing sheet: Input Parameters'
            )

        target = mapping[
            sheet.attrib['{%s}id' % NS['r']]
        ].lstrip('/')

        if not target.startswith('xl/'):
            target = 'xl/' + target

        strings = []

        if 'xl/sharedStrings.xml' in z.namelist():

            root = ET.fromstring(
                z.read('xl/sharedStrings.xml')
            )

            strings = [
                ''.join(
                    t.text or ''
                    for t in si.findall('.//x:t', NS)
                )
                for si in root.findall('x:si', NS)
            ]

        root = ET.fromstring(z.read(target))

        entries = []

        for row in root.findall('.//x:sheetData/x:row', NS):

            cells = {}

            for cell in row.findall('x:c', NS):

                col = ''.join(
                    c for c in cell.attrib['r']
                    if c.isalpha()
                )

                val = cell.find('x:v', NS)
                inline = cell.find('x:is', NS)

                if val is not None:

                    raw = val.text or ''

                    cells[col] = (
                        strings[int(raw)]
                        if cell.attrib.get('t') == 's'
                        else raw
                    )

                elif inline is not None:

                    cells[col] = ''.join(
                        t.text or ''
                        for t in inline.findall('.//x:t', NS)
                    )

            if (
                cells.get('A', '').strip()
                and cells.get('A') != 'Parameter'
            ):

                entries.append(
                    (
                        cells.get('A', '').strip(),
                        cells.get('B', '').strip(),
                    )
                )

        return entries


# Map public workbook names to stable internal fields.
PUBLIC_TO_INTERNAL = {
    'analysis_period_days': 'analysis_period_days',
    'run_ctr_opportunities_analysis': 'run_ctr_opportunities',
    'run_ctr_performance_analysis': 'run_ctr_performance',
    'export_ctr_opportunities_excel': 'export_ctr_excel',
    'export_ctr_opportunities_csv': 'export_ctr_csv',
    'export_ctr_performance_excel': 'export_performance_excel',
    'report_language': 'report_language',
    'minimum_potential_clicks_absolute': 'minimum_potential_clicks_absolute',
    'minimum_potential_clicks_ratio': 'minimum_potential_clicks_ratio',
    'minimum_ctr_improvement': 'minimum_ctr_improvement',
}


BOOLEAN_PARAMETERS = (
    'run_ctr_opportunities_analysis',
    'run_ctr_performance_analysis',
    'export_ctr_opportunities_excel',
    'export_ctr_opportunities_csv',
    'export_ctr_performance_excel',
)


REQUIRED_PARAMETERS = (
    'analysis_period_days',
    *BOOLEAN_PARAMETERS,
)


OPTIONAL_PARAMETERS = (
    'report_language',
    'minimum_potential_clicks_absolute',
    'minimum_potential_clicks_ratio',
    'minimum_ctr_improvement',
)


PARAMETERS = tuple(PUBLIC_TO_INTERNAL)


# Parse Excel percentage values or explicit percentage strings.
def _parse_ratio(raw, name, allow_zero=True):

    try:

        if raw.endswith('%'):
            value = float(raw[:-1].strip()) / 100
        else:
            value = float(raw)

    except (ValueError, OverflowError) as exc:

        raise ValueError(
            f'{name} must be a valid percentage'
        ) from exc

    if (
        not math.isfinite(value)
        or not 0 <= value <= 1
        or (not allow_zero and value == 0)
    ):

        minimum = '0%' if allow_zero else 'greater than 0%'

        raise ValueError(
            f'{name} must be between {minimum} and 100%'
        )

    return value


# Validate optional end-user overrides.
def _parse_optional_parameter(name, raw):

    if not raw:
        return None

    if name == 'report_language':

        from src.presentation.localization import (
            normalize_language,
            available_languages,
        )

        language = normalize_language(raw)

        if language not in available_languages():

            raise ValueError(
                f'Report language is not installed: {language}'
            )

        return language

    if name == 'minimum_potential_clicks_absolute':

        try:
            value = int(raw)

        except ValueError as exc:

            raise ValueError(
                f'{name} must be a positive integer'
            ) from exc

        if value < 1:

            raise ValueError(
                f'{name} must be a positive integer'
            )

        return value

    if name == 'minimum_potential_clicks_ratio':

        return _parse_ratio(
            raw,
            name,
            allow_zero=False,
        )

    if name == 'minimum_ctr_improvement':

        return _parse_ratio(
            raw,
            name,
            allow_zero=True,
        )

    raise ValueError(
        f'Unsupported optional parameter: {name}'
    )


# Load and validate all end-user settings.
def load_user_settings(path):

    path = Path(path)

    if not path.is_file():

        raise InputValidationError(
            f'User input file not found: {path}'
        )

    try:
        entries = _read_inputs(path)

    except InputValidationError:
        raise

    except (
        OSError,
        KeyError,
        ValueError,
        zipfile.BadZipFile,
        ET.ParseError,
    ) as exc:

        raise InputValidationError(
            f'Cannot read User_Inputs.xlsx: {exc}'
        ) from exc

    errors = []
    values = {}

    for name, value in entries:

        if name in values:
            errors.append(f'Duplicate parameter: {name}')

        elif name not in PARAMETERS:
            errors.append(f'Unknown parameter: {name}')

        else:
            values[name] = value

    # Preserve compatibility with older input workbooks.
    for name in REQUIRED_PARAMETERS:

        if name not in values:
            errors.append(f'Missing parameter: {name}')

    parsed = {}

    # Validate the analysis period.
    if 'analysis_period_days' in values:

        try:

            value = int(values['analysis_period_days'])

            if not 7 <= value <= 90:
                raise ValueError()

            parsed['analysis_period_days'] = value

        except ValueError:

            errors.append(
                'analysis_period_days must be an integer from 7 to 90'
            )

    # Validate report selection and export options.
    for name in BOOLEAN_PARAMETERS:

        if name in values:

            val = values[name].strip().lower()

            if val not in ('yes', 'no'):

                errors.append(
                    f'{name} must be Yes or No'
                )

            else:

                parsed[PUBLIC_TO_INTERNAL[name]] = (
                    val == 'yes'
                )

    # Validate optional configuration overrides.
    for name in OPTIONAL_PARAMETERS:

        if name in values:

            try:

                parsed[PUBLIC_TO_INTERNAL[name]] = (
                    _parse_optional_parameter(
                        name,
                        values[name],
                    )
                )

            except ValueError as exc:

                errors.append(
                    f'{name}: {exc}'
                )

    # Validate dependencies between reports and exports.
    if (
        not errors
        and parsed['run_ctr_opportunities']
        and not (
            parsed['export_ctr_excel']
            or parsed['export_ctr_csv']
        )
    ):

        errors.append(
            'CTR Opportunities is enabled but both CTR outputs are disabled'
        )

    if (
        not errors
        and parsed['run_ctr_performance']
        and not parsed['export_performance_excel']
    ):

        errors.append(
            'CTR Performance is enabled but its Excel output is disabled'
        )

    if errors:

        raise InputValidationError(
            'Invalid Input Parameters:\n - '
            + '\n - '.join(errors)
        )

    return UserSettings(**parsed)
