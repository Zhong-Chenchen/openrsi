"""Check the author sampler against FHWA and build explicit, dated location proxies.

Run from PC-6727 with Python 3.10+ and Poppler pdftotext. All joins on the location
side use only names, states, and explicitly reviewed aliases, never x or y.
"""
import base64
import csv
from collections import Counter
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import re
from statistics import median
import subprocess
import unicodedata
from zipfile import ZipFile

HERE = Path('audit_roads')
CACHE = Path('.cache/audit_roads')
AUTHOR_ZIP = Path('.cache/sources/scaling16.zip')
AUTHOR_SHA = 'b80bf55f705491ca0cd1de3be1309166e8169154cc82fc133b95b7543280c13b'
FHWA_SHA = '10a511645c8703e8a9a2835033b40caa64905980aa48830ebec16f7bef3e901e'
# The numbers in the August 2002 correction are read as checks, never substituted for x.
CORRECTED = {'Denver--Aurora, CO': 1984889, 'Fort Collins, CO': 206757,
             'Holland, MI': 91921, 'San Francisco--Oakland, CA': 3228605}


def key(name):
    text = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    return re.sub('[^a-z0-9]', '', text.lower())


def numeric(text):
    text = text.strip().replace(',', '')
    return None if text == '-' else int(text)


def source_rows():
    assert sha256(AUTHOR_ZIP.read_bytes()).hexdigest() == AUTHOR_SHA
    with ZipFile(AUTHOR_ZIP) as data:
        folder = data.namelist()[0] + 'usa/'
        lines = data.read(folder + 'metropolitan-miles.csv').decode().splitlines()
        assert sha256(data.read(folder + 'raw_data/hm71.xls')).hexdigest() == (
            'fbf1dc2622945c8fe9600127c672db130831f69a79079e0099aeaeb564c56e67')
    rows = []
    for line in lines:
        name, population, miles = next(csv.reader([line]))
        assert line.startswith('"') or name == 'Conway'
        rows.append((name, numeric(population), numeric(miles)))
    assert len(rows) == 484
    return rows


def read_fhwa(year):
    """The first 9 numeric fields are population, seven mileage classes and total.

    The following 8 are the same road classes and total for daily travel.
    Keep hyphens as None, even in component columns, and literal zeros as zeros.
    """
    pdf = CACHE / ('hm71.pdf' if year == 2013 else f'hm71-{year}.pdf')
    text = subprocess.check_output(['pdftotext', '-layout', str(pdf), '-'], text=True)
    assert f'URBANIZED AREAS - {year}' in text
    if year == 2013:
        assert sha256(pdf.read_bytes()).hexdigest() == FHWA_SHA
        assert '2010 Census population used. 2010 data used for Puerto Rico.' in text
    table = []
    for line in text.splitlines():
        fields = line.rsplit(None, 17)
        if len(fields) == 18 and all(re.fullmatch(r'[0-9,-]+', t) for t in fields[1:]):
            table.append((fields[0].strip(), *map(numeric, fields[1:])))
    assert table[-1][0] == 'TOTAL' and table[-1][1] == 196417727
    if year == 2013:
        assert table[-1][9] == 950448
    return table[:-1]


def compare_fhwa(rows):
    before, current, after = (read_fhwa(year) for year in (2012, 2013, 2014))
    assert len(before) == 469 and len(current) == len(after) == 484
    assert rows == [(r[0], r[1], r[9]) for r in current]
    assert [r[:2] for r in current] == [r[:2] for r in after]
    # Check alignment before comparing miles. The 2012 PDF truncates CA at the edge.
    exceptions = {
        'Minneapolis--St. Paul, MN - WI': 'Minneapolis--St. Paul, MN--WI',
        'Atascadero--El Paso de Robles (Paso Robles), C': 'Atascadero--El Paso de Robles (Paso Robles), CA',
    }
    assert [(exceptions.get(r[0], r[0]), r[1]) for r in before] == [r[:2] for r in current[:469]]
    assert all(r[1] is None for r in current[469:])
    panel = []
    for a, b, c in zip(before, current, after):
        if b[9] is None or b[0] == 'Conway':
            continue
        row = {'key': b[0], 'x': b[1]}
        for year, r in zip((2012, 2013, 2014), (a, b, c)):
            row[f'miles_{year}'] = r[9]
            row[f'local_miles_{year}'] = r[8]
            row[f'local_dvmt_thousands_{year}'] = r[16]
        panel.append(row)
    assert len(panel) == 459
    write_csv('adjacent.csv', panel)
    pr = [r for r in panel if r['key'].endswith(', PR')]
    positive = [r for r in panel if r['miles_2012'] and r['miles_2014']]
    jumps = {}
    for r in positive:
        a, b, c = (r[f'miles_{year}'] for year in (2012, 2013, 2014))
        if b > 2 * max(a, c) or 2 * b < min(a, c):
            jumps[r['key']] = [a, b, c]
    return {
        'row_sum_miles': sum(r[9] for r in current if r[9] is not None),
        'printed_total_miles': 950448,
        'paper_miles': sum(r['miles_2013'] for r in panel),
        'paper_no_local_miles_value': [r['key'] for r in panel if r['local_miles_2013'] is None],
        'PR_equals_2012': sum(r['miles_2013'] == r['miles_2012'] for r in pr),
        'PR_equals_2014': sum(r['miles_2013'] == r['miles_2014'] for r in pr),
        'positive_in_all_three': len(positive),
        '2013_over_twice_or_below_half_of_both_neighbors': jumps,
        'adjacent_sha256': sha256((CACHE / 'adjacent.csv').read_bytes()).hexdigest(),
    }


def hanford():
    record, = json.loads((CACHE / 'hanford_place.json').read_text())['features']
    place = record['attributes']
    assert (place['GEOID10'], place['NAMELSAD10'], place['stusps'].strip()) == (
        '0631960', 'Hanford city', 'CA')
    assert place['DP0010001'] == 53967
    return {'place_GEOID10': place['GEOID10'], 'place_DP0010001': place['DP0010001'],
            'urbanized_area_2000_corrected': 69639, 'urbanized_area_2010': 87941}


def write_csv(filename, rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = CACHE / filename
    content = buf.getvalue().encode()
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f'Existing {filename} differs from this reconstruction')
        return
    path.write_bytes(content)


def population_table(text):
    entries = re.findall(r'^(.+?)\.{2,} +([0-9,]+)$', text, re.M)
    values = {}
    for name, count in entries:
        ascii_name = re.sub(r'\[([a-z])(?:acute|uml)\]', r'\1', name)
        assert key(ascii_name) not in values
        values[key(ascii_name)] = numeric(count)
    return values


def populations():
    raw = (CACHE / 'qual2000.html').read_text()
    assert 'Brooksville, FL, was Spring Hill, FL.' in raw
    original = population_table(raw)
    assert len(original) == 465
    # The notice interleaves city and state names for this one area.
    original[key('Weirton--Steubenville, WV--OH--PA')] = original.pop(
        key('Weirton, WV--Steubenville, OH-PA'))
    aug = ' '.join((CACHE / 'corr2000-aug.html').read_text().split())
    nov = ' '.join((CACHE / 'corr2000-nov.html').read_text().split())
    for name, new in CORRECTED.items():
        assert f'{name} {original[key(name)]:,}' in aug and f'{name} {new:,}' in aug
    assert 'Hanford, CA 69,639' in aug and 'Cumberland, MD-WV-PA 52,115' in nov
    ua, uc = (CACHE / 'qual2010.html').read_text().split('B. List of Urban Clusters', 1)
    newer = population_table(ua)
    assert len(newer) == 497 and newer[key('Hanford, CA')] == 87941
    for name, count in [('Danville, VA--NC', 49344), ('Galveston, TX', 44022)]:
        assert re.search(re.escape(name) + r'\.+ +' + f'{count:,}', uc)
    return original, newer


def points(year):
    out = {}
    for kind, category, count in [('ua', 'U', 497), ('uc', 'C', 3)]:
        response = json.loads((CACHE / f'{kind}10_{year}.json').read_text())
        assert not response.get('exceededTransferLimit') and len(response['features']) == count
        for row in response['features']:
            attr = row['attributes']
            code = attr['UACE10']
            assert code not in out and attr['UATYP10'] == category
            out[code] = attr
    return out


def km(first, second):
    a, b, c, d = map(math.radians, (*first, *second))
    h = math.sin((a-c)/2)**2 + math.cos(a) * math.cos(c) * math.sin((b-d)/2)**2
    return 12742.0176 * math.asin(math.sqrt(h))


def point_values(attributes):
    lat, lon = (float(attributes[field]) for field in ('INTPTLAT10', 'INTPTLON10'))
    assert 17 < lat < 72 and -170 < lon < -64
    return lat, lon


def match(rows):
    old, new = populations()
    primary = points(2019)
    alternate = points(2017)
    middle = points('2018v8')
    assert primary.keys() == alternate.keys() == middle.keys()
    names = {}
    for code, feature in primary.items():
        assert all(feature[k] == alternate[code][k] == middle[code][k] for k in ('UACE10', 'NAME10', 'UATYP10'))
        if feature['UATYP10'] == 'U':
            names[key(feature['NAME10'])] = code
    assert len(names) == 497
    # The 2010 printed list includes IN for Danville IL. TIGER drops IN; VA is separate.
    assert new.keys() - names.keys() == {key('Danville, IL--IN')}
    assert names.keys() - new.keys() == {key('Danville, IL')}
    with (HERE / 'aliases.csv').open() as f:
        aliases = {a['source_label']: a for a in csv.DictReader(f)}
    assert len(aliases) == 50
    paired = []
    for index, (name, x, y) in enumerate(rows, start=1):
        if x is None or y is None or name == 'Conway':
            continue
        if key(name) in names:
            code = names[key(name)]
            basis = 'normalized_label'
        else:
            alias = aliases.pop(name)
            code = alias['uace10']
            assert primary[code]['NAME10'] == alias['target_label']
            states = set(re.findall(r'\b[A-Z]{2}\b', name))
            assert states.intersection(re.findall(r'\b[A-Z]{2}\b', alias['target_label']))
            basis = 'reviewed_urbanized' if primary[code]['UATYP10'] == 'U' else 'reviewed_cluster'
        label = primary[code]['NAME10']
        if old.get(key(name)) == x:
            vintage = '2000_initial_revised' if name in CORRECTED else '2000_initial'
        elif new.get(key(label)) == x:
            vintage = '2010'
        else:
            assert (name, x, y) == ('Hanford, CA', 53967, 690)
            vintage = 'unresolved'
        p19 = point_values(primary[code])
        p17 = point_values(alternate[code])
        paired.append(dict(key=name, x=x, y=y, lat=p19[0], lon=p19[1], lat17=p17[0], lon17=p17[1],
                           uace10=code, name10=label, location_match=basis, population_match=vintage,
                           source_row=index, distance_km=round(km(p19, p17), 6)))
    assert not aliases
    assert len(paired) == len({a['key'] for a in paired}) == len({a['uace10'] for a in paired}) == 459
    for lat, lon in [('lat', 'lon'), ('lat17', 'lon17')]:
        assert len({(r[lat], r[lon]) for r in paired}) == len(paired)
    paired = sorted(paired, key=lambda r: (r['x'], r['y'], r['key']))
    points_check = {
        'same_2017_2018': sum(alternate[r['uace10']] == middle[r['uace10']] for r in paired),
        'same_2018_2019': sum(middle[r['uace10']] == primary[r['uace10']] for r in paired),
    }
    return paired, points_check


def place_check(rows):
    """Check the 50 aliases against named places in a separate 2010 Census Places layer."""
    by_id = {}
    for i in (1, 2, 3):
        response = json.loads((CACHE / f'verifyplaces{i}.json').read_text())
        assert not response.get('exceededTransferLimit')
        for record in response['features']:
            fields = record['attributes']
            assert fields['GEOID10'] not in by_id
            by_id[fields['GEOID10']] = fields
    assert len(by_id) == 130
    lookup = {r['key']: r for r in rows}
    gaps = []
    with (HERE / 'aliases.csv').open() as f:
        for alias in csv.DictReader(f):
            code = alias['place_geoid10']
            place = by_id[code]
            name = alias['source_label']
            lead = name.split(',')[0].split('--')[0]
            if lead == 'Twin River-Hightstown':
                lead = 'Twin Rivers'
            assert place['NAMELSAD10'] == alias['place_name10'] and lead in place['NAMELSAD10']
            state = name.split(', ')[1][:2]
            if code == '7228824':
                assert state == 'PR' and place['NAMELSAD10'] == 'Florida zona urbana'
                assert place['stusps'] is None
            else:
                assert place['stusps'].strip() == state
            target = lookup[name]
            p19 = target['lat'], target['lon']
            p17 = target['lat17'], target['lon17']
            gaps.append((km(point_values(place), p19), km(point_values(place), p17), name))
    assert len(gaps) == 50
    glens = by_id['3629333']
    assert glens['NAMELSAD10'] == 'Glens Falls city' and glens['stusps'].strip() == 'NY'
    summary = {
        'n': len(gaps),
        'median_km_to_2019': round(median(d[0] for d in gaps), 6),
        'maximum_km_to_2019': round(max(d[0] for d in gaps), 6),
        'maximum_km_to_2017': round(max(d[1] for d in gaps), 6),
        'furthest_2019': max(gaps)[2],
    }
    return summary, point_values(glens)


def prior_check(data, source, glens_city):
    """Compare existing proxies on the shared sample only after matching the new locations."""
    path = Path('.cache/sources/api8638-usa_roads_2013.csv.json')
    reference = base64.b64decode(json.loads(path.read_text())['content'])
    assert sha256(reference).hexdigest() == 'cae7e2bf1fce7b50e69ccd662be5e72d3ee5ca5feabf6fa96bc6c4a0b9eaa7c5'
    original = {(key(r['key'].split(',')[0]), r['x'], r['y']): r for r in data}
    assert len(original) == len(data)
    no_x = {key(name.split(',')[0]): miles for name, x, miles in source if x is None}
    unmatched = {}
    offsets = {}
    glens = {}
    for row in csv.DictReader(io.StringIO(reference.decode())):
        name = key(row['city'])
        pair = float(row['pop']), float(row['miles'])
        match = original.get((name, *pair))
        if match is None:
            assert pair == (50058, 388) and name in no_x
            unmatched[row['city']] = no_x[name]
            continue
        label = match['key']
        assert label not in offsets
        old = float(row['lat']), float(row['lon'])
        p19 = match['lat'], match['lon']
        p17 = match['lat17'], match['lon17']
        offsets[label] = km(p19, old)
        if label == 'Glens Falls, NY':
            glens = {'prior_to_2019_UA_km': round(km(old, p19), 6),
                     'prior_to_2017_UA_km': round(km(old, p17), 6),
                     'prior_to_2010_city_km': round(km(old, glens_city), 6),
                     '2019_UA_to_2010_city_km': round(km(p19, glens_city), 6)}
    assert len(offsets) == 333 and len(unmatched) == 5 and glens
    return {
        'label_and_pair_matches': len(offsets),
        'unmatched_using_Fond_du_Lac_values_original_miles': unmatched,
        'median_km_to_2019': round(median(offsets.values()), 6),
        'within_10km': sum(d <= 10 for d in offsets.values()),
        'over_50km': [name for name, d in offsets.items() if d > 50],
        'Glens_Falls': glens,
    }


def main():
    raw = source_rows()
    checks = compare_fhwa(raw)
    data, points_check = match(raw)
    place_summary, glens = place_check(data)
    write_csv('roads459.csv', data)
    result = {
        'FHWA_2013_name_population_miles_exact': len(raw),
        'missing_population': sum(x is None for _, x, _ in raw),
        'missing_miles': sum(y is None for _, _, y in raw),
        'usable_but_unquoted': [r for r in raw if r[0] == 'Conway'],
        'paper_rows': len(data),
        'mileage_check': checks,
        'Hanford_numeric_coincidence': hanford(),
        '2018_internal_point_agreement': points_check,
        'alias_place_check': place_summary,
        'PCR_8638_check': prior_check(data, raw, glens),
        'population_match': Counter(r['population_match'] for r in data),
        'location_match': Counter(r['location_match'] for r in data),
        'non_initial_population': {r['key']: r['x'] for r in data if not r['population_match'].startswith('2000')},
        'PR_rows': sum(r['key'].endswith(', PR') for r in data),
        'distinct_locations_each_version': len(data),
        'internal_point_displacement_km_2017_2019': {
            'identical': sum(r['distance_km'] == 0 for r in data),
            'over_10': sum(r['distance_km'] > 10 for r in data),
            'largest_five': sorted([(r['distance_km'], r['key']) for r in data], reverse=True)[:5]},
        'csv_sha256': sha256((CACHE / 'roads459.csv').read_bytes()).hexdigest(),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
