#!/usr/bin/env python3
"""Independent endpoint cluster-size distributions at interaction-range link 1/3."""
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

root = Path(__file__).resolve().parents[1]
histogram, summary = [], []
for checkpoint in sorted((root / 'data').glob('*.final')):
    with checkpoint.open() as f:
        n, length = f.readline().split()
        n, length = int(n), float(length)
        state = np.loadtxt(f)
    xy = np.mod(state[:, :2], length)
    pairs = cKDTree(xy, boxsize=length).query_pairs(1/3, output_type='ndarray')
    graph = coo_matrix((np.ones(len(pairs), dtype=np.uint8), (pairs[:,0], pairs[:,1])), shape=(n,n)).tocsr()
    count, labels = connected_components(graph, directed=False)
    sizes = np.bincount(labels)
    assert len(sizes) == count and sizes.sum() == n
    fraction = float(sizes.max() / n)
    csv_path = checkpoint.with_suffix('.csv')
    compare = ''
    if csv_path.exists():
        with csv_path.open() as f:
            row = list(csv.DictReader(f))[-1]
        if 'largest_0333' in row:
            compare = float(row['largest_0333'])
            if abs(compare - fraction) > 1e-10:
                raise AssertionError(f'mismatched largest cluster in {checkpoint.name}')
    for size, number in sorted(Counter(map(int, sizes)).items()):
        histogram.append({'checkpoint': checkpoint.name, 'cluster_size': size, 'number_of_clusters': number, 'number_of_particles': n})
    summary.append({'checkpoint': checkpoint.name, 'N': n, 'L': length, 'number_of_clusters': count, 'largest_cluster': int(sizes.max()), 'largest_fraction': fraction, 'cpp_fraction': compare})
for filename, rows, fields in [
    ('final_cluster_counts.csv', histogram, ['checkpoint','cluster_size','number_of_clusters','number_of_particles']),
    ('final_cluster_summary.csv', summary, ['checkpoint','N','L','number_of_clusters','largest_cluster','largest_fraction','cpp_fraction'])]:
    with (root / 'results' / filename).open('w', newline='') as f:
        writer = csv.DictWriter(f, lineterminator='\n', fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
matched = sum(row['cpp_fraction'] != '' for row in summary)
print('PASS independent 1/3-link cluster sizes for', len(summary), 'checkpoints;', matched, 'match C++ sample output')
