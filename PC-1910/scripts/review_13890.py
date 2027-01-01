"""Independent audit of the new #13890 review points.

This script reads locked native predictions, source labels and stored coverage distances.
It does not call score.py and it never reads a held-out label before constructing a
coverage threshold or bin support. The central-element ridge reproduces the reviewer
composition-only comparison from the original feature matrix.
"""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np

from coverage_sites import SIZES, split
from graphs import Graphs
from structures import jarvis_records

ROOT = Path('.')
MODELS = ('graph', 'composition', 'frozen')
ALL_MODELS = MODELS + ('central_fraction_ridge',)
QS = (.5, .6, .7, .75, .8, .9)

def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def native_labels():
    rows = jarvis_records()
    return np.array([float(r['formation_energy_peratom']) for r in rows])

def rows_for(task):
    table = read(ROOT / 'evidence/coverage' / f'{task}.csv')
    rows = np.array([int(r['row']) for r in table], dtype=int)
    formulas = [r['formula'] for r in table]
    sites = np.array([int(r['sites']) for r in table], dtype=int)
    return table, rows, formulas, sites

def predictions(task, size):
    out = {}
    for model in MODELS:
        table = read(ROOT / 'evidence/estimates' / f'{task}-{size}-{model}.csv')
        if [int(r['row']) for r in table] != list(rows_for(task)[1]):
            raise ValueError('prediction row order mismatch')
        key = 'frozen' if model == 'frozen' else 'ensemble'
        out[model] = np.array([float(r[key]) for r in table])
    return out

def supports(formulas, high):
    groups = defaultdict(list)
    for i, f in enumerate(formulas):
        groups[f].append(i)
    result = {}
    for f, ids in groups.items():
        low = [i for i in ids if not high[i]]
        hi = [i for i in ids if high[i]]
        if low and hi:
            result[f] = (np.array(low, dtype=int), np.array(hi, dtype=int))
    return result

def central_ridge(g, tr, te, labels, n):
    counts = np.diff(g.offsets)
    fractions = np.empty((len(g.ids), len(g.alphabet)), dtype=float)
    for i, (a, b) in enumerate(zip(g.offsets, g.offsets[1:])):
        fractions[i] = np.bincount(g.central[a:b], minlength=len(g.alphabet)) / counts[i]
    x = fractions[tr[:n]]
    y = labels[tr[:n]]
    mean = x.mean(axis=0)
    centered = x - mean
    weights = np.linalg.solve(centered.T @ centered + .015 * np.eye(x.shape[1]),
                              centered.T @ (y - y.mean()))
    return y.mean() + centered_ridge_apply(fractions[te], mean, weights)

def centered_ridge_apply(x, mean, weights):
    return (x - mean) @ weights

def write_rows(path, rows):
    if not rows:
        raise ValueError('empty output')
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def main():
    labels = native_labels()
    all_out = []
    threshold_out = []
    for task in ('J5', 'J4'):
        table, test_rows, formulas, sites = rows_for(task)
        g = Graphs.load('J')
        tr, dev, te = split(g, int(task[1]))
        if not np.array_equal(te, test_rows):
            raise ValueError(f'{task} split mismatch')
        with np.load(ROOT / '.cache/features' / f'{task}_sites.npz') as data:
            ddev = data['ddev']
            distances = {size: data[f'd{size}'] for size in SIZES}
        pred = {size: predictions(task, size) for size in SIZES}
        for size in SIZES:
            pred[size]['central_fraction_ridge'] = central_ridge(g, tr, test_rows, labels, size)
        errors = {size: {model: np.abs(values - labels[test_rows])
                         for model, values in pred[size].items()} for size in SIZES}
        for size in SIZES:
            for model in MODELS:
                all_out.append(dict(task=task, size=size, model=model, rows=len(test_rows),
                                    formulas=len(set(formulas)), mae=f'{errors[size][model].mean():.12g}',
                                    hit100=int((errors[size][model] < .1).sum()),
                                    hit050=int((errors[size][model] < .05).sum())))
        # The reviewer's composition-only ridge uses only the central species fractions.
        for size in SIZES:
            ridge = central_ridge(g, tr, test_rows, labels, size)
            e = np.abs(ridge - labels[test_rows])
            all_out.append(dict(task=task, size=size, model='central_fraction_ridge', rows=len(test_rows),
                                formulas=len(set(formulas)), mae=f'{e.mean():.12g}',
                                hit100=int((e < .1).sum()), hit050=int((e < .05).sum())))
        for q in QS:
            threshold = float(np.quantile(ddev, q))
            high_by_size = {}
            supports_by_size = {}
            for size in SIZES:
                poor = np.add.reduceat((distances[size] > threshold).astype(int),
                                       np.r_[0, np.cumsum(sites)[:-1]])
                high = 2 * poor >= sites
                high_by_size[size] = high
                supports_by_size[size] = supports(formulas, high)
                for model in ALL_MODELS:
                    p = supports_by_size[size]
                    low = np.concatenate([a for a, b in p.values()]) if p else np.array([], int)
                    hi = np.concatenate([b for a, b in p.values()]) if p else np.array([], int)
                    e = errors[size][model]
                    threshold_out.append(dict(task=task, quantile=q, threshold=f'{threshold:.15g}',
                                              size=size, scope='binary', formulas=len(p),
                                              low_n=len(low), high_n=len(hi), model=model,
                                              low_mae=f'{e[low].mean():.12g}' if len(low) else '',
                                              high_mae=f'{e[hi].mean():.12g}' if len(hi) else '',
                                              high_hit100=int((e[hi] < .1).sum()) if len(hi) else 0,
                                              high_hit050=int((e[hi] < .05).sum()) if len(hi) else 0))
            common_names = set(supports_by_size[SIZES[0]]) & set(supports_by_size[SIZES[1]])
            fixed_low = np.concatenate([supports_by_size[SIZES[0]][f][0] for f in common_names]) if common_names else np.array([], int)
            fixed_high = np.concatenate([supports_by_size[SIZES[1]][f][1] for f in common_names]) if common_names else np.array([], int)
            for model in ALL_MODELS:
                for size in SIZES:
                    e = errors[size][model]
                    threshold_out.append(dict(task=task, quantile=q, threshold=f'{threshold:.15g}',
                                              size=size, scope='fixed', formulas=len(common_names),
                                              low_n=len(fixed_low), high_n=len(fixed_high), model=model,
                                              low_mae=f'{e[fixed_low].mean():.12g}' if len(fixed_low) else '',
                                              high_mae=f'{e[fixed_high].mean():.12g}' if len(fixed_high) else '',
                                              high_hit100=int((e[fixed_high] < .1).sum()) if len(fixed_high) else 0,
                                              high_hit050=int((e[fixed_high] < .05).sum()) if len(fixed_high) else 0))
    outdir = ROOT / 'evidence/audit'
    write_rows(outdir / 'review-13890-full-mae.csv', all_out)
    write_rows(outdir / 'review-13890-thresholds.csv', threshold_out)
    print('wrote', len(all_out), 'full rows and', len(threshold_out), 'threshold rows')
    print('source hashes', hashlib.sha256((ROOT / '.cache/data/38521619.zip').read_bytes()).hexdigest())

if __name__ == '__main__':
    main()
