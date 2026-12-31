#!/usr/bin/env python3
"""Paired day-bootstrap comparison of the two predefined NYC proxy choices."""
import csv
import json
from collections import defaultdict
import numpy as np

SEED = 1598603


def slope(rows):
    n, sx, sy, sxx, sxy, _ = np.sum(rows, axis=0)
    return (sxy-sx*sy/n)/(sxx-sx*sx/n)


def main():
    groups = defaultdict(list)
    with open('results/nyc_day_moments.csv', newline='') as f:
        for row in csv.DictReader(f):
            if int(row['day']) <= 21:
                groups[(row['method'], float(row['lower_km']))].append(
                    [float(row[k]) for k in ('n', 'sx', 'sy', 'sxx', 'sxy', 'syy')])
    groups = {k: np.asarray(v) for k, v in groups.items()}
    assert all(len(a) == 21 for a in groups.values())
    comparisons = {
        'centroid_4_to_10_minus_2_to_10': (('centroid', 4.), ('centroid', 2.)),
        'representative_minus_centroid_2_to_10': (('representative', 2.), ('centroid', 2.)),
        'representative_minus_centroid_4_to_10': (('representative', 4.), ('centroid', 4.))}
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, 21, size=(10000, 21))
    out = {}
    for label, (a, b) in comparisons.items():
        delta = slope(groups[a])-slope(groups[b])
        samples = np.array([slope(groups[a][ix])-slope(groups[b][ix]) for ix in draws])
        out[label] = {'slope_difference': float(delta),
                      'paired_day_bootstrap_95': np.quantile(samples, [.025, .975]).tolist()}
    print(json.dumps({'seed': SEED, 'bootstrap_replicates': len(draws), 'comparisons': out}, indent=2))


if __name__ == '__main__':
    main()
