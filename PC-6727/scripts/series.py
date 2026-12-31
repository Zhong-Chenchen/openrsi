"""Read the authors' 2016 files without importing their Python modules."""
from __future__ import annotations

import base64
import csv
import io
import json
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np

SRC = Path('.cache/sources')
RESULTS = Path('results')
MODELS = ('L2', 'L', 'G1', 'G', 'P')
EU = ['cinema_seats', 'cinema_attendance', 'museum_visitors', 'theaters', 'libraries']
UK = {'income': 'Income', 'train': 'Train', 'patents': 'Patents'}
with Path('evidence/table1.csv').open() as f:
    TABLE = {row['series']: row for row in csv.DictReader(f)}


@dataclass(frozen=True)
class Cities:
    key: np.ndarray
    x: np.ndarray
    y: np.ndarray

    def select(self, index):
        return Cities(self.key[index], self.x[index], self.y[index])

    def positive(self):
        return self.select(self.y > 0)


@lru_cache(maxsize=2)
def archive(recent=False):
    name = 'scaling.zip' if recent else 'scaling16.zip'
    expected = ('2bda743805d41a692e4698665c9c442253391781f35041df00f49a31be94bcaf' if recent
                else 'b80bf55f705491ca0cd1de3be1309166e8169154cc82fc133b95b7543280c13b')
    path = SRC / name
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Unexpected archive digest for {path}')
    return ZipFile(path)


def read(name, recent=False):
    z = archive(recent)
    prefix = z.namelist()[0] + ('data/' if recent else '')
    return z.read(prefix + name)


def contents(name):
    obj = json.loads((SRC / name).read_text())
    if obj['encoding'] != 'base64':
        raise ValueError(f'Expected a GitHub contents API object in {name}')
    data = base64.b64decode(obj['content'])
    if len(data) != obj['size']:
        raise ValueError(f'Incomplete file {name}')
    return data


def paper_roads():
    """Recover the subset accepted by the released quote-sensitive reader."""
    for line in read('usa/metropolitan-miles.csv').decode().splitlines():
        label, x, y = next(csv.reader([line]))
        if '-' in (x.strip(), y.strip()):
            continue
        if not line.startswith('"'):
            if label != 'Conway':
                raise ValueError(label)
            continue
        yield label, int(x.replace(',', '')), float(y.replace(',', ''))


def tabular(name):
    if name.startswith('uk_'):
        text = read('uk/raw_data/SumsP50D14F30.txt').decode()
        for row in csv.DictReader(io.StringIO(text), delimiter='\t'):
            yield row['ClusterID'], int(float(row['AllPeople'])), float(row[UK[name[3:]]])
        return
    if name.startswith('eurostat_'):
        number = EU.index(name.removeprefix('eurostat_')) + 1
        path = f'eurostat/EUROSTAT_culture{number}_pop_2011'
    else:
        path = {'usa_gdp': 'usa/USmetro_gdp_pop_2013', 'ocde_gdp': 'oecd/OECD_gdp_pop_2010',
                'ocde_patents': 'oecd/OECD_patents_pop_2008'}[name]
    rows = csv.reader(io.StringIO(read(path).decode()), delimiter='\t')
    next(rows)
    for label, x, y in rows:
        yield label, int(x), float(y)


def brazil(name):
    field = name.split('_')[1]
    tag = 'GDP' if field == 'gdp' else field
    data = json.loads(read(f'brazil/json/data-{tag}2010.json'))
    for key, row in data.items():
        yield key, row['population'], row[field]


def paper(name):
    if name == 'usa_miles':
        rows = paper_roads()
    elif name.startswith('brazil_'):
        rows = brazil(name)
    else:
        rows = tabular(name)
    keys, x, y = zip(*sorted(rows, key=lambda item: (item[1], item[2], item[0])))
    data = Cities(np.array(keys), np.array(x, float), np.array(y, float))
    if not (np.all(data.x > 0) and np.all(data.y >= 0)):
        raise ValueError(name)
    return data


def write_rows(path, rows):
    rows = list(rows)
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def inventory():
    for name, ref in TABLE.items():
        d = paper(name)
        pos = d.positive()
        x = np.log(pos.x)
        b = np.dot(x - x.mean(), np.log(pos.y)) / np.sum((x - x.mean()) ** 2)
        yield dict(series=name, n_file=len(d.x), n_zero=(d.y == 0).sum(), n_pos=len(x),
                   n_pos_paper=ref['n'], noninteger=(d.y != np.round(d.y)).sum(),
                   min_pos=pos.y.min(), total_y=d.y.sum(), ln2=b, ln2_paper=ref['L2'],
                   diff=b - float(ref['L2']))


if __name__ == '__main__':
    rows = list(inventory())
    write_rows(RESULTS / 'inventory.csv', rows)
    print((RESULTS / 'inventory.csv').read_text(), end='')
    assert all(r['n_pos'] == int(r['n_pos_paper']) for r in rows)
