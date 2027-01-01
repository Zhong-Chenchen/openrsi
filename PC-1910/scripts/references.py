"""Quantify consistency with public JARVIS OptB88vdW elemental energies after locks."""
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np

from baseline import check_file
from score import manifest, read_csv
from structures import CACHE, jarvis_records


UNARY = Path('.cache/data/unary.json')
UNARY_HASH = 'c1072ce55297a814774e8d151cf5160b38eb88f13930be29917d2e95f1ecc583'


def stats(name, errors):
    errors = np.abs(errors)
    finite = np.isfinite(errors)
    vals = errors[finite]
    print(name, 'count', len(errors), 'invalid', int((~finite).sum()), 'abs quantiles 50/90/99/max',
          np.quantile(vals, [.5, .9, .99, 1.]), 'exceedances',
          {str(q): int((vals > q).sum()) for q in (5.1e-6, 1e-4, 1e-3, .01, .1)})


def audit():
    for task in ('J5', 'J4'):
        p = Path('evidence/estimates') / f'{task}-lock.json'
        if manifest(task) != json.loads(p.read_text()):
            raise ValueError(f'Missing lock {task}')
    check_file(UNARY, UNARY_HASH)
    refs = json.loads(UNARY.read_text())
    elements = sorted(refs)
    rank = {s: j for j, s in enumerate(elements)}
    mu = np.array([float(refs[s]['energy']) for s in elements])
    data = jarvis_records()
    rows = len(data)
    fractions = np.zeros((rows, len(refs)))
    y = np.empty(rows)
    field = np.full(rows, np.nan)
    sizes = np.empty(rows, dtype=int)
    for i, row in enumerate(data):
        atoms = row['atoms']['elements']
        for s, count in Counter(atoms).items():
            fractions[i, rank[s]] = count / len(atoms)
        y[i] = row['formation_energy_peratom']
        sizes[i] = len(atoms)
        if row['optb88vdw_total_energy'] not in (None, 'na', 'NaN'):
            field[i] = float(row['optb88vdw_total_energy'])
    print('all energies eV/atom. archive rows', rows, 'elemental references', len(refs))
    print('finite native formation energies', np.isfinite(y).sum())
    print('number of distinct encut values', len({str(row['encut']) for row in data}),
          'kpoint_length_unit values', len({str(row['kpoint_length_unit']) for row in data}))
    reference = fractions @ mu
    stats('if field were cell energy', field/sizes - y - reference)
    gap = field - y
    err = gap - reference
    stats('if field is already per atom', err)
    for threshold in (1.01e-5, 1e-3, .01, .1):
        outlier = np.flatnonzero(np.abs(err) > threshold)
        print('per-atom outliers >', threshold, len(outlier),
              Counter(data[i]['dimensionality'] for i in outlier).most_common(10))
    largest = np.argsort(np.abs(err))[-10:][::-1]
    print('largest discrepancies', [(data[i]['jid'], float(err[i])) for i in largest])
    for s in sorted(rank):
        idx = np.flatnonzero(fractions[:, rank[s]] == 1.)
        if len(idx) and abs(np.median(err[idx])) > 1.01e-5:
            print('unary median discrepancy', s, len(idx), np.median(err[idx]))
    del data
    for task in ('J5', 'J4'):
        with np.load(CACHE / f'{task}_sites.npz') as f:
            tr, te = f['tr'], f['te']
        table = read_csv(Path('evidence/coverage') / f'{task}.csv')
        assert np.array_equal(te, [int(r['row']) for r in table])
        stats(f'{task} test minus public reference', err[te])
        for r in table:
            if r['id'] in ('JVASP-103835', 'JVASP-44786', 'JVASP-147142'):
                print('HH persistent reference discrepancy', r['id'], err[int(r['row'])])
        for n in (20000, 55000):
            support = defaultdict(set)
            for r in table:
                support[r['formula']].add(2 * int(r[f'poor{n}']) >= int(r['sites']))
            matched = [int(r['row']) for r in table if len(support[r['formula']]) == 2]
            stats(f'{task} matched {n} minus public reference', err[matched])
            large = [r['id'] for r in table if len(support[r['formula']]) == 2 and
                     abs(err[int(r['row'])]) > 1.01e-5]
            print('matched >1.01e-5', len(large), large[:12])
        formulas = defaultdict(list)
        for i, r in zip(te, table):
            formulas[r['formula']].append(i)
        span = np.array([np.ptp(gap[v]) for v in formulas.values()])
        stats(f'{task} within-formula reference span', span)
        for n in (20000, 55000):
            idx = tr[:n]
            idx = idx[np.isfinite(gap[idx])]
            fitted, _, matrix_rank, _ = np.linalg.lstsq(fractions[idx], gap[idx], rcond=None)
            print(task, n, 'rank of training compositions', matrix_rank,
                  'largest absolute fitted-public difference', np.max(np.abs(fitted-mu)))
            stats(f'{task} test minus {n}-fit', gap[te] - fractions[te] @ fitted)


if __name__ == '__main__':
    audit()
