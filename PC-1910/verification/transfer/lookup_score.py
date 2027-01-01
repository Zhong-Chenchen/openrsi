"""Exact nearest-site interpolation intervals and reference evaluation, by matched formula."""
from itertools import product
from pathlib import Path
import numpy as np

from freeze import SIZES, read
from lookup_lock import validate, DIR
from panels import overlap, labels
from score import write, intervals, means
from interaction_score import aggregate, structure_pairs
from lookup import panel, MODES


def targets(name, rows):
    if name != 'U5':
        return labels(name,rows)
    y = {int(r['row']): float(r['uniform']) for r in read(Path('evidence/pairwise/labels-J5.csv'))}
    assert set(y) == set(rows)
    return np.array([y[j] for j in rows])


def archive(name,rows):
    parts, stats = [], []
    for size in SIZES:
        with np.load(DIR/f'lookup-{name}-{size}.npz') as f:
            np.testing.assert_array_equal(f['rows'], rows)
            assert f['choices'].tolist() == MODES
            parts.append(f['baseline'])
            stats.append(f['metrics'])
    return np.array(parts),np.array(stats)


def bounds(base, stats, mode, gate):
    values = stats[:,MODES.index(mode)]
    if gate=='poor':
        return values[:,0] + base[:,:,1,None]
    if gate=='covered':
        return values[:,1] + base[:,:,0,None]
    return values.sum(axis=1)


def classify(raw, bound, y):
    low, pred, high = np.moveaxis(bound,-1,0)
    assert np.all((low <= pred+1e-12)&(pred <= high+1e-12))
    best = np.maximum(np.maximum(low-y,y-high),0.)
    worst = np.maximum(abs(low-y),abs(high-y))
    assert np.all((best <= abs(pred-y)+1e-12)&(abs(pred-y) <= worst+1e-12))
    return np.stack([abs(raw-y),abs(pred-y),best,worst],axis=-1)


def summary(meta, indices, keys, loss, tol):
    raw, applied, minimum, maximum = loss[:,indices].max(axis=0).T
    ok, hit, possible, sure = (x<tol for x in [raw,applied,minimum,maximum])
    assert np.all(~sure | hit) and np.all(~hit | possible)
    item = dict(**meta, tolerance=tol, crystals=len(indices), formulas=len(set(keys[indices])),
                raw_mae=raw.mean(), edited_mae=applied.mean(), best_mae=minimum.mean(),
                worst_mae=maximum.mean(), raw_ok=ok.sum(), mean_ok=hit.sum(), retained=(ok & hit).sum(),
                lost=(ok & ~hit).sum(), gained=(~ok & hit).sum(), robust=sure.sum(),
                raw_robust=(ok & sure).sum(), compatible=possible.sum(), raw_excluded=(ok & ~possible).sum())
    if tol==.1:
        matrix = np.column_stack([applied-raw,hit.astype(float)-ok,ok & ~possible])
        _, values = means(matrix,keys[indices])
        item.update(intervals(values,['loss_change','hit_change','raw_and_excluded']))
    return item


def gap(name, keys, lo, hi, pred, y, method, gate):
    pairs = [(i,j) for i in lo for j in hi if keys[i]==keys[j]]
    i,j = np.array(pairs).T
    d = y[j]-y[i]
    residual = abs(pred[:,j]-pred[:,i]-d)
    advantage = abs(d)-residual
    _, estimates = means(np.column_stack([advantage.T,advantage[1]-advantage[0]]),keys[i])
    return dict(dataset=name, method=method, gate=gate, pairs=len(i), formulas=len(estimates),
                **intervals(estimates,['adv20','adv55','gain']))


def jarvis(keys, y, groups):
    preds, exposure = [],[]
    for n in SIZES:
        with np.load(DIR/f'U5-{n}.npz') as data:
            preds.append(data['outputs'].mean(axis=0))
            exposure.append(data['exposure'])
    pred = np.array(preds)
    rows = []
    for cohort,(lo,hi) in groups.items():
        for (side,ix),tol in product([('low',lo),('high',hi)],[.1,.05]):
            rows.extend(aggregate('U5',cohort,side,ix,keys,pred,y,np.array(exposure),tol))
    write('lookup/jarvis-anchored.csv',rows)
    write('lookup/jarvis-gaps.csv',structure_pairs('U5',keys,*groups['fixed'],pred,y))
    for r in rows:
        if r['size']=='both' and r['tolerance']==.1 and r['side']=='high':
            print('U5',r['method'],r['count'],r['baseline'],r['edited'],r.get('bounded_terms'))


def main():
    validate()
    results, gaps, cases = [],[],[]
    for name in ('OQ','MP','U5'):
        table, rows, ids, keys, p = panel(name)
        groups = dict(fixed=overlap(keys,p[0]<.5,p[1]>=.5))
        for i, n in enumerate(SIZES):
            groups[str(n//1000)+'k'] = overlap(keys,p[i]<.5,p[i]>=.5)
        y = targets(name, rows)
        if name=='U5':
            jarvis(keys,y,groups)
        base, stats = archive(name,rows)
        raw = base.sum(axis=2)
        lo,hi = groups['fixed']
        gaps.append(gap(name,keys,lo,hi,raw,y,'raw','none'))
        for mode, gate in product(MODES,['poor','covered','all']):
            bound = bounds(base,stats,mode,gate)
            loss = classify(raw,bound,y)
            gaps.append(gap(name,keys,lo,hi,bound[:,:,1],y,mode,gate))
            for cohort, sides in groups.items():
                for side, ix in zip(['low','high'],sides):
                    if mode=='five' and gate=='poor' and cohort=='fixed':
                        for j in ix:
                            item = dict(dataset=name, side=side, id=ids[j], formula=keys[j], y=y[j])
                            for i, n in enumerate(SIZES):
                                item.update({f'p_{n}':p[i,j],f'raw_{n}':raw[i,j],f'min_{n}':bound[i,j,0],
                                             f'mean_{n}':bound[i,j,1], f'max_{n}':bound[i,j,2]})
                            cases.append(item)
                    for size, sel in [('both',[0,1]), ('20k',[0]), ('55k',[1])]:
                        if cohort!='fixed' and cohort!=size:
                            continue
                        meta = dict(dataset=name, cohort=cohort, side=side, size=size, method=mode, gate=gate)
                        for tol in [.1,.05]:
                            r = summary(meta,ix,keys,loss[sel],tol)
                            results.append(r)
                            if side=='high' and size=='both' and tol==.1 and (gate=='poor' or mode=='five'):
                                print(name,mode,gate,*(r[k] for k in ['crystals','raw_ok','mean_ok','retained',
                                      'raw_excluded','raw_robust','raw_mae','edited_mae']))
    write('lookup/results.csv',results)
    write('lookup/gaps.csv',gaps)
    write('lookup/fixed.csv',cases)
    print('PASS',len(results),len(gaps),len(cases))


if __name__=='__main__':
    main()
