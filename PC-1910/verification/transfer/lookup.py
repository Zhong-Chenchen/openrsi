"""Evaluate only trained site functions, including 1, 5 and 20-neighbor alternatives."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import shutil
import sys

import numpy as np
from scipy.spatial import cKDTree

from freeze import HERE, SIZES, SEEDS, PRIOR, fit, read, verify
from panels import index_rows, overlap
from intervene import calculate, pack_sites, NAMES

sys.path.insert(0, str(Path.cwd()/'scripts'))
from coverage_sites import descriptors
from graphs import Graphs

OUT = HERE/'lookup'
MODES = ['one', 'five', 'twenty', 'refine5']


def panel(name):
    if name != 'U5':
        return index_rows(name)
    table = read(Path('evidence/coverage/J5.csv'))
    rows = np.array([int(r['row']) for r in table])
    p = np.array([[int(r[f'poor{n}'])/int(r['sites']) for r in table] for n in SIZES])
    return table, rows, np.array([r['id'] for r in table]), np.array([r['formula'] for r in table]), p


def network_files(name, n):
    if name == 'U5':
        return [OUT/f'U5-{n}-graph-{s}.npz' for s in range(1910, 1913)]
    if name == 'OQ':
        return [fit('graph', n, s) for s in SEEDS]
    return [fit('MP', n, s) for s in PRIOR]


def readout(g, sites, files):
    results = []
    for path in files:
        with np.load(path) as f:
            net = {k:f[k].astype(float) for k in f.files if k.endswith(('weight','bias'))}
        scores = []
        for offset in range(0, len(sites), 32768):
            x = g.x[sites[offset:offset+32768]]
            for stage in ['0', '2', '4']:
                x = x @ net[stage+'.weight'].T + net[stage+'.bias']
                if stage != '4':
                    x /= 1. + np.exp(-x)
            scores.append(x[:,0])
        results.append(np.concatenate(scores))
    return np.mean(results, axis=0)


def retrieve(g, desc, tr, test):
    # Preserve site multiplicity, handle rare center species and retain tied distances.
    dist = np.full((len(test), 20), np.inf)
    which = np.full((len(test), 20), -1, dtype=np.int64)
    train_z, test_z = g.central[tr], g.central[test]
    for z in np.unique(test_z):
        query = np.where(test_z==z)[0]
        cand = tr[train_z==z]
        if not len(cand):
            print('missing', z, len(query), flush=True)
            continue
        k = min(20, len(cand))
        d, ix = cKDTree(desc[cand]).query(desc[test[query]], k=list(range(1,k+1)), workers=1)
        which[query, :k] = cand[ix]
        dist[query, :k] = d
    assert np.all(np.isfinite(dist[:,0])), 'unavailable center, report separately'
    # Full radial distances restricted to the short list. Use stable sorting for ties.
    fine = np.full_like(dist, np.inf)
    for start in range(0, len(which), 2048):
        chunk = slice(start, start+2048)
        a, b = np.where(which[chunk]>=0)
        residual = g.x[test[chunk][a]] - g.x[which[chunk][a,b]]
        fine[chunk][a,b] = np.sqrt(np.asarray(residual.multiply(residual).sum(axis=1)).ravel())
    order = np.argsort(fine, axis=1, kind='stable')[:, :5]
    return which, dist, order


def geometry(name, table, ix):
    g = Graphs.load({'OQ':'transfer-O5','MP':'M','U5':'J'}[name])
    if name == 'OQ':
        tr, test = np.arange(55000), np.arange(57500, 57500+len(ix))
        cutoff = json.loads(Path('evidence/oqmd/coverage-full.json').read_text())['threshold']
    else:
        with np.load('.cache/features/'+('M' if name=='MP' else 'J')+'5_sites.npz') as f:
            tr, test, cutoff = f['tr'], f['te'], float(f['threshold'])
            np.testing.assert_array_equal(test, ix)
    np.testing.assert_array_equal(g.ids[test].astype(str), [r['id'] for r in table])
    return g, tr, test, cutoff


def anchor_jarvis(g, tr, te):
    dest = OUT/'U5-features.npz'
    pack_sites('U5', dest, g, tr, te)
    with np.load(dest) as a:
        archive = dict(a)
    for n in SIZES:
        values = []
        for path in network_files('U5', n):
            source = Path('.cache/models') / path.name
            if path.exists():
                assert path.read_bytes() == source.read_bytes()
            else:
                shutil.copyfile(source, path)
            with np.load(path) as net:
                weights = {k:net[k].astype(float) for k in net.files if k!='digest'}
            x, count, absent, check = calculate(archive, n, weights)
            print(path.name, check, 'max right', abs(x[:,0]-weights['pred']).max())
            values.append(x)
        np.savez_compressed(OUT/f'U5-{n}.npz', outputs=values, names=NAMES, exposure=count, unseen=absent)


def aggregate(scores, poor, neighbors, order, counts):
    starts = counts.cumsum()-counts
    def pooled(x):
        return np.add.reduceat(x, starts, axis=0) / counts[:,None]
    baseline = pooled(np.column_stack([scores*poor, scores*~poor]))
    stats = []
    for chosen in [neighbors[:,:1],neighbors[:,:5],neighbors,np.take_along_axis(neighbors, order, axis=1)]:
        values = np.column_stack([np.nanmin(chosen,axis=1), np.nanmean(chosen,axis=1), np.nanmax(chosen,axis=1)])
        assert np.isfinite(values).all()
        stats.append([pooled(values*flag[:,None]) for flag in (poor, ~poor)])
    return baseline, np.array(stats)


def run(name):
    table, ix, _, keys, p = panel(name)
    g, tr, te, cutoff = geometry(name, table, ix)
    test = g.sites(te)
    counts = np.diff(g.offsets)[te]
    desc = descriptors(g)
    if name == 'U5':
        anchor_jarvis(g, tr, te)
    lo, hi = overlap(keys,p[0]<.5,p[1]>=.5)
    fixed = np.sort(np.r_[lo,hi])
    subset = np.repeat(np.isin(np.arange(len(te)),fixed),counts)
    for n in SIZES:
        actual = g.sites(tr[:n])
        idx, dist, order = retrieve(g,desc,actual,test)
        poor = dist[:,0] > cutoff
        total = np.add.reduceat(poor, counts.cumsum()-counts)
        np.testing.assert_array_equal(total,[int(r[f'poor{n}']) for r in table])
        valid = idx>=0
        assert np.isin(idx[valid], actual).all()
        assert np.all(((g.central[idx] == g.central[test,None]) | ~valid))
        used = np.unique(np.r_[test, idx[valid]])
        signal = np.full(len(g.central), np.nan)
        signal[used] = readout(g, used, network_files(name,n))
        neighbors = np.where(valid,signal[idx],np.nan)
        base, stats = aggregate(signal[test],poor,neighbors,order,counts)
        other = HERE/'interaction' if name != 'U5' else OUT
        with np.load(other/f'{name}-{n}.npz') as arch:
            err = abs(base.sum(axis=1)-arch['outputs'].mean(axis=0)[:,0]).max()
            assert err < 1.e-10, err
        out = OUT/f'lookup-{name}-{n}.npz'
        np.savez_compressed(out, rows=ix, baseline=base, metrics=stats, choices=MODES, nsites=counts,
                            poor=total, cutoff=cutoff, sizes=valid.sum(axis=1), fixed=fixed,
                            actual=signal[test[subset]], poor_mask=poor[subset],
                            indices=idx[subset], distances=dist[subset], neighbors=neighbors[subset],
                            order=order[subset])
        print(out.name, 'sites',len(idx), 'poor',poor.sum(), 'fewer 20', (~valid[:,-1]).sum(),
              'max error',err,sha256(out.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    cli = ArgumentParser()
    cli.add_argument('names', nargs='+', choices=['OQ','MP','U5'])
    args = cli.parse_args()
    verify()
    OUT.mkdir(exist_ok=True)
    for name in args.names:
        run(name)
