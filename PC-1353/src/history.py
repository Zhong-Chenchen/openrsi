"""Cache an audited periodic triangulation at every saved trajectory frame."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import time

import numpy as np

from topology import defect_labels, torus_bonds


def canonical_edges(u, v, n):
    left = u < v
    edges = np.sort((n*u[left] + v[left]).astype(np.int32))
    reverse = np.sort((n*v[~left] + u[~left]).astype(np.int32))
    if len(edges) != 3*n or not np.array_equal(edges, reverse) or np.any(np.diff(edges) <= 0):
        raise ValueError('Non-simple or asymmetric torus adjacency')
    return edges


def directed(edges, n):
    i, j = np.divmod(edges, n)
    return np.concatenate((i, j)), np.concatenate((j, i))


def data_path(folder):
    return folder/'triangulation.npz'


def load_history(folder):
    meta = json.loads((folder/'complete.json').read_text())
    with np.load(data_path(folder), allow_pickle=False) as data:
        if data['source'].item() != meta['frame_data_sha256']:
            raise ValueError('Stale triangulation for ' + str(folder))
        edges = np.cumsum(data['gap'], axis=1, dtype=np.int32)
        return edges, data['degrees'], data['labels'], data['components']


def cache(folder):
    started = time.monotonic()
    meta = json.loads((folder/'complete.json').read_text())
    xy = np.load(folder/'positions.npy', mmap_mode='r')
    digest = sha256(memoryview(xy).cast('B')).hexdigest()
    if digest != meta['frame_data_sha256']:
        raise ValueError('Corrupt input ' + str(folder))
    if data_path(folder).exists():
        load_history(folder)
        print('verified previous history', folder, flush=True)
        return
    frames, n, dims = xy.shape
    if dims != 2 or frames != meta['frames'] or n*n > np.iinfo(np.int32).max:
        raise ValueError('Invalid or too large for int32 encoding')
    gap = np.empty((frames, 3*n), dtype=np.uint32)
    degrees = np.empty((frames, n), dtype=np.uint8)
    labels = np.empty_like(degrees)
    components = np.zeros((frames, n), dtype=np.uint16)
    for t, state in enumerate(xy):
        u, v, d = torus_bonds(state, np.sqrt(n))
        edges = canonical_edges(u, v, n)
        gap[t, 0] = edges[0]
        gap[t, 1:] = np.diff(edges)
        if d.max() > 255:
            raise ValueError('Degree overflow')
        degrees[t] = d
        labels[t], blocks = defect_labels(u, v, d)
        for group, ids in enumerate(blocks, 1):
            components[t, ids] = group
    if not np.array_equal(components != 0, degrees != 6):
        raise ValueError('Incomplete defect components')
    if gap.max() <= np.iinfo(np.uint16).max:
        gap = gap.astype(np.uint16)
    pending = data_path(folder).with_suffix('.part')
    with pending.open('wb') as handle:
        np.savez_compressed(handle, source=digest, gap=gap, degrees=degrees,
                            labels=labels, components=components)
    pending.replace(data_path(folder))
    print(datetime.now(timezone.utc).isoformat(timespec='seconds'), folder,
          'saved', frames, 'frames', 'site fractions',
          np.round(np.bincount(labels.ravel(), minlength=5)/labels.size, 6),
          'seconds', round(time.monotonic()-started, 1), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', nargs='+', type=Path, help='One or more temperature directories')
    args = parser.parse_args()
    for folder in args.folders:
        cache(folder)
