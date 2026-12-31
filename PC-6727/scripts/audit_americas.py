"""Link the 2016 snapshot and the underlying source tables to PCR-8638 by value."""
import csv
import io
import json
from collections import Counter
from decimal import Decimal
from hashlib import sha256

import numpy as np

from series import Cities, RESULTS, SRC, contents, paper, read

BR_FILES = {'pop': 'population-1996-2012.dat', 'aids': 'aids-1996-2012.dat',
            'ext': 'externalCauses-1996-2012.dat', 'gdp': 'gdp-2000-2012.dat'}


def other(name):
    return contents('api8638-' + name + '.json')


def ref_rows(name):
    return list(csv.DictReader(io.StringIO(other(name).decode())))


def tabnet(data):
    rows = csv.reader(io.StringIO(data.decode('utf8')), delimiter=';')
    column = next(rows).index('2010')
    values = {}
    unknown = Decimal(0)
    total = None
    for row in rows:
        if not row or row == ['&']:
            continue
        label, v = row[0], row[column].replace(',', '.')
        y = Decimal(0) if v == '-' else Decimal(v)
        if label == 'Total':
            total = y
            continue
        key = label.split()[0]
        assert len(key) == 6 and key.isdigit() and key not in values
        if key.endswith('0000'):
            unknown += y
        else:
            values[key] = y
    assert sum(values.values()) + unknown == total
    return values, unknown, total


def brazil():
    # Only the census defines the frame. Missing AIDS rows are accounted for separately.
    raw = {}
    overview = {}
    for col, name in BR_FILES.items():
        path = 'brazil/raw_data/' + name
        values, unknown, total = tabnet(read(path))
        assert (values, unknown, total) == tabnet(read(path, True))
        raw[col] = values
        overview[col] = dict(unknown=float(unknown), total=float(total), raw_non_uf_rows=len(values))
    keys = sorted(k for k, x in raw['pop'].items() if x > 0)
    base = set(keys)
    reference = ref_rows('brazil_2010.csv')
    ref = {r['code6']: r for r in reference}
    assert base == set(ref) and len(reference) == len(ref) == 5565
    tbl = list(csv.DictReader((SRC / 'br-coords-via-cdn.csv').open()))
    geo = {r['codigo_ibge'][:-1]: r for r in tbl}
    assert len(geo) == len(tbl) and base <= set(geo)
    coords = np.array([[float(geo[k]['latitude']), float(geo[k]['longitude'])] for k in keys])
    assert np.array_equal(coords, [[float(ref[k]['lat']), float(ref[k]['lon'])] for k in keys])
    data = {}
    for col, lookup in raw.items():
        assert all(v == 0 for k, v in lookup.items() if k not in base)
        if col != 'aids':
            assert base <= set(lookup)
        else:
            assert all((k in lookup) == bool(int(ref[k]['in_aids_dat'])) for k in keys)
        y = np.array([float(lookup.get(k, 0)) for k in keys])
        assert np.array_equal(y, [float(ref[k][col]) for k in keys])
        data[col] = y
        overview[col].update(n_observed_rows=len(base & set(lookup)), zero_observed=sum(
            lookup[k] == 0 for k in base & set(lookup)), n_absent=len(base - set(lookup)),
            municipal_sum=float(sum(lookup.values())), zeros_after_join=int((y == 0).sum()))
    for col, label in [('ext', 'externalCauses'), ('aids', 'aids'), ('gdp', 'gdp')]:
        archived = paper(f'brazil_{label}_2010')
        expected = {k: (raw['pop'][k], int(v)) for k, v in raw[col].items() if k in base}
        assert {k: (int(x), int(y)) for k, x, y in zip(archived.key, archived.x, archived.y)} == expected
        assert np.all(archived.y == np.floor(archived.y))
        if col == 'gdp':
            overview[col]['loss_by_truncation'] = float(sum(raw[col].values()) - int(archived.y.sum()))
    data['in_file'] = np.array([k in raw['aids'] for k in keys])
    data['key'] = np.array(keys)
    data['coordinates'] = coords
    return data, overview


def americas_hashes():
    expected = json.loads(other('data_manifest.json'))['raw_sha256']
    paths = ['brazil/raw_data/' + v for v in BR_FILES.values()]
    paths += ['usa/' + f for f in ('USmetro_gdp_pop_2013', 'USA-locations.csv', 'miles-location.csv')]
    digests = {p.split('/')[-1]: sha256(read(p, True)).hexdigest() for p in paths}
    digests['municipios_ibge.csv'] = sha256((SRC / 'br-coords-via-cdn.csv').read_bytes()).hexdigest()
    for key in digests:
        assert digests[key] == expected[key], key
    return digests


def check_gdp_sources(old):
    """Rejoin the two historical CSV exports by their original MSA labels."""
    gdp_csv = read('usa/raw_data/US_metro_gdp_2013.csv').decode()
    pop_csv = read('usa/raw_data/US_metro_pop_2013.csv').decode()
    gdp_rows = list(csv.reader(io.StringIO(gdp_csv)))
    pop_rows = list(csv.reader(io.StringIO(pop_csv)))
    assert gdp_rows[4][2] == pop_rows[3][3] == '2013'
    suffix = ' (Metropolitan Statistical Area)'
    gdp = {r[1].removesuffix(suffix).strip(): int(r[2]) for r in gdp_rows
           if len(r) == 3 and r[1].endswith(suffix)}
    population = {r[0].removesuffix(' Metro Area').strip(): int(r[3].replace(',', ''))
                  for r in pop_rows if r and r[0].endswith(' Metro Area')}
    assert len(gdp) == len(old) == 381 and len(population) == 388
    assert all(k.endswith(', PR') for k in set(population) - set(gdp))
    matched = {k.replace(' ', '_'): (population[k], y) for k, y in gdp.items()}
    assert matched == {k: (int(x), float(y)) for k, x, y in old}
    assert sum(gdp.values()) == int(gdp_rows[5][2])
    assert sum(population[k] for k in gdp) == int(pop_rows[6][3].replace(',', ''))
    return dict(gdp_total=sum(gdp.values()), pop_total=sum(population[k] for k in gdp),
                unmatched_pr=len(population) - len(gdp))


def us_gdp():
    newer = list(csv.reader(io.StringIO(read('usa/USmetro_gdp_pop_2013', True).decode()), delimiter='\t'))[1:]
    old = list(csv.reader(io.StringIO(read('usa/USmetro_gdp_pop_2013').decode()), delimiter='\t'))[1:]
    assert all(a[1:] == b[1:] for a, b in zip(old, newer, strict=True))
    totals = check_gdp_sources(old)
    changed = sum(a[0] != b[0] for a, b in zip(old, newer))
    lookup = {r[0].strip(): (float(r[-2]), float(r[-1])) for r in
              csv.reader(io.StringIO(read('usa/USA-locations.csv', True).decode()))}
    reference = ref_rows('usa_gdp_2013.csv')
    assert len(newer) == len(lookup) == len(reference) == 381
    output = []
    for (label, x, y), row in zip(newer, reference):
        lat, lon = lookup[label.replace('_', ' ').strip()]
        assert (label, int(x), float(y), lat, lon) == (
            row['city'], int(row['pop']), float(row['gdp_musd']), float(row['lat']), float(row['lon']))
        output.append((label, int(x), float(y), lat, lon))
    key, x, y, lat, lon = map(np.array, zip(*output))
    loc = np.column_stack((lat, lon))
    return Cities(key, x.astype(float), y), loc, dict(n=len(x), renamed=changed,
        unique_coordinates=len(np.unique(loc, axis=0)), zero=int((y == 0).sum()), **totals)


def us_roads():
    raw = list(csv.reader(io.StringIO(read('usa/metropolitan-miles.csv').decode())))
    pairs = Counter((int(x.replace(',', '')), float(y.replace(',', ''))) for _, x, y in raw
                    if x.strip() != '-' and y.strip() != '-')
    subset = paper('usa_miles')
    assert pairs - Counter(zip(subset.x, subset.y)) == Counter({(65277, 640): 1})
    geo = []
    for line in read('usa/miles-location.csv', True).decode().splitlines():
        label, x, y, lat, lon = line.rsplit(',', 4)
        geo.append((label.strip(), float(x), float(y), float(lat.replace('[', '')), float(lon.replace(']', ''))))
    ref = ref_rows('usa_roads_2013.csv')
    assert geo == [(r['city'], float(r['pop']), float(r['miles']), float(r['lat']), float(r['lon'])) for r in ref]
    counts = Counter((r[1], r[2]) for r in geo)
    overlap = counts & Counter(zip(subset.x, subset.y))
    repeated = [name for name, x, y, *_ in geo if counts[x, y] > 1]
    assert counts[50058, 388] == len(repeated) == 6
    return dict(raw=len(raw), absent_x=sum(x.strip() == '-' for _, x, _ in raw),
                absent_y=sum(y.strip() == '-' for _, _, y in raw), usable=pairs.total(),
                paper=len(subset.x), omitted_valid='Conway', pcr8638=len(ref),
                common_xy_multiplicity=overlap.total(), duplicate_50058_388=repeated)


if __name__ == '__main__':
    output = {'sha256_matching_8638': americas_hashes(), 'brazil': brazil()[1],
              'usa_gdp': us_gdp()[2], 'usa_miles': us_roads()}
    message = json.dumps(output, indent=2)
    print(message)
    (RESULTS / 'americas.json').write_text(message + '\n')
