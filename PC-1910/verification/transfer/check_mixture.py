"""Exact checks of attainable energies and outer bounds with no optimization solver."""
import csv
from fractions import Fraction as Q
import json
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parent
OUT = D/'mixture'


def read(file):
    with file.open(newline='') as f:
        return list(csv.DictReader(f))


def endpoint(proof,source,compatible,target,energy,sign):
    choice = proof['rows']
    weights = [Q(w) for w in proof['weights']]
    assert set(choice)<=set(compatible) and len(weights)==len(choice)
    assert min(weights)>0 and sum(weights)==1
    dual = proof['dual']
    assert len(dual)==len(target) and all(type(a)==int for a in dual)
    # Columns are exact atom counts. Use Python integers for all dual tests.
    for j in compatible:
        counts = source[j]
        a,b = float(energy[j]).as_integer_ratio()
        left = sum(x*z for x,z in zip(counts,dual))*b
        right = sign*a*10**10*sum(counts)
        assert left<=right
    bound = sum(z*w for z,w in zip(target,dual))/10**10
    assert bound==Q(proof['bound'])
    for k,goal in enumerate(target):
        fraction = sum(w*Q(source[j][k],sum(source[j])) for j,w in zip(choice,weights))
        assert fraction==goal
    value = sign*sum(w*Q(float(energy[j])) for j,w in zip(choice,weights))
    assert value==Q(proof['feasible'])
    assert 0<=value-bound<Q(1,10**7)
    return bound, value-bound


def verify(ds,n):
    with np.load(D/f'hull/{ds}-{n}-panel.npz') as f:
        counts = f['counts']
        identifiers = [str(v) for v in f['id']]
    records = json.loads((OUT/f'{ds}-{n}.json').read_text())
    with np.load(OUT/f'{ds}-{n}.npz') as f:
        energies = {key:f[key] for key in ('reference','network')}
        assert len(np.unique(f['row']))==n
    data = {r['id']:r for r in read(D/'hull/cases.csv') if r['dataset']==ds}
    result = {r['id']:r for r in read(OUT/'cases.csv') if r['dataset']==ds}
    assert set(data)==set(result)==set(identifiers)
    assert set(records)=={k for k,v in data.items() if v[f'composition_{n}']=='1'}
    max_gap = Q(0)
    cache = {}
    for i,name in enumerate(identifiers):
        if name not in records:
            continue
        item = records[name]
        obs = Q(float(data[name]['y']))
        pred = Q(float(data[name][f'mean_pred_{n}']))
        target = counts[n+i].tolist()
        selected = [j for j,x in enumerate(target) if x]
        assert item['elements']==selected
        reduced = tuple(Q(target[k],sum(target)) for k in selected)
        key = (tuple(selected),reduced)
        if key not in cache:
            forbidden = [j for j,x in enumerate(target) if not x]
            ix = np.flatnonzero(~counts[:n,forbidden].any(axis=1)).tolist()
            assert len(ix)==item['eligible']
            rows = {j:counts[j,selected].tolist() for j in ix}
            limits = {}
            for mode,values in energies.items():
                ends = []
                for sign,proof in zip((1,-1),item['results'][mode]):
                    edge,delta = endpoint(proof,rows,ix,reduced,values,sign)
                    max_gap = max(max_gap,delta)
                    ends.append(sign*edge)
                limits[mode]=ends
            cache[key] = item, limits
        first,limits = cache[key]
        assert first==item
        for mode,(lo,hi) in limits.items():
            assert lo<=hi
            for label,t in [('error',obs),('reach',pred)]:
                bound = max(Q(0),lo-t,t-hi)
                assert float(bound)==float(result[name][f'{mode}_{label}_{n}'])
                for tol in [Q(1,10),Q(1,20)]:
                    assert abs(bound-tol)>Q(1,10**7)
    print(ds,n,len(records),'cases',len(cache),'unique LP sets, max bracket',float(max_gap))


if __name__=='__main__':
    for dataset in ['OQ','MP','U5']:
        for size in [20000,55000]:
            verify(dataset,size)
    print('PASS rational dual bounds, primal mixtures, eligibility and scalar distances')
