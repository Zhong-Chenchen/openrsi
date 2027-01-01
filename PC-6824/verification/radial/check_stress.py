"""Independent deletion audit with long doubles, exact witnesses and small exhaustive panels."""
from fractions import Fraction
from itertools import combinations
import json

import numpy as np
from numerical_audit import HERE, read_reference, table


def check_small():
    rng = np.random.default_rng(682475)
    count = 0
    for _ in range(10):
        probe = rng.integers(-10,11,6).tolist()
        residual = rng.integers(-20,21,7).tolist()
        baseline = rng.integers(0,21,7).tolist()
        groups = [0,1,2,3,0,1,2]
        for k in range(6):
            shifts = {Fraction(sum(v),len(v)) for n in range(6-k,7) for v in combinations(probe,n)}
            for h in range(4):
                worst = min(sum(b-abs(r-c) for b,r,g in zip(baseline,residual,groups) if g not in deleted)
                            for c in shifts for i in range(h+1) for deleted in combinations(range(4),i))
                extremes = []
                for c in (min(shifts),max(shifts)):
                    values = [sum(b-abs(r-c) for b,r,g in zip(baseline,residual,groups) if g==j)
                              for j in range(4)]
                    extremes.append(sum(values)-sum(sorted([max(v,0) for v in values],reverse=True)[:h]))
                assert min(extremes)==worst
                count += 1
    print('Exhaustive worst retained totals',count)


def vector(seed,n):
    with np.load(HERE/'forecasts'/f'cuda-{seed}-{n}.npz') as data:
        np.testing.assert_array_equal(data['entry_id'],ids)
        return data['values'][:,0].astype(np.longdouble)


def check_examples(seed, size, a, b, groups):
    cal = {int(ids[i]):Fraction(float(b[i]))-Fraction(float(a[i])) for i in range(256)}
    raw = [Fraction(float(b[i]))-Fraction(float(y[i])) for i in keep]
    small = [Fraction(float(a[i]))-Fraction(float(y[i])) for i in keep]
    for example in witnesses:
        if example['seed']!=seed or example['n_train']!=size:
            continue
        dropped = set(example['deleted_calibration_ids'])
        assert dropped<=cal.keys() and len(dropped)==example['k']
        c = sum(v for key,v in cal.items() if key not in dropped)/(256-len(dropped))
        assert float(c)==example['shift']
        remove = set(example['deleted_validation_systems'])
        assert len(remove)==example['minimum_deletions']<len(groups)
        assert remove<=groups
        base = small if example['comparator']=='small' else raw
        net = sum(abs(u)-abs(v-c) for i,u,v in zip(keep,base,raw) if names[i] not in remove)
        assert net<=0 and net*example['unit']==example['remaining']


check_small()
ids,y,_,names,panels = read_reference()
keep = panels['disjoint']
groups, inverse = np.unique(names[keep],return_inverse=True)
idx = np.argsort(inverse)
starts = np.r_[0,1+np.flatnonzero(np.diff(inverse[idx]))]
assert len(starts)==5564
witnesses = json.loads((HERE/'stress-witnesses.json').read_text())
rows = table(HERE/'stress.csv')
assert len(rows)==4096 and len(witnesses)==32
for seed in (42,123):
    a = vector(seed,8036)
    for size in (24110,80366):
        b = vector(seed,size)
        check_examples(seed,size,a,b,set(groups))
        delta = np.sort((b-a)[:256])
        residuals = (b-y)[keep][idx]
        for label, ref in [('small',a),('large',b)]:
            baseline = abs((ref-y)[keep][idx])
            by_key = {(row['side'],int(row['k'])):row for row in rows
                      if (int(row['seed']),int(row['n_train']),row['comparator'])==(seed,size,label)}
            frontier = []
            for k in range(256):
                candidates = []
                for side, x in [('low',delta[:256-k]),('high',delta[k:])]:
                    row = by_key[side,k]
                    shift = x.mean()
                    assert abs(shift-float(row['shift']))<1e-14
                    losses = baseline-abs(residuals-shift)
                    ordered = np.sort(np.add.reduceat(losses,starts))
                    # Keep the smallest group totals, accumulating from the adverse end.
                    prefix = np.cumsum(ordered)
                    valid = np.flatnonzero(prefix<=0)
                    h = len(groups)-1-valid[-1] if len(valid) else len(groups)
                    assert h==int(row['minimum_deletions'])
                    scale = int(row['unit'])
                    assert abs(float(prefix[-1])-int(row['total'])/scale)<1e-10
                    if h:
                        assert int(row['previous'])>0
                        assert abs(float(prefix[len(groups)-h])-int(row['previous'])/scale)<1e-10
                    if h<len(groups):
                        assert int(row['remaining'])<=0
                        assert abs(float(prefix[len(groups)-h-1])-int(row['remaining'])/scale)<1e-10
                    candidates.append(h)
                frontier.append(min(candidates))
            entry, = [r for r in table(HERE/'stress-summary.csv') if
                      (int(r['seed']),int(r['n_train']),r['comparator'])==(seed,size,label)]
            assert [int(entry[x]) for x in ('h0','h16','h32')]==[frontier[i] for i in (0,16,32)]
            assert int(entry['k0'])==next((i for i,v in enumerate(frontier) if v==0),256)
            print(seed,size,label,frontier[0],frontier[16],entry['k0'],flush=True)
print('PASS 4096 exact-frontier entries, 32 exact adverse witnesses and 240 exhaustive cases')
