"""Rebuild OQMD neighborhoods, check the geometry lock and train two equal-width models.

Run in PC-1910 with a sibling PC-6824/local/oqmd cache. Only training labels
are indexed. Prediction and verification operate without test energies.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import json
import multiprocessing as mp
from pathlib import Path
import sys

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd() / 'scripts'))
from coverage_sites import descriptors, nearest, SIZES
from graphs import build, Graphs
from learn import fit, prepare, fingerprint
from structures import CACHE

OQ = Path('../PC-6824/local/oqmd')
COVER = Path('evidence/oqmd/coverage-full.csv')
FEATURES = CACHE / 'transfer-O5.npz'
DEST = HERE / 'fits'
SEEDS = range(1910, 1916)


def read(name):
    return np.load(OQ / f'{name}.npy', mmap_mode='r', allow_pickle=False)


def geometry_inputs():
    assert sha256(COVER.read_bytes()).hexdigest() == 'f473d6f8fdeb7e44a18839bca2df208291c4ccf8c28c24973eea6d3085fb08e3'
    with COVER.open() as f:
        panel = list(csv.DictReader(f))
    ptr, z, has_h, ids = map(read, ('ptr', 'z', 'has_h', 'ids'))
    # Count distinct elements with two 64-bit integer bitsets per row.
    mask = np.left_shift(np.uint64(1), (z % 64).astype(np.uint64))
    low = np.bitwise_or.reduceat(np.where(z < 64, mask, 0), ptr[:-1])
    high = np.bitwise_or.reduceat(np.where(z >= 64, mask, 0), ptr[:-1])
    distinct = np.bitwise_count(low) + np.bitwise_count(high)
    np.testing.assert_array_equal((low & 2) > 0, has_h)
    pool = np.flatnonzero(~has_h & (distinct <= 4))
    assert len(pool) == 983656
    draw = np.random.default_rng(93254).permutation(pool)
    test = np.array([int(row['row']) for row in panel])
    np.testing.assert_array_equal(ids[test], [int(row['id']) for row in panel])
    np.testing.assert_array_equal(distinct[test], [int(row['n_elements']) for row in panel])
    assert (distinct[test] >= 5).all() and not has_h[test].any()
    joint = np.r_[draw[:57500], test]
    assert len(set(joint)) == len(joint) == 69874
    return joint, panel


def geometries(rows):
    ids, ptr, z, frac, cell = map(read, ('ids', 'ptr', 'z', 'frac', 'cell'))
    for row in rows:
        sl = slice(ptr[row], ptr[row + 1])
        yield ids[row], z[sl].astype(int).tolist(), cell[row], frac[sl] @ cell[row]


def confirm(g, rows, panel):
    np.testing.assert_array_equal(g.ids, read('ids')[rows])
    assert len(g.alphabet) == 85
    np.testing.assert_array_equal(g.alphabet, np.setdiff1d(np.unique(read('z')), [1]))
    assert all(len(k) <= 4 for k in g.keys[:57500])
    assert all(len(k) >= 5 for k in g.keys[57500:])
    assert len(set(g.keys[57500:])) == 3386
    for r, key in zip(panel, g.keys[57500:]):
        assert r['formula_key'] == 'Z' + '_'.join(f'{s}x{m}' for s, m in key)
    desc = descriptors(g)
    dv = g.sites(np.arange(55000, 57500))
    tt = g.sites(np.arange(57500, len(rows)))
    tau = np.quantile(nearest(desc, g.central, g.sites(np.arange(55000)), dv)[0], .75)
    old = json.loads(COVER.with_suffix('.json').read_text())
    assert abs(tau - old['threshold']) < 1e-11
    print('sites', len(dv), len(tt), 'threshold', repr(float(tau)), flush=True)
    start = g.offsets[57500:-1] - g.offsets[57500]
    for n in SIZES:
        dist = nearest(desc, g.central, g.sites(np.arange(n)), tt)[0]
        counts = np.add.reduceat((dist > tau).astype(int), start)
        np.testing.assert_array_equal(counts, [int(row[f'poor{n}']) for row in panel])
        print(n, 'verified coverage', len(counts), 'crystals', int(counts.sum()), 'poor sites', flush=True)


def train_pair(seed):
    for n in SIZES:
        tag = f'{kind}-{n}-{seed}'
        out = DEST / (tag + '.npz')
        digest = sha256(f'{signature} {tag}'.encode()).hexdigest()
        if out.exists():
            with np.load(out, allow_pickle=False) as old:
                assert str(old['digest']) == digest
                np.testing.assert_array_equal(old['rows'], rows[57500:])
            print('reused', tag, flush=True)
            continue
        with out.with_suffix('.txt').open('w') as fc, redirect_stdout(fc):
            print(tag, digest, torch.__version__, np.__version__, flush=True)
            prediction, weights = fit(pack, labels[:n], n, positions, seed)
            assert len(prediction) == 12374 and np.isfinite(prediction).all()
            with out.with_suffix('.tmp').open('wb') as f:
                np.savez_compressed(f, digest=digest, pred=prediction, rows=rows[57500:], **weights)
            out.with_suffix('.tmp').replace(out)
            print('PASS', sha256(out.read_bytes()).hexdigest())
        print('complete', tag, flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--workers', type=int, default=4)
    cli.add_argument('--geometry-only', action='store_true')
    args = cli.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    rows, panel = geometry_inputs()
    if not FEATURES.exists():
        build(geometries(rows), FEATURES)
    graph = Graphs.load(FEATURES.stem)
    confirm(graph, rows, panel)
    if args.geometry_only:
        sys.exit()
    DEST.mkdir(exist_ok=True)
    y = read('source_y')[rows[:55000]]
    assert np.isfinite(y).all()
    labels = torch.tensor(y, dtype=torch.float32)
    positions = np.arange(55000, 55000 + len(panel))
    for kind in ('graph', 'composition'):
        pack = prepare(graph, np.r_[0:55000, 57500:len(rows)], kind == 'composition')
        signature = fingerprint(pack, rows[:55000], rows[57500:], y)
        print(kind, signature, pack.features.shape, flush=True)
        with ProcessPoolExecutor(max_workers=args.workers, mp_context=mp.get_context('fork')) as pool:
            list(pool.map(train_pair, SEEDS))
