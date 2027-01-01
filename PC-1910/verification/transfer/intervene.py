"""Remove exact groups of interactions but preserve all responses in the training domain.

Stage inputs are complete expanded site features, no energy fields. Build once from
the two feature caches, or replay on the portable compressed extracts.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys
import numpy as np

from freeze import HERE, SIZES, SEEDS, PRIOR, fit, verify
from panels import index_rows

DEST = HERE / 'interaction'
NAMES = ('raw', 'order4', 'seen', 'order3', 'order4_envelope', 'seen_envelope')
sys.path.insert(0, str(Path.cwd() / 'scripts'))


def active_sets(g, rows):
    d = len(g.alphabet)
    ix = g.sites(rows)
    x = g.x[ix]
    x.eliminate_zeros()
    keys = []
    for a, b in zip(x.indptr[:-1], x.indptr[1:]):
        # Central one-hot sorts first. The remaining entries are two radial sums per species.
        center = int(x.indices[a])
        assert center < d and x.data[a] == 1.
        group = tuple(sorted(set((x.indices[a+1:b] % d).tolist()) - {center}))
        keys.append((center, group))
    return keys


def masks(m):
    return ((np.arange(2**m)[:, None] >> np.arange(m)) & 1).astype(bool)


def pack(name, dest):
    from graphs import Graphs
    oq = name == 'OQ'
    g = Graphs.load('transfer-O5' if oq else 'M')
    table, ix, _, _, _ = index_rows(name)
    if oq:
        train, test = np.arange(55000), np.arange(57500, 57500+len(table))
    else:
        with np.load('.cache/features/M5_sites.npz', allow_pickle=False) as f:
            train, test = f['tr'], f['te']
            np.testing.assert_array_equal(test, ix)
    np.testing.assert_array_equal(g.ids[test].astype(str), [r['id'] for r in table])
    pack_sites(name, dest, g, train, test)


def pack_sites(name, dest, g, train, test):
    keys = active_sets(g, train)
    allowed = []
    for n in SIZES:
        seen = set()
        observed = set(keys[:len(g.sites(train[:n]))])
        print(name, n, 'distinct training motifs', len(observed), 'center count',
              len(set(c for c, _ in observed)), 'max colors', max(1+len(z) for c,z in observed), flush=True)
        for c, z in observed:
            assert len(z) <= 3
            for k in range(len(z)+1):
                seen.update((c, s) for s in combinations(z, k))
        assert observed.issubset(seen)
        allowed.append(seen)
    assert allowed[0].issubset(allowed[1])
    keys = active_sets(g, test)
    nsites = np.diff(g.offsets)[test]
    site_index = g.sites(test)
    onehot = np.array([c for c, z in keys])
    d = len(g.alphabet)
    raw = g.x[site_index]
    idx = np.arange(len(keys))
    ary = dict(width=d, count=nsites, center=onehot,
               self1=raw[idx, d+onehot].A1, self2=raw[idx, 2*d+onehot].A1)
    print(name, 'counts by other species', Counter(len(z) for c,z in keys))
    totals = [0, 0]
    for m in sorted({len(z) for c, z in keys}):
        group = np.array([j for j, (_, z) in enumerate(keys) if len(z)==m])
        z = np.array([keys[j][1] for j in group], dtype=int)
        ary[f'index{m}'] = group
        ary[f'color{m}'] = z
        for ch in [1, 2]:
            if m:
                pairs = raw[np.repeat(group, m), ch*d+z.ravel()]
                ary[f'w{ch}_{m}'] = pairs.A1.reshape(len(group), m)
            else:
                ary[f'w{ch}_{m}'] = np.empty((len(group), 0))
        binary = masks(m)
        lookup = {}
        for j in group:
            key = keys[j]
            if key in lookup:
                continue
            c, other = key
            subkeys = [(c, tuple(z for z, use in zip(other, pattern) if use)) for pattern in binary]
            lookup[key] = [[s in allow for s in subkeys] for allow in allowed]
        flags = np.stack([lookup[keys[j]] for j in group], axis=1)
        for k, seen in enumerate(flags):
            totals[k] += int((~seen[:, 0]).sum())
        flags[:, :, 0] = True
        ary[f'cover{m}'] = flags
    print(name, 'missing centers', totals)
    np.savez_compressed(dest, **ary)
    print(sha256(dest.read_bytes()).hexdigest(), flush=True)


def layers(x):
    return x / (1. + np.exp(-x))


def eval_masks(archive, m, sl, net):
    idx = archive[f'index{m}'][sl]
    d = int(archive['width'])
    c = archive['center'][idx]
    z = archive[f'color{m}'][sl]
    w = net['0.weight'].T
    base = w[c] + net['0.bias'] + w[d+c]*archive['self1'][idx, None] + w[2*d+c]*archive['self2'][idx, None]
    delta = w[d+z]*archive[f'w1_{m}'][sl, :, None] + w[2*d+z]*archive[f'w2_{m}'][sl, :, None]
    mask = masks(m).astype(float)
    x = base[:, None, :] + (mask @ delta)
    h = layers(x.reshape(-1, 64))
    h = layers(h @ net['2.weight'].T + net['2.bias'])
    return (h @ net['4.weight'].T + net['4.bias']).reshape(len(idx), 2**m)


def calculate(archive, n, network):
    count = archive['count']
    first = np.cumsum(count) - count
    outputs = np.empty((count.sum(), len(NAMES)))
    seen_flags = np.zeros(len(outputs), dtype=bool)
    required = np.zeros(len(outputs), dtype=bool)
    assigned = np.zeros(len(outputs), dtype=int)
    check = 0.
    for key in archive:
        if not key.startswith('index'):
            continue
        m = int(key[5:])
        group = archive[key]
        size = masks(m).sum(axis=1)
        keep = size <= 3
        weights = [int(k == m) for k in size]
        if m > 3:
            weights = [(-1)**(3-k)*comb(m-k-1, 3-k) if k <= 3 else 0 for k in size]
        known = archive[f'cover{m}'][SIZES.index(n)]
        required[group] = m > 3
        seen_flags[group] = ~known[:, -1]
        chunk = max(1, 32768 // (2**m))
        for off in range(0, len(group), chunk):
            sl = slice(off, off+chunk)
            indices = group[sl]
            assigned[indices] += 1
            raw = eval_masks(archive, m, sl, network)
            coef = raw.copy()
            # Boolean-lattice finite differences, one non-central species at a time.
            for k in range(m):
                v = coef.reshape(len(indices), -1, 2, 2**k)
                v[:, :, 1] -= v[:, :, 0]
            direct = raw @ np.array(weights, dtype=float)
            four = coef[:, keep].sum(axis=1)
            check = max(check, abs(four - direct).max(), abs(coef.sum(axis=1) - raw[:, -1]).max())
            supported = known[sl]
            outputs[indices] = np.column_stack([raw[:, -1], four, (coef*supported).sum(axis=1),
                                                coef[:, size<=2].sum(axis=1), abs(coef[:, ~keep]).sum(axis=1),
                                                (abs(coef)*~supported).sum(axis=1)])
    assert np.all(assigned == 1) and check < 1.e-9 and np.isfinite(outputs).all()
    result = np.add.reduceat(outputs, first, axis=0) / count[:, None]
    assert np.max(abs(result[:, 0] - network['pred'])) < 1.e-5
    assert np.all(abs(result[:, 0] - result[:, 1]) <= result[:, 4]+1.e-9)
    assert np.all(abs(result[:, 0] - result[:, 2]) <= result[:, 5]+1.e-9)
    return result, np.add.reduceat(required, first), np.add.reduceat(seen_flags, first), check


def run(name, rebuild):
    dest = DEST / (name + '-features.npz')
    if rebuild:
        pack(name, dest)
    with np.load(dest, allow_pickle=False) as f:
        archive = dict(f)
    for n in SIZES:
        values = []
        for seed in SEEDS if name=='OQ' else PRIOR:
            src = fit('graph' if name=='OQ' else 'MP', n, seed)
            with np.load(src, allow_pickle=False) as f:
                network = {k: f[k].astype(float) for k in f.files if k.endswith(('weight','bias')) or k=='pred'}
            out, exposure, unseen, check = calculate(archive, n, network)
            print(name, n, seed, 'coefficient error', check, 'raw max', abs(network['pred']-out[:,0]).max(),
                  '5+ sites', exposure.sum(), 'unseen', unseen.sum(), flush=True)
            values.append(out)
        path = DEST / f'{name}-{n}.npz'
        np.savez_compressed(path, outputs=np.stack(values), names=NAMES, exposure=exposure, unseen=unseen)
        print(path.name, sha256(path.read_bytes()).hexdigest(), flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('dataset', choices=['MP','OQ'])
    cli.add_argument('--pack', action='store_true')
    args = cli.parse_args()
    verify()
    DEST.mkdir(exist_ok=True)
    run(args.dataset, args.pack)
