"""Matched conditional results of removing species interactions from the locked functions."""
from itertools import product
from hashlib import sha256
import numpy as np

from freeze import SIZES, HERE, verify
from panels import labels, index_rows, overlap
from score import write, means, intervals

DEST = HERE/'interaction'


def aggregate(name, group, side, ix, f, values, y, exposure, tol):
    ans = []
    base = values[:,ix,0]
    truth = y[ix]
    for mode, idx, bound in (('order4', 1, 4), ('seen', 2, 5), ('order3', 3, None)):
        modified = values[:,ix,idx]
        distance = abs(modified - base)
        raw = abs(base-truth)
        alt = abs(modified-truth)
        common = dict(dataset=name, cohort=group, side=side, method=mode, tolerance=tol,
                      count=len(ix), formulas=len(set(f[ix])))
        success = raw < tol
        for sel, n in [([0],20000), ([1],55000), ([0,1],'both')]:
            if group == '20k' and n != 20000 or group == '55k' and n != 55000:
                continue
            ok = np.all(success[sel], axis=0)
            good = np.all(alt[sel] < tol, axis=0)
            change = distance[sel].max(axis=0)
            loss = raw[sel].max(axis=0)
            edited = alt[sel].max(axis=0)
            affected = np.all(exposure[sel][:, ix] > 0, axis=0)
            row = dict(**common, size=n, baseline=ok.sum(), edited=good.sum(),
                       both_hit=(ok & good).sum(), lost=(ok & ~good).sum(), gained=(good & ~ok).sum(),
                       raw_mae=loss.mean(), edited_mae=edited.mean(), mean_abs_change=change.mean(),
                       median_abs_change=np.median(change), p95_abs_change=np.quantile(change,.95),
                       has5=affected.sum(), has5_hits=(ok & affected).sum())
            if bound is not None:
                exact = np.all(alt[sel] + distance[sel] < tol, axis=0)
                arbitrary = np.all(alt[sel] + values[sel][:,ix,bound] < tol, axis=0)
                assert not np.any((arbitrary & ~exact) | (exact & ~ok))
                row.update(bounded_shared=exact.sum(), bounded_terms=arbitrary.sum(),
                           bounded_terms_has5=(arbitrary & affected).sum(),
                           bounded_shared_has5=(exact & affected).sum())
            delta = np.column_stack([edited-loss, good.astype(int)-ok.astype(int), change])
            if group != 'all' and tol==.1:
                _, vec = means(delta, f[ix])
                row.update(intervals(vec, ['loss_change','hit_change','shift']))
            ans.append(row)
    return ans


def structure_pairs(name, keys, lo, hi, forecast, y):
    pairs = []
    for k in np.unique(keys[lo]):
        pairs.extend(product(lo[keys[lo]==k], hi[keys[hi]==k]))
    i,j = np.array(pairs).T
    gap = y[j]-y[i]
    rows = []
    for index, mode in enumerate(['raw','order4','seen','order3']):
        predicted = forecast[:,j,index]-forecast[:,i,index]
        advantage = abs(gap)-abs(predicted-gap)
        _, grp = means(np.column_stack([advantage.T, advantage[1]-advantage[0]]), keys[i])
        rows.append(dict(dataset=name, method=mode, pairs=len(i), formulas=len(grp),
                         **intervals(grp, ['adv20','adv55','gain'])))
    return rows


def main():
    verify()
    results, pairs, detail = [], [], []
    for name in ['OQ', 'MP']:
        table, rows, ids, keys, p = index_rows(name)
        pred, count, unseen = [], [], []
        for n in SIZES:
            path = DEST/f'{name}-{n}.npz'
            print(path.name, sha256(path.read_bytes()).hexdigest())
            with np.load(path, allow_pickle=False) as archive:
                pred.append(archive['outputs'].mean(axis=0))
                count.append(archive['exposure'])
                unseen.append(archive['unseen'])
        y = labels(name, rows)
        pred = np.array(pred)
        count = np.array(count)
        np.testing.assert_array_equal(count[0], count[1])
        assert (unseen[1]<=unseen[0]).all()
        for j, r in enumerate(table):
            rec = dict(dataset=name, entry=ids[j], formula=keys[j], sites=r['sites'], five=count[0,j], y=y[j])
            for i,n in enumerate(SIZES):
                rec[f'unseen{n}'] = unseen[i][j]
                for col, vector in enumerate(['raw','order4','seen','order3','bound4','boundseen']):
                    rec[vector+str(n)] = pred[i,j,col]
            detail.append(rec)
        for label, i, j in [('20k',0,0), ('55k',1,1), ('fixed',0,1)]:
            lo, hi = overlap(keys, p[i]<.5, p[j]>=.5)
            if label == 'fixed':
                pairs.extend(structure_pairs(name,keys,lo,hi,pred,y))
            for (side, ix), tol in product([('low',lo),('high',hi)], [.1,.05]):
                results.extend(aggregate(name,label,side,ix,keys,pred,y,count,tol))
        for tol in [.1,.05]:
            results.extend(aggregate(name,'all','all',np.arange(len(keys)),keys,pred,y,count,tol))
    for r in results:
        if r['cohort']=='fixed' and r['size']=='both' and r['tolerance']==.1:
            print(*[r.get(k, '-') for k in ['dataset','side','method','count','baseline','edited',
                  'both_hit','has5','has5_hits','bounded_shared','bounded_terms','bounded_terms_has5',
                  'mean_abs_change']])
    write('interaction/results.csv', results)
    write('interaction/gaps.csv', pairs)
    write('interaction/structures.csv', detail)
    print('PASS', len(detail), len(results), len(pairs))


if __name__ == '__main__':
    main()
