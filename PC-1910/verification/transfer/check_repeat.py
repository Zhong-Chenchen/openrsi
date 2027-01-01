"""Recheck the source-draw panels, forecasts, coverage, dual and primal evidence."""
import argparse
from collections import defaultdict
from fractions import Fraction as Q
import json
import numpy as np
from scipy.special import expit

from check_hull import load, ROOT
from check_mixture import endpoint

OUT = ROOT/'replications'


def verify_site_data(draw,pack):
    # Expand the original CSR in its local alphabet, then restore the missing
    # feature coordinates by three independent sparse multiplies.
    from graphs import Graphs
    from scipy.spatial import cKDTree
    g = Graphs.load(f'replication-{draw}')
    np.testing.assert_array_equal(g.ids,pack['ids'])
    with np.load('.cache/features/transfer-O5.npz') as a:
        index = np.searchsorted(a['alphabet'],g.alphabet)
    width = len(g.alphabet)
    x = [g.x[:,b*width:(b+1)*width] for b in range(3)]
    z = index[g.central]
    rng = np.random.default_rng(5963)
    v = rng.standard_normal((85,7))
    v /= np.sqrt((v*v).sum(axis=1))[:,None]
    desc = np.column_stack([block@v[index] for block in x[1:]])
    start = g.offsets[57500]
    ng = np.diff(g.offsets[57500:])
    np.testing.assert_array_equal(ng,pack['counts'][57500:].sum(axis=1))
    baseline = np.repeat(np.arange(len(g.ids)),np.diff(g.offsets))
    full = np.zeros_like(pack['counts'])
    np.add.at(full,(baseline,z),1)
    np.testing.assert_array_equal(full,pack['counts'])
    for i,n in enumerate((20000,55000)):
        d = np.full(sum(ng),np.inf)
        for species in np.unique(z[start:]):
            query = np.where(z[start:]==species)[0]
            train = np.where(z[:g.offsets[n]]==species)[0]
            if len(train):
                d[query] = cKDTree(desc[train],leafsize=30).query(desc[start+query])[0]
        mask = d>.8225814050621225
        np.testing.assert_array_equal(np.add.reduceat(mask,ng.cumsum()-ng),pack['poor'][i])
        for seed in (1910,1911,1912):
            with np.load(OUT/f'graph-{draw}-{n}-{seed}.npz') as model:
                w = model['0.weight'].astype(float)
                a = sum(block[start:]@w[:,b*85+index].T for b,block in enumerate(x))+model['0.bias']
                b = (a*expit(a))@model['2.weight'].astype(float).T + model['2.bias']
                c = (b*expit(b))@model['4.weight'].astype(float).T + model['4.bias']
                pred = np.add.reduceat(c.ravel(),ng.cumsum()-ng)/ng
                err = float(np.max(abs(pred-model['pred'])))
                assert err<1e-5
                print(draw,n,seed,'max forecast discrepancy',err,flush=True)


def verify(draw,full):
    rows = [r for r in load(OUT/'cases.csv') if int(r['draw'])==draw]
    checks = json.loads((OUT/f'proof-{draw}.json').read_text())
    with np.load(OUT/f'input-{draw}.npz') as a:
        if full:
            verify_site_data(draw,a)
        count,ids,y = a['counts'],a['ids'][57500:],a['train_y']
        p = a['poor']/count[57500:].sum(axis=1)
    obs = np.array([float(r['e_form']) for r in load(ROOT/'outcomes.csv')])
    pred = []
    for n in [20000,55000]:
        seed_pred = []
        for s in [1910,1911,1912]:
            with np.load(OUT/f'graph-{draw}-{n}-{s}.npz') as f:
                seed_pred.append(f['pred'])
        pred.append(np.mean(seed_pred,axis=0))
    groups = defaultdict(list)
    for i,t in enumerate(count[57500:]):
        groups[tuple(t//np.gcd.reduce(t))].append(i)
    low,high = set(),set()
    for subset in groups.values():
        left = {i for i in subset if p[0,i]<.5}
        right = {i for i in subset if p[1,i]>=.5}
        if left and right:
            low |= left
            high |= right
    by_id = {int(k):j for j,k in enumerate(ids)}
    for side,ix in [('low',low),('high',high)]:
        assert ix=={by_id[int(r['id'])] for r in rows if r['side']==side}
    cache = {}
    for r in rows:
        i = by_id[int(r['id'])]
        target = count[57500+i]
        active = np.flatnonzero(target)
        z = tuple(Q(int(target[j]),int(sum(target))) for j in active)
        assert abs(float(r['max_loss'])-max(abs(v[i]-obs[i]) for v in pred))<1e-12
        for n in (20000,55000):
            key = r['formula']+'-'+str(n)
            if key not in cache:
                witness = checks[key]
                idx = np.flatnonzero(~count[:n,target==0].any(axis=1)).tolist()
                data = {j:count[j,active].tolist() for j in idx}
                if 'ends' in witness:
                    assert len(idx)==witness['eligible']
                    edges = [sgn*endpoint(proof,data,idx,z,y,sgn)[0]
                             for sgn,proof in zip((1,-1),witness['ends'])]
                    cache[key] = edges
                else:
                    if idx:
                        direction = witness['separator']
                        test = sum(w*c for w,c in zip(z,direction))
                        for vector in data.values():
                            assert Q(sum(v*c for v,c in zip(vector,direction)),sum(vector))<test
                    cache[key] = None
            if cache[key]:
                a,b = cache[key]
                value = Q(float(obs[i]))
                best = max(0,a-value,value-b)
                assert float(best)==float(r[f'floor_{n}'])
            else:
                assert not r[f'floor_{n}']
    assert set(cache)==set(checks)
    result = [r for r in load(OUT/'summary.csv') if int(r['draw'])==draw and r['cohort']=='high'][0]
    yes = [r for r in rows if r['side']=='high' and float(r['max_loss'])<.1 and
           all(float(r[f'floor_{n}'] or 0)>=.1 for n in (20000,55000))]
    assert len(yes)==int(result['both'])
    print(draw,'matched low',len(low),'high',len(high),'hits outside both',len(yes),'proofs',len(cache))


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--sites',action='store_true')
    options = cli.parse_args()
    for draw in (93255,93256):
        verify(draw,options.sites)
    print('PASS source-draw evidence')
