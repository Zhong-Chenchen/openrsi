"""Read only the municipal aggregates in the two arXiv workbooks and IBGE tables."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

CACHE = Path('.cache/literature')
RESULTS = Path('results')
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
WORKBOOKS = {
    'data-scaling.xlsx': '947dd17948360bb6977fa0a7333c073f11cd50300acbd7f1b8c47c7d8bea9c50',
    'data/dados_cidades_paper.xlsx': '2af32a3228c0319ff9bbf7d45e04ce01c1d3100b760a63a14c293d337cf89249',
}


def sheet(member):
    # The dimension of Completo extends to row 1048576. Read actual cells only.
    with tarfile.open(CACHE / 'mobile-src.tar.gz') as archive:
        raw = archive.extractfile(member).read()
    if sha256(raw).hexdigest() != WORKBOOKS[member]:
        raise ValueError(f'Unexpected workbook version for {member}')
    with ZipFile(BytesIO(raw)) as z:
        table = ET.fromstring(z.read('xl/sharedStrings.xml'))
        shared = [''.join(item.itertext()) for item in table]
        root = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    rows = []
    for row in root.iter(NS + 'row'):
        cells = {}
        for cell in row.iter(NS + 'c'):
            value = cell.findtext(NS + 'v')
            if not value:
                continue
            column = re.match(r'[A-Z]+', cell.attrib['r']).group()
            if cell.get('t') == 's':
                cells[column] = shared[int(value)].strip()
            else:
                cells[column] = float(value)
            if column == 'W' and cell.find(NS + 'f') is not None:
                raise ValueError('Degree must be a supplied value')
        if 'A' in cells:
            rows.append(cells)
    assert len(rows) == 101
    return rows[0], rows[1:]


def mobile():
    headers, rows = sheet('data-scaling.xlsx')
    expected = {'A': 'Code', 'B': 'City', 'E': 'Population 2010', 'I': 'Users',
                'J': 'Trips', 'M': 'GDP 2010', 'V': 'N', 'W': 'K',
                'X': 'User^0.15', 'AB': 'Numero Antenas'}
    assert all(headers[c] == label for c, label in expected.items())
    assert all(row['W'] > 0 and row['I'] > 0 and row['E'] > 0 for row in rows)
    return rows


def ibge(table, variable, year):
    entries = json.loads((CACHE / (table + '.json')).read_bytes())
    item, = [v for v in entries if v['id'] == str(variable)]
    series, = item['resultados']
    assert all(list(c['categoria']) == ['0'] for c in series['classificacoes'])
    values, names = {}, {}
    for point in series['series']:
        place = point['localidade']
        assert place['nivel']['id'] == 'N6'
        code = int(place['id'])
        assert code not in names
        names[code] = place['nome']
        value = point['serie'][str(year)]
        if value not in {'-', '..', '...', 'X'}:
            values[code] = float(value)
    return values, names
