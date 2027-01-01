"""Repeat the OQMD graph fits on two different source samples. Run from PC-1910."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from hashlib import sha256
import multiprocessing as mp
import numpy as np
from scipy.sparse import csr_matrix

from freeze import HERE, OQ, SIZES, read, digest
from train import geometries, fit, prepare, build, Graphs, CACHE, descriptors, nearest, torch
from train import read as array

OUT = HERE/'replications'
TAU = .8225814050621225
SEEDS = [1910,1911,1912]


def draw_rows(draw):
    z, ptr = array('z'), array('ptr')
    bits = (np.uint64(1) << (z%64).astype(np.uint64))
    nelem = sum(np.bitwise_count(np.bitwise_or.reduceat(np.where(group,bits,0),ptr[:-1]))
                for group in (z<64,z>=64))
    pool = np.flatnonzero(~array('has_h') & (nelem<=4))
    base = np.random.default_rng(93254).permutation(pool)
    dev = base[55000:57500]
    tr = np.random.default_rng(draw).permutation(np.setdiff1d(pool,dev))[:55000]
    test = np.array([int(r['row']) for r in read(OQ)])
    rows = np.r_[tr, dev, test]
    assert len(set(rows))==69874
    print('draw',draw,'overlap with old',len(np.intersect1d(tr,base[:55000])),
          'input order',sha256(rows.tobytes()).hexdigest(),flush=True)
    return rows


def prepare_draw(draw):
    rows = draw_rows(draw)
    path = CACHE/f'replication-{draw}.npz'
    if not path.exists():
        build(geometries(rows),path)
    g = Graphs.load(path.stem)
    np.testing.assert_array_equal(g.ids,array('ids')[rows])
    assert all(len(key)<=4 for key in g.keys[:57500])
    assert all(len(key)>=5 for key in g.keys[57500:])
    # Preserve the original 85 species coordinates even if a source sample
    # omits a rare element (Kr in draw 93256). Missing columns carry zero.
    full = np.setdiff1d(np.unique(array('z')),[1])
    mapping = np.searchsorted(full,g.alphabet)
    np.testing.assert_array_equal(full[mapping],g.alphabet)
    if len(mapping)!=len(full):
        print('inserting empty species columns',np.setdiff1d(full,g.alphabet),flush=True)
        g.central = mapping[g.central]
        cols = g.x.indices
        remap = mapping[cols%len(mapping)]+len(full)*(cols//len(mapping))
        g.x = csr_matrix((g.x.data,remap,g.x.indptr),shape=(g.x.shape[0],3*len(full)))
        g.alphabet = full
    te = np.arange(57500,len(rows))
    target = g.sites(te)
    d = descriptors(g)
    counts = np.diff(g.offsets)
    starts = counts[te].cumsum()-counts[te]
    poor = []
    for n in SIZES:
        dist = nearest(d,g.central,g.sites(np.arange(n)),target)[0]
        above = np.add.reduceat((dist>TAU).astype(int),starts)
        poor.append(above)
        print(draw,n,'poor sites',above.sum(),'at least half',sum(2*above>=counts[te]),flush=True)
    assert np.all(poor[0]>=poor[1])
    counts_z = np.zeros((len(rows),len(g.alphabet)),dtype=np.int32)
    np.add.at(counts_z,(np.repeat(np.arange(len(rows)),counts),g.central),1)
    y = array('source_y')[rows[:55000]]
    out = OUT/f'input-{draw}.npz'
    np.savez_compressed(out,rows=rows,ids=g.ids,counts=counts_z,poor=poor,train_y=y,threshold=TAU)
    return g,te,y


def train_seed(seed):
    for n in SIZES:
        out = OUT/f'graph-{draw}-{n}-{seed}.npz'
        if out.exists():
            with np.load(out) as arc:
                assert str(arc['source'])==signature
            continue
        with out.with_suffix('.txt').open('w') as stream, redirect_stdout(stream):
            pred,weights = fit(pack,train_y[:n],n,indices,seed)
            assert len(pred)==12374 and np.isfinite(pred).all()
            with out.with_suffix('.tmp').open('wb') as f:
                np.savez_compressed(f,source=signature,pred=pred,**weights)
            out.with_suffix('.tmp').replace(out)
        print(draw,n,seed,digest(out),flush=True)


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('draw',type=int,choices=[93255,93256])
    draw = cli.parse_args().draw
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    OUT.mkdir(exist_ok=True)
    graph,te,y = prepare_draw(draw)
    signature = digest(OUT/f'input-{draw}.npz')
    pack = prepare(graph,np.r_[0:55000,te],False)
    train_y = torch.tensor(y,dtype=torch.float32)
    indices = np.arange(55000,55000+len(te))
    with ProcessPoolExecutor(max_workers=3,mp_context=mp.get_context('fork')) as pool:
        list(pool.map(train_seed,SEEDS))
    print('PASS',draw)
