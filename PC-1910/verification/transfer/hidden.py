"""Construct the last 32 pooled features for every actual training row and matched test row."""
from argparse import ArgumentParser
from pathlib import Path
import json
import numpy as np

from freeze import HERE, SIZES, digest
from lookup_lock import validate
from panels import overlap
from lookup import geometry, network_files, panel

DEST = HERE/'hull'
CACHE = Path('.cache/features')


def representation(g, rows, network):
    with np.load(network) as f:
        net = {k: f[k].astype(float) for k in f.files if k.endswith(('weight','bias')) or k=='pred'}
    output = []
    for begin in range(0,len(rows),1024):
        chunk = rows[begin:begin+1024]
        counts = np.diff(g.offsets)[chunk]
        z = g.x[g.sites(chunk)]
        for stage in ['0','2']:
            z = z @ net[stage+'.weight'].T + net[stage+'.bias']
            z = z / (1+np.exp(-z))
        output.append(np.add.reduceat(z, counts.cumsum()-counts, axis=0) / counts[:,None])
    return np.vstack(output), net


def chemistry(g, rows):
    elements = len(g.alphabet)
    site_counts = np.diff(g.offsets)[rows]
    counts = np.zeros((len(rows), elements), dtype=np.int32)
    np.add.at(counts,(np.repeat(np.arange(len(rows)),site_counts),g.central[g.sites(rows)]),1)
    np.testing.assert_array_equal(counts.sum(axis=1),site_counts)
    return counts


def run(name):
    table, ix, ids, keys, p = panel(name)
    g,tr,te,_ = geometry(name,table,ix)
    lo,hi = overlap(keys,p[0]<.5,p[1]>=.5)
    fixed = np.r_[lo,hi]
    for n in SIZES:
        source = np.r_[tr[:n],te[fixed]]
        counts = chemistry(g,source)
        assert (np.count_nonzero(counts[:n], axis=1)<=4).all()
        assert (np.count_nonzero(counts[n:], axis=1)>=5).all()
        np.savez_compressed(DEST/f'{name}-{n}-panel.npz', rows=source, counts=counts, index=fixed,
                            id=ids[fixed], low=len(lo), alphabet=g.alphabet)
        for network in network_files(name,n):
            seed = int(network.stem.split('-')[-1])
            path = DEST / f'{name}-{n}-{seed}.npz'
            x, net = representation(g,source,network)
            err = abs((x[n:] @ net['4.weight'].T + net['4.bias'])[:,0]-net['pred'][fixed]).max()
            assert err < 1e-5 and np.isfinite(x).all()
            np.save(CACHE/('hidden-'+path.stem+'.npy'),x,allow_pickle=False)
            # Per-coordinate bounds make it possible to recheck separation without
            # storing all train vectors in full precision.
            scale = np.max(abs(x[:n]),axis=0)/32760.
            scale[scale==0] = 1.
            quantized = np.rint(x[:n]/scale).astype(np.int16)
            limit = abs(quantized*scale-x[:n]).max(axis=0) + 1e-13
            np.savez_compressed(path, query=x[n:], train=quantized, scale=scale, limit=limit,
                                readout=net['4.weight'][0], bias=net['4.bias'], network=digest(network))
            print(path.name, 'readout error',err,'rounding norm',np.linalg.norm(limit),flush=True)


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('names', nargs='+', choices=['U5','OQ','MP'])
    validate()
    DEST.mkdir(exist_ok=True)
    for ds in cli.parse_args().names:
        run(ds)
