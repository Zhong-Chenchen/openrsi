"""Paired fixed-crystal and within-formula comparisons on locked predictions.

Run from the repository root. Only the Python standard library is needed.
"""
import argparse
import csv
import hashlib
import io
from collections import defaultdict
from itertools import combinations, product
import json
import math
from pathlib import Path
import random
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SIZES = (20000, 55000)
SEEDS = ('ensemble', 'seed1910', 'seed1911', 'seed1912')
BOOTSTRAPS = 10000
BOOTSTRAP_SEED = 19101231


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as src:
        return list(csv.DictReader(src))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(task):
    geom = 'J5' if task == 'U5' else task
    base = ROOT / 'evidence'
    lock = json.loads((base / 'estimates' / f'{task}-lock.json').read_text())
    if len(lock) != 7:
        raise ValueError(f'{task} has an incomplete input lock')
    for name, sha in lock.items():
        if digest(ROOT / name) != sha:
            raise ValueError(f'Input lock differs: {name}')
    label_path = base / 'pairwise' / f'labels-{geom}.csv'
    label_hashes = json.loads((base / 'pairwise' / 'label-hashes.json').read_text())
    if digest(label_path) != label_hashes[label_path.name]:
        raise ValueError(f'Label hash differs: {label_path}')
    coverage = read_csv(base / 'coverage' / f'{geom}.csv')
    labels = read_csv(label_path)
    if len(coverage) != len(labels):
        raise ValueError('Label and coverage table lengths differ')
    forecasts = {}
    for size, model in product(SIZES, ('graph', 'composition')):
        forecasts[size, model] = read_csv(base / 'estimates' / f'{task}-{size}-{model}.csv')
        if len(forecasts[size, model]) != len(coverage):
            raise ValueError('Prediction and coverage table lengths differ')
    data = []
    previous = -1
    for k, (coverage_row, label) in enumerate(zip(coverage, labels)):
        row = int(coverage_row['row'])
        if row <= previous or row != int(label['row']):
            raise ValueError('Rows are missing, duplicated, or misaligned')
        previous = row
        sites = int(coverage_row['sites'])
        poor20, poor55 = (int(coverage_row[f'poor{s}']) for s in SIZES)
        if not 0 <= poor55 <= poor20 <= sites or not sites:
            raise ValueError('Coverage is not nested')
        formula = coverage_row['formula']
        parsed = re.findall(r'([A-Z][a-z]?)([0-9]*)', formula)
        if ''.join(z + n for z, n in parsed) != formula or len(parsed) < 5:
            raise ValueError(f'Not a valid 5+-element formula: {formula}')
        y = float(label['uniform' if task == 'U5' else 'native'])
        if not math.isfinite(y):
            raise ValueError('Nonfinite target')
        record = dict(row=row, formula=formula, sites=sites, poor20=poor20,
                      poor55=poor55, y=y, forecasts={})
        for key, table in forecasts.items():
            line = table[k]
            if int(line['row']) != row:
                raise ValueError('Predictions do not match coverage rows')
            vals = {seed: float(line[seed]) for seed in SEEDS}
            if not all(map(math.isfinite, vals.values())):
                raise ValueError('Nonfinite forecast')
            if not math.isclose(vals['ensemble'], sum(vals[s] for s in SEEDS[1:]) / 3,
                                rel_tol=0, abs_tol=1e-14):
                raise ValueError('Ensemble is not the mean of its members')
            record['forecasts'][key] = vals
        data.append(record)
    return data


def groups(data):
    formulas = defaultdict(lambda: {'LL': [], 'HH': []})
    for row in data:
        if 2 * row['poor20'] < row['sites']:
            formulas[row['formula']]['LL'].append(row)
        if 2 * row['poor55'] >= row['sites']:
            formulas[row['formula']]['HH'].append(row)
    return {name: group for name, group in sorted(formulas.items())
            if group['LL'] and group['HH']}


def check_composition(data):
    all_formulas = defaultdict(list)
    for row in data:
        all_formulas[row['formula']].append(row)
    largest = 0.0
    for group in all_formulas.values():
        for size, seed in product(SIZES, SEEDS):
            values = [row['forecasts'][size, 'composition'][seed] for row in group]
            largest = max(largest, max(values)-min(values))
    if largest > 1e-6:
        raise ValueError('Composition forecast varies within a formula')
    return largest


def means(rows, size, seed):
    graph = [abs(r['forecasts'][size, 'graph'][seed] - r['y']) for r in rows]
    comp = [abs(r['forecasts'][size, 'composition'][seed] - r['y']) for r in rows]
    n = len(rows)
    return (sum(graph)/n, sum(comp)/n, sum(c-g for c, g in zip(comp, graph))/n,
            sum(g < 0.1 for g in graph)/n, sum(c < 0.1 for c in comp)/n)


def pair_metrics(pairs, size, seed):
    graph_errors, comp_errors, zero_errors = [], [], []
    for a, b in pairs:
        true_gap = b['y'] - a['y']
        graph_gap = b['forecasts'][size, 'graph'][seed] - a['forecasts'][size, 'graph'][seed]
        comp_gap = (b['forecasts'][size, 'composition'][seed] -
                    a['forecasts'][size, 'composition'][seed])
        graph_errors.append(abs(graph_gap-true_gap))
        comp_errors.append(abs(comp_gap-true_gap))
        zero_errors.append(abs(true_gap))
    n = len(pairs)
    return (sum(graph_errors)/n, sum(comp_errors)/n, sum(zero_errors)/n,
            sum(c-g for c, g in zip(comp_errors, graph_errors))/n,
            sum(z-g for z, g in zip(zero_errors, graph_errors))/n,
            sum(g < z for g, z in zip(graph_errors, zero_errors))/n)


def per_formula(task, data):
    supported = groups(data)
    print(task, 'test_rows', len(data), 'test_formulas', len({r['formula'] for r in data}),
          'common_fixed_formulas', len(supported),
          'LL_rows', sum(len(g['LL']) for g in supported.values()),
          'HH_rows', sum(len(g['HH']) for g in supported.values()),
          'max_composition_spread', f'{check_composition(data):.9g}')
    for size, side, model in product(SIZES, ('LL', 'HH'), ('graph', 'composition')):
        rows = [r for g in supported.values() for r in g[side]]
        errors = [abs(r['forecasts'][size, model]['ensemble']-r['y']) for r in rows]
        print(task, size, side, model, 'n', len(rows),
              'mae', f'{sum(errors)/len(errors):.8f}',
              'hits', sum(e < .1 for e in errors), '/', len(rows))
    records = []
    for formula, group in supported.items():
        for side in ('LL', 'HH'):
            rows = group[side]
            for seed in SEEDS:
                by_size = [means(rows, size, seed) for size in SIZES]
                metrics = ('graph_mae', 'composition_mae', 'composition_minus_graph_mae',
                           'graph_hit_fraction', 'composition_hit_fraction')
                for j, metric in enumerate(metrics):
                    for endpoint, value in zip(('20000', '55000', 'change'),
                                               (by_size[0][j], by_size[1][j],
                                                by_size[1][j]-by_size[0][j])):
                        records.append(dict(task=task, cohort=side, formula=formula,
                                            low_rows=len(group['LL']), high_rows=len(group['HH']),
                                            pairs=0, seed=seed, endpoint=endpoint,
                                            metric=metric, value=value))
        for seed in SEEDS:
            differences = []
            for size in SIZES:
                low = means(group['LL'], size, seed)
                high = means(group['HH'], size, seed)
                differences.append(tuple(h-l for h, l in zip(high, low)))
            metrics = ('high_minus_low_graph_mae', 'high_minus_low_composition_mae',
                       'high_minus_low_composition_minus_graph_mae',
                       'high_minus_low_graph_hit_fraction',
                       'high_minus_low_composition_hit_fraction')
            for j, metric in enumerate(metrics):
                for endpoint, value in zip(('20000', '55000', 'change'),
                                           (differences[0][j], differences[1][j],
                                            differences[1][j]-differences[0][j])):
                    records.append(dict(task=task, cohort='HH_minus_LL', formula=formula,
                                        low_rows=len(group['LL']), high_rows=len(group['HH']),
                                        pairs=0, seed=seed, endpoint=endpoint,
                                        metric=metric, value=value))
        for side, pairs in [('LLxHH', list(product(group['LL'], group['HH']))),
                            ('HHxHH', list(combinations(group['HH'], 2))),
                            ('LLxLL', list(combinations(group['LL'], 2)))]:
            if not pairs:
                continue
            for seed in SEEDS:
                by_size = [pair_metrics(pairs, size, seed) for size in SIZES]
                metrics = ('graph_gap_mae', 'composition_gap_mae', 'zero_gap_mae',
                           'composition_minus_graph_gap_mae', 'zero_minus_graph_gap_mae',
                           'graph_beats_zero_fraction')
                for j, metric in enumerate(metrics):
                    for endpoint, value in zip(('20000', '55000', 'change'),
                                               (by_size[0][j], by_size[1][j],
                                                by_size[1][j]-by_size[0][j])):
                        records.append(dict(task=task, cohort=side, formula=formula,
                                            low_rows=len(group['LL']), high_rows=len(group['HH']),
                                            pairs=len(pairs), seed=seed, endpoint=endpoint,
                                            metric=metric, value=value))
    return records


def quantile(values, fraction):
    values = sorted(values)
    index = (len(values)-1) * fraction
    low = int(index)
    weight = index-low
    return values[low]*(1-weight) + values[min(low+1, len(values)-1)]*weight


def summaries(records):
    selected = defaultdict(list)
    for record in records:
        key = tuple(record[k] for k in ('task', 'cohort', 'seed', 'endpoint', 'metric'))
        selected[key].append(record)
    result = []
    for key, entries in sorted(selected.items()):
        values = [r['value'] for r in entries]
        n = len(values)
        bootstrap_metrics = ('composition_minus_graph_mae',
                             'composition_minus_graph_gap_mae', 'zero_minus_graph_gap_mae',
                             'high_minus_low_graph_mae', 'high_minus_low_composition_mae',
                             'high_minus_low_composition_minus_graph_mae',
                             'high_minus_low_graph_hit_fraction',
                             'high_minus_low_composition_hit_fraction')
        lower, upper = '', ''
        if key[2] == 'ensemble' and key[4] in bootstrap_metrics:
            rng = random.Random(BOOTSTRAP_SEED)
            samples = [sum(values[rng.randrange(n)] for _ in range(n))/n
                       for _ in range(BOOTSTRAPS)]
            lower, upper = quantile(samples, .025), quantile(samples, .975)
        means_without = [(sum(values)-v)/(n-1) for v in values] if n > 1 else values
        result.append(dict(zip(('task', 'cohort', 'seed', 'endpoint', 'metric'), key),
                           formulas=n, low_rows=sum(r['low_rows'] for r in entries),
                           high_rows=sum(r['high_rows'] for r in entries),
                           pairs=sum(r['pairs'] for r in entries),
                           estimate=sum(values)/n, lower=lower, upper=upper,
                           leave_one_min=min(means_without), leave_one_max=max(means_without)))
    return result


def csv_bytes(records):
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(records[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue().encode('utf-8')


def save_or_check(path, content, write):
    if write:
        if path.exists() and path.read_bytes() != content:
            raise ValueError(f'Refusing to overwrite different output: {path}')
        path.write_bytes(content)
    elif path.read_bytes() != content:
        raise ValueError(f'Results differ: {path}')
    print(path.relative_to(ROOT), 'PASS', hashlib.sha256(content).hexdigest())


def main(write):
    records = []
    for task in ('U5', 'J5', 'M5'):
        records.extend(per_formula(task, load(task)))
    summary = summaries(records)
    out = ROOT / 'evidence' / 'pairwise'
    save_or_check(out / 'per-formula.csv', csv_bytes(records), write)
    save_or_check(out / 'summary.csv', csv_bytes(summary), write)
    for row in summary:
        if (row['seed'] == 'ensemble' and row['cohort'] in ('HH', 'LLxHH', 'HHxHH')
                and row['metric'] in ('composition_minus_graph_mae',
                                      'zero_minus_graph_gap_mae')):
            print('{task} {cohort} {endpoint} {metric} formulas={formulas} pairs={pairs} '
                  '{estimate:.6f} [{lower:.6f},{upper:.6f}]'.format(**row))
    print('PASS: locked inputs, aligned rows, nested coverage, ensemble, deterministic bootstrap')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='create matching result files')
    main(parser.parse_args().write)
