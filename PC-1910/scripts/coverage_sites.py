"""Lock site coverage and matched-composition support without opening target files."""
import argparse
from collections import defaultdict
import csv
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from graphs import Graphs
from structures import CACHE, formula_text, partition


SIZES = (20000, 55000)
OUTPUT = Path('evidence/coverage')


def random_matrices(dim):
    # Preserve the full random draw order from the pinned comparison.
    generator = np.random.default_rng(5963)
    embed = generator.normal(size=(dim, 7))
    embed /= np.linalg.norm(embed, axis=1, keepdims=True)
    weights = generator.standard_normal((3 * dim, 256))
    bias = .35 * generator.standard_normal(256)
    return embed, weights, bias


def descriptors(graphs):
    dim = len(graphs.alphabet)
    embed = random_matrices(dim)[0]
    projection = np.zeros((3 * dim, 14))
    projection[dim:2*dim, :7] = embed
    projection[2*dim:, 7:] = embed
    return graphs.x @ projection


def nearest(desc, centers, train, query):
    values = np.full(len(query), np.inf)
    nearest_id = np.full(len(query), -1, dtype=np.int64)
    train_s, query_s = centers[train], centers[query]
    for s in np.unique(query_s):
        candidates = train[train_s == s]
        if len(candidates):
            mask = query_s == s
            distances, local = cKDTree(desc[candidates]).query(desc[query[mask]], workers=1)
            values[mask] = distances
            nearest_id[mask] = candidates[local]
    return values, nearest_id


def split(graphs, order):
    tr, dev, te = partition(graphs.keys, order, SIZES[-1])
    held = {graphs.keys[i] for i in te}
    if held.intersection(graphs.keys[i] for i in np.r_[tr, dev]):
        raise ValueError('Test formula seen during development or training')
    if len(np.unique(np.r_[tr, dev, te])) != len(tr) + len(dev) + len(te):
        raise ValueError('Overlapping rows')
    return tr, dev, te


def counts_by_formula(keys, high):
    bins = defaultdict(set)
    for f, b in zip(keys, high):
        bins[f].add(bool(b))
    return {f for f, b in bins.items() if len(b) == 2}


def analyze(g, desc, source, order):
    name = f'{source}{order}'
    tr, dev, te = split(g, order)
    target = g.sites(te)
    dv = g.sites(dev)
    keys = [g.keys[i] for i in te]
    n = np.diff(g.offsets)[te]
    starts = np.r_[0, n.cumsum()[:-1]]
    print(name, 'rows', len(te), 'formulas', len(set(keys)), 'dev sites', len(dv),
          'test sites', len(target), flush=True)
    ddev, _ = nearest(desc, g.central, g.sites(tr), dv)
    threshold = np.quantile(ddev, .75)
    if not np.isfinite(threshold) or threshold < 0:
        raise ValueError('Invalid development quantile')
    print('threshold', repr(float(threshold)), 'dev ties', int((ddev == threshold).sum()), flush=True)
    values = {}
    supports = []
    above = []
    for size in SIZES:
        actual = g.sites(tr[:size])
        dist, nn = nearest(desc, g.central, actual, target)
        if np.any(dist > values.get('d20000', np.inf) + 1e-12):
            raise ValueError('Nearest distances increased')
        values[f'd{size}'] = dist
        values[f'nn{size}'] = nn
        poor = np.add.reduceat((dist > threshold).astype(np.int64), starts)
        above.append(poor)
        supports.append(counts_by_formula(keys, 2 * poor >= n))
        print(size, 'training sites', len(actual), 'missing centers', np.isinf(dist).sum(),
              'test ties', (dist == threshold).sum(), 'minimum threshold margin',
              np.abs(dist - threshold).min(), 'p quantiles',
              np.quantile(poor / n, [.1, .25, .5, .75, .9]),
              'binary support', len(supports[-1]), flush=True)
    both = supports[0] & supports[1]
    common = np.array([key in both for key in keys])
    if (above[1] > above[0]).any():
        raise ValueError('Coverage violation')
    stratum = (2 * above[0] >= n).astype(int) + (2 * above[1] >= n)
    print('common', len(both), 'formulas', np.bincount(stratum[common], minlength=3), 'LL HL HH')
    if counts_by_formula(keys, stratum == 2) & counts_by_formula(keys, stratum == 0) != both:
        raise ValueError('Endpoint support identity failed')
    # Keep all distances and witness site indices locally for independent spot checks.
    np.savez(CACHE / f'{name}_sites.npz', tr=tr, dev=dev, te=te, ddev=ddev,
             threshold=threshold, n=n, poor=np.array(above), **values)
    path = OUTPUT / f'{name}.csv'
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['row', 'id', 'formula', 'sites', 'poor20000', 'poor55000'])
        for j, idx in enumerate(te):
            out.writerow([idx, g.ids[idx], formula_text(keys[j]), n[j], above[0][j], above[1][j]])
    tmp.replace(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=['J', 'M'])
    parser.add_argument('--orders', type=int, choices=[4, 5], nargs='+', default=[5, 4])
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    graphs = Graphs.load(args.source)
    t = descriptors(graphs)
    for order in args.orders:
        analyze(graphs, t, args.source, order)
