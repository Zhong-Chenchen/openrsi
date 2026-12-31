"""Independent, deterministic checks of UK, Eurostat and OECD source tables."""

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path
from statistics import linear_regression
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ARCHIVES = {
    'scaling16.zip': '6118c7f68e4794697304f7276b80e3e40dc2623c',
    'scaling.zip': 'ccdaac18b0d1ce8a09a239353a32264f79d28ead',
}
# Transcribed from appendix A and the first column of preprint table I.
REFERENCE = {
    'uk_income': (100, 0.97),
    'uk_train': (97, 1.04),
    'uk_patents': (93, 0.99),
    'eurostat_cinema_seats': (418, 1.00),
    'eurostat_cinema_attendance': (221, 1.46),
    'eurostat_museum_visitors': (443, 1.42),
    'eurostat_theaters': (398, 0.91),
    'eurostat_libraries': (597, 0.80),
    'ocde_gdp': (275, 1.12),
    'ocde_patents': (218, 1.29),
}
EU_CULTURE = {
    'eurostat_cinema_seats': 'Number of cinema seats (total capacity)',
    'eurostat_cinema_attendance': 'Cinema attendance (per year)',
    'eurostat_museum_visitors': 'Number of museum visitors (per year)',
    'eurostat_theaters': 'Number of theatres',
    'eurostat_libraries': 'Number of public libraries (all distribution points)',
}
# Exclusions used by EUROSTAT_pop_culture_01.py, applied here by exact label.
COUNTRIES = set((
    'Belgium|Bulgaria|Czech Republic|Denmark|Germany|Estonia|Ireland|Greece|Spain|'
    'France|Italy|Cyprus|Latvia|Lithuania|Luxembourg|Hungary|Netherlands|Austria|'
    'Poland|Portugal|Romania|Slovenia|Slovakia|Finland|Sweden|United Kingdom|'
    'Turkey|Norge|Schweiz/Suisse'
).split('|'))


def unique(rows, field):
    result = {}
    for row in rows:
        key = row[field]
        assert key and key not in result, (field, key)
        result[key] = row
    return result


def read_rows(archive, path, encoding='utf-8', delimiter=','):
    with archive.open(archive.namelist()[0] + path) as fp:
        with io.TextIOWrapper(fp, encoding=encoding, newline='') as src:
            yield from csv.DictReader(src, delimiter=delimiter)


def verify_processed(archive, path, expected):
    rows = unique(read_rows(archive, path, delimiter=chr(9)), 'city')
    observed = {}
    for name, row in rows.items():
        city, population, value = row.values()
        observed[city] = int(population), float(value)
    assert observed == expected, (path, len(observed), len(expected))
    populations = [x for x, y in observed.values()]
    assert populations == sorted(populations, reverse=True), path


def uk(archive, samples):
    def read_clusters(threshold):
        path = f'uk/raw_data/SumsP{threshold}D14F30.txt'
        return unique(read_rows(archive, path, delimiter=chr(9)), 'ClusterID')

    selected = read_clusters(50)
    unfiltered = read_clusters(0)
    above = {k for k, r in unfiltered.items() if float(r['AllPeople']) > 50000}
    assert set(selected) <= above
    pop = {k: float(r['AllPeople']) for k, r in selected.items()}
    assert min(pop.values()) > 50000
    info = {
        'P0_all_rows': len(unfiltered),
        'P0_above_50000': len(above),
        'P50_cluster_ids_in_P0_above_50000': len(selected),
        'P50_different_from_P0_on_shared_ids': {
            col: sum(float(r[col]) != float(unfiltered[k][col]) for k, r in selected.items())
            for col in ('AllPeople', 'Income', 'Train', 'Patents')
        },
        'P50_fractional_populations_truncated_by_loader': sum(not x.is_integer() for x in pop.values()),
        'zero_cluster_ids': {},
    }
    for field in ('Income', 'Train', 'Patents'):
        # The archived UK loader truncates x to int and preserves real-valued y.
        data = {k: (int(pop[k]), float(r[field])) for k, r in selected.items()}
        samples['uk_' + field.lower()] = data
        info['zero_cluster_ids'][field] = sorted(int(k) for k, (x, y) in data.items() if not y)
    return info


def eurostat(archive, samples):
    def select(dataset, variables):
        folder = f'eurostat/raw_data/{dataset}/{dataset}'
        label = archive.read(archive.namelist()[0] + folder + '_Label.csv').decode('latin-1')
        assert '":","not available"' in label and '"e","estimated"' in label
        rows = {v: [] for v in variables}
        for r in read_rows(archive, folder + '_1_Data.csv', 'latin-1'):
            if r['TIME'] == '2011' and r['INDIC_UR'] in rows:
                rows[r['INDIC_UR']].append(r)
        return {v: unique(group, 'CITIES') for v, group in rows.items()}

    def in_scope(rows):
        return {k for k in rows if k not in COUNTRIES and '(greater city)' not in k}

    def values(rows):
        return {k: int(rows[k]['Value'].replace(',', '')) for k in in_scope(rows)
                if rows[k]['Value'] != ':'}

    def estimated(rows, keys):
        flags = Counter(rows[k]['Flag and Footnotes'] for k in keys)
        assert set(flags) <= {'', 'e'}
        return flags['e']

    population = 'Population on the 1st of January, total'
    px = select('urb_cpop1', [population])[population]
    x = values(px)
    outcomes = select('urb_ctour', EU_CULTURE.values())
    info = {'population_rows': len(px), 'eligible_population_labels': len(in_scope(px)),
            'numeric_population': len(x), 'by_series': {}}
    names = []
    positives = []
    for i, (series, variable) in enumerate(EU_CULTURE.items(), 1):
        py = outcomes[variable]
        y = values(py)
        matched = x.keys() & y.keys()
        assert all(k in px and px[k]['Value'] == ':' and y[k] > 0 for k in y.keys() - matched)
        data = {k.replace(' ', '_'): (x[k], y[k]) for k in sorted(matched)}
        assert len(data) == len(matched)
        verify_processed(archive, f'eurostat/EUROSTAT_culture{i}_pop_2011', data)
        samples[series] = data
        names.append(matched)
        positives.append({k for k in matched if y[k] > 0})
        info['by_series'][series] = {
            'all_y_rows': len(py), 'eligible_y_labels': len(in_scope(py)),
            'eligible_numeric_y': len(y), 'numeric_y_missing_population': sorted(y.keys() - matched),
            'numeric_x_but_no_y_row': len(x.keys() - py.keys()),
            'numeric_x_but_y_colon': len((x.keys() & py.keys()) - matched),
            'estimated_x_matched': estimated(px, matched), 'estimated_y_matched': estimated(py, matched),
            'estimated_y_zero': estimated(py, {k for k in matched if y[k] == 0}),
        }
    info['union'] = len(set.union(*names))
    info['intersection'] = len(set.intersection(*names))
    info['positive_union'] = len(set.union(*positives))
    info['positive_intersection'] = len(set.intersection(*positives))
    seats, admissions = names[:2]
    positive_seats, positive_admissions = positives[:2]
    assert admissions <= seats
    assert positive_admissions == admissions & positive_seats
    info['cinema_overlap'] = {
        'both_positive': len(positive_admissions),
        'both_zero': len(admissions - positive_admissions),
        'positive_seats_missing_admissions': len(positive_seats - admissions),
        'zero_seats_missing_admissions': len(seats - positive_seats - admissions),
        'mismatched_zero_status_on_complete_pairs': 0,
    }
    return info


def oecd(archive, samples):
    def read_metric(file, year, variable):
        rows = read_rows(archive, f'oecd/raw_data/CITIES_{file}_raw.csv', 'utf-8-sig')
        selected = unique((r for r in rows if r['Year'] == year and r['VAR'] == variable
                           and any(c.isdigit() for c in r['METRO_ID'])), 'METRO_ID')
        assert all(r['TIME'] == year and r['Flag Codes'] == '' for r in selected.values())
        return selected

    info = {}
    for key, year, code in [('gdp', '2010', 'GDP'), ('patents', '2008', 'PCT')]:
        pop = read_metric('population', year, 'POP')
        metric = read_metric(key, year, code)
        assert pop.keys() == metric.keys()
        assert all(r['Metropolitan areas'] == pop[k]['Metropolitan areas'] for k, r in metric.items())
        for r in pop.values():
            assert int(r['Value']) > 0 and r['Unit'] == 'Persons'
        missing = Counter(k[:2] for k, r in metric.items() if r['Value'] == '')
        data = {k: (int(pop[k]['Value']), float(r['Value'])) for k, r in metric.items() if r['Value'] != ''}
        by_name = {pop[k]['Metropolitan areas']: pair for k, pair in data.items()}
        assert len(by_name) == len(data)
        verify_processed(archive, f'oecd/OECD_{key}_pop_{year}', by_name)
        samples['ocde_' + key] = data
        fields = ('Variables', 'Unit', 'PowerCode', 'Reference Period')
        metadata, = {tuple(r[k] for k in fields) for r in metric.values()}
        info[key] = {'year': year, **dict(zip(fields, metadata)), 'total_metro_ids': len(pop),
                     'metro_prefixes': len({k[:2] for k in pop}), 'blank_rows_by_prefix': dict(missing),
                     'prefixes_with_both_blank_and_numeric_rows': sorted(set(missing) & {k[:2] for k in data})}
    return info


def baseline(archive, series, data):
    assert all(x > 0 and y >= 0 and math.isfinite(y) for x, y in data.values())
    pairs = sorted((x, y) for x, y in data.values() if y > 0)
    n = len(pairs)
    paper_n, printed = REFERENCE[series]
    assert n == paper_n
    x = [math.log(a) for a, b in pairs]
    y = [math.log(b) for a, b in pairs]
    beta, intercept = linear_regression(x, y)
    var = math.fsum((v - intercept - beta * u) ** 2 for u, v in zip(x, y)) / n
    nll = math.fsum(y) + n / 2 * (1 + math.log(2 * math.pi * var))
    path = f'_results/mle_LogNormalFixedDAnalysis_{series}_512_100.json'
    ref = json.loads(archive.read(archive.namelist()[0] + path))
    a, b, c, d = ref['params']
    assert d == 2 and round(b, 2) == printed
    variance = math.log1p(c)
    mu0 = math.log(a) - variance / 2
    rss = math.fsum((v - mu0 - b * u) ** 2 for u, v in zip(x, y))
    archived_nll = math.fsum(y) + n / 2 * math.log(2 * math.pi * variance) + rss / (2 * variance)
    assert abs(archived_nll - ref['-log_likelihood']) < 1e-8 and nll <= archived_nll + 1e-8
    return {
        'series': series, 'available': len(data), 'zeros': len(data) - n,
        'fractional_y': sum(not float(value).is_integer() for _, value in pairs),
        'min_positive_y': min(value for _, value in pairs), 'n_positive': n, 'appendix_n': paper_n,
        'positive_x_ties_extra_rows': n - len({a for a, _ in pairs}),
        'ln2_ols': f'{beta:.12f}', 'table_i': f'{printed:.2f}', 'ols_minus_table': f'{beta - printed:.12f}',
        'archived_beta': f'{b:.12f}', 'ols_minus_archive': f'{beta - b:.12f}',
        'ln2_nll': f'{nll:.10f}', 'archive_minus_ols_nll': f'{archived_nll - nll:.10f}',
    }


def verify_versions(older, newer):
    # Check both UK variants, both Eurostat sources and labels, the OECD raw files,
    # and the seven processed Eurostat/OECD tables. Exclude unrelated economy data.
    compared = []
    for name in older.namelist():
        path = name.split('/', 1)[1]
        if path.endswith('/') or not path.startswith(('uk/raw_data/', 'oecd/raw_data/', 'oecd/OECD_',
                'eurostat/raw_data/urb_cpop1/', 'eurostat/raw_data/urb_ctour/', 'eurostat/EUROSTAT_culture')):
            continue
        left = older.read(name)
        right = newer.read(newer.namelist()[0] + 'data/' + path)
        assert left == right, path
        compared.append(path)
    assert len(compared) == 16
    return sorted(compared)


def run(source):
    provenance = {}
    for name, revision in ARCHIVES.items():
        with ZipFile(source / name) as archive:
            assert archive.comment.decode() == revision
        provenance[name] = {'revision': revision, 'sha256': hashlib.sha256((source / name).read_bytes()).hexdigest()}
    samples = {}
    with ZipFile(source / 'scaling16.zip') as older, ZipFile(source / 'scaling.zip') as newer:
        report = {'archives': provenance, 'byte_identical_members': verify_versions(older, newer),
                  'uk': uk(older, samples), 'eurostat': eurostat(older, samples), 'oecd': oecd(older, samples)}
        assert samples.keys() == REFERENCE.keys()
        rows = [baseline(older, name, samples[name]) for name in REFERENCE]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator=chr(10))
    writer.writeheader()
    writer.writerows(rows)
    return {'baseline.csv': buf.getvalue(), 'coverage.json': json.dumps(report, indent=2, sort_keys=True) + chr(10)}


def main():
    if not __debug__:
        raise SystemExit('Run without -O so that source checks are enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=HERE.parent / '.cache' / 'sources')
    parser.add_argument('--write', action='store_true', help='regenerate the two audit summaries')
    args = parser.parse_args()
    for name, value in run(args.source).items():
        path = HERE / name
        if args.write:
            path.write_text(value, encoding='utf-8')
        elif path.read_text(encoding='utf-8') != value:
            raise SystemExit(f'Summary differs: {name}')
        print(name, hashlib.sha256(value.encode()).hexdigest())


if __name__ == '__main__':
    main()
