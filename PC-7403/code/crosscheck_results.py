#!/usr/bin/env python3
"""Recompute paired summaries and endpoint observables without production code."""
import csv
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
tags = [('05', .05), ('025', .025), ('01', .01), ('005', .005), ('0025', .0025)]
records, max_p_error, max_s_error, cluster_count = [], 0., 0., 0
for start in (101, 102):
    for seed in (601, 602, 603, 604):
        reference_first = None
        for tag, h in tags:
            prefix = ROOT/f'data/coupled/start{start}_seed{seed}_h{tag}'
            with prefix.with_suffix('.csv').open() as f:
                rows = list(csv.DictReader(f))
            first = rows[0]
            if reference_first is not None and first != reference_first:
                raise AssertionError('coupled runs do not use identical starting state')
            reference_first = first
            sample = np.array([float(r['polarization']) for r in rows if 12.5 <= float(r['time']) <= 25])
            if len(rows) != 21 or len(sample) != 11:
                raise AssertionError('unexpected time grid')
            records.append((start, seed, h, float(sample.mean())))
            state = np.loadtxt(prefix.with_suffix('.final'), skiprows=1)
            if state.shape != (2000, 3):
                raise AssertionError('bad endpoint shape')
            x, y, theta = state.T
            px = np.cos(theta).mean()
            py = np.sin(theta).mean()
            max_p_error = max(max_p_error, abs(np.hypot(px, py)-float(rows[-1]['polarization'])))
            for kx, ky, key in [(1,0,'S10'), (0,1,'S01'), (1,1,'S11'), (1,-1,'S1m1'),
                                (2,0,'S20'), (0,2,'S02'), (3,0,'S30'), (0,3,'S03')]:
                mode = np.exp(2j*np.pi*(kx*x+ky*y)/10).sum()
                max_s_error = max(max_s_error, abs(abs(mode)**2/2000-float(rows[-1][key])))
            if seed == 601:
                pairs = cKDTree(state[:, :2], boxsize=10).query_pairs(1/3, output_type='ndarray')
                edges = np.r_[pairs, pairs[:, ::-1]]
                graph = coo_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(2000, 2000)).tocsr()
                _, labels = connected_components(graph, directed=False)
                fraction = np.bincount(labels).max()/2000
                if abs(fraction-float(rows[-1]['largest_0333'])) > 1e-12:
                    raise AssertionError('independent cluster result disagrees')
                cluster_count += 1
if max_p_error > 1e-10 or max_s_error > 1e-7:
    raise AssertionError('endpoint observable mismatch')

with (ROOT/'results/coupled_summary.csv').open() as f:
    summaries = list(csv.DictReader(f))
for row in summaries:
    start, h = int(row['start']), float(row['h'])
    arr = np.array([r[3] for r in records if r[0] == start and r[2] == h])
    fine = np.array([r[3] for r in records if r[0] == start and r[2] == .0025])
    values = [arr.mean(), arr.std(ddof=1)/2, (arr-fine).mean(), (arr-fine).std(ddof=1)/2]
    expected = [float(row[k]) for k in ('mean','se','paired_difference_from_h0025','paired_se')]
    if len(arr) != 4 or not np.allclose(values, expected, rtol=0, atol=1e-12):
        raise AssertionError(f'summary mismatch {start} {h}')
print(f'PASS 40 raw paths and independent means/paired SE; max endpoint P error={max_p_error:.3g}; '
      f'max endpoint S error={max_s_error:.3g}')
print(f'PASS independently rebuilt R/3 connected components at {cluster_count} endpoints')
