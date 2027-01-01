"""Predeclared endpoints, selective prediction and formula-paired sampling."""
from collections import defaultdict
import csv
from itertools import product
import numpy as np

from freeze import HERE, SIZES, verify
from panels import index_rows, predictions, labels, supports, overlap

NBOOT = 3999
BOOT_SEED = 191057


def write(filename, records):
    dest = HERE / filename
    fields = list(dict.fromkeys(k for r in records for k in r))
    with dest.open('w', newline='') as f:
        writer = csv.DictWriter(f, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def means(values, labels):
    keys, groups = np.unique(labels, return_inverse=True)
    output = np.zeros((len(keys), values.shape[1]))
    np.add.at(output, groups, values)
    return keys, output / np.bincount(groups)[:, None]


def intervals(values, names):
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(values), (NBOOT, len(values)))
    low, high = np.quantile(values[idx].mean(axis=1), [.025, .975], axis=0)
    out = {}
    for j, name in enumerate(names):
        out[name] = values[:, j].mean()
        out[name+'_lo'], out[name+'_hi'] = low[j], high[j]
    return out


def metrics(loss):
    return dict(mae=loss.mean(), hits10=int((loss < .1).sum()), rate10=(loss < .1).mean(),
                hits05=int((loss < .05).sum()), rate05=(loss < .05).mean())


def binned(name, kind, formula, p, pred, y):
    rows, effects = [], []
    errors = np.abs(pred - y)
    avg = np.abs(pred.mean(axis=1) - y)
    for i, n in enumerate(SIZES):
        for seed, loss in enumerate([avg[i], *errors[i]]):
            rows.append(dict(dataset=name, model=kind, size=n, cohort='all', side='all',
                             fit='ensemble' if seed == 0 else seed - 1 + (1913 if name == 'MP' else 1910),
                             formulas=len(set(formula)), count=len(loss), **metrics(loss)))
    for group, size, i, (left, right) in supports(formula, p):
        info = dict(dataset=name, model=kind, size=size, cohort=group, formulas=len(set(formula[left])))
        if not len(left):
            rows.append(dict(**info, side='empty', count=0))
            continue
        paired = []
        for ix, side in ((left, 'low'), (right, 'high')):
            for seed, loss in enumerate([avg[i], *errors[i]]):
                rows.append(dict(**info, side=side, count=len(ix),
                                 fit='ensemble' if seed == 0 else seed - 1 + (1913 if name == 'MP' else 1910),
                                 **metrics(loss[ix])))
            vals = np.column_stack([avg[i, ix], avg[i, ix] < .1, avg[i, ix] < .05,
                                    errors[i][:, ix].T])
            keys, arm = means(vals, formula[ix])
            paired.append((keys, arm))
        np.testing.assert_array_equal(paired[0][0], paired[1][0])
        delta = paired[1][1] - paired[0][1]
        result = intervals(delta[:, :3], ['mae', 'rate10', 'rate05'])
        result.update({f'seed{j}_mae': x for j, x in enumerate(delta[:, 3:].mean(axis=0))})
        effects.append(dict(**info, **result))
    return rows, effects


def ranks(order, passed):
    """Risk integrates all nonempty coverage prefixes with equal weights."""
    hit = passed[order].astype(float)
    n = len(hit)
    k = n // 2
    success = np.cumsum(hit)
    return np.array([success[k-1]/k, hit[k:].mean(), 1 - (success/np.arange(1, n+1)).mean()])


def compare(passed, sd, frac, entries, atoms):
    def ordering(x):
        return np.lexsort((entries, x))
    ranks_sd, ranks_p = ordering(sd), ordering(frac)
    n = len(entries)
    pt1, pt2 = ranks(ranks_sd, passed), ranks(ranks_p, passed)
    summary = dict(kept=n//2, total_success=int(passed.sum()),
                   kept_sd_hits=int(passed[ranks_sd[:n//2]].sum()),
                   kept_p_hits=int(passed[ranks_p[:n//2]].sum()),
                   common_kept=len(set(ranks_sd[:n//2]) & set(ranks_p[:n//2])),
                   all_rate=passed.mean(), sd_rate=pt1[0], p_rate=pt2[0],
                   sd_rest_rate=pt1[1], p_rest_rate=pt2[1],
                   sd_aurc=pt1[2], p_aurc=pt2[2])
    # Duplicate an entire formula, then restore exactly the original ranking in the new sample.
    # The chosen number varies when the resampled formulas have different numbers of structures.
    groups, group = np.unique(atoms, return_inverse=True)
    rng = np.random.default_rng(BOOT_SEED)
    draws = rng.integers(0, len(groups), (NBOOT, len(groups)))
    freq = np.zeros((NBOOT, len(groups)), dtype=int)
    np.add.at(freq, (np.arange(NBOOT)[:, None], draws), 1)
    vals = []
    for counts in freq:
        w = counts[group]
        if w.sum() < 2:
            continue
        r1 = ranks(np.repeat(ranks_sd, w[ranks_sd]), passed)
        r2 = ranks(np.repeat(ranks_p, w[ranks_p]), passed)
        vals.append(r1 - r2)
    summary['replicates'] = len(vals)
    for label, point, bounds in zip(['kept_delta', 'rest_delta', 'aurc_delta'],
                                    pt1-pt2, np.quantile(vals, [.025, .975], axis=0).T):
        summary.update({label: point, label+'_lo': bounds[0], label+'_hi': bounds[1]})
    return summary


def diagnostic(name, formula, p, ids, pred, y, common):
    results = []
    for i, label in enumerate(['20000', '55000', 'both']):
        ii = [0, 1] if i == 2 else [i]
        _, high = overlap(formula, p[ii[0]] < .5, p[ii[-1]] >= .5)
        for exclusive in (False, True):
            ix = high[~np.isin(formula[high], common)] if exclusive else high
            if len(ix) < 2:
                continue
            for split in (False, True):
                z = pred[ii][:, :, ix]
                ranking = z[:, :3] if split else z
                estimating = z[:, 3:] if split else z
                uncertainty = ranking.std(axis=1).max(axis=0)
                frac = p[ii][:, ix].max(axis=0)
                loss = abs(estimating.mean(axis=1) - y[ix]).max(axis=0)
                for tol in (.1, .05):
                    row = dict(dataset=name, size=label, exclude_shared=exclusive, split_seeds=split,
                               tolerance=tol, n=len(ix), formulas=len(set(formula[ix])))
                    row.update(compare(loss < tol, uncertainty, frac, ids[ix], formula[ix]))
                    results.append(row)
                    if not exclusive and tol == .1 and not split:
                        print(name, label, 'kept', row['kept'], 'hits sd,p', row['kept_sd_hits'],
                              row['kept_p_hits'], 'diff and CI', row['kept_delta'], row['kept_delta_lo'],
                              row['kept_delta_hi'], 'AURC delta', row['aurc_delta'])
    return results


def gaps(name, kind, formula, p, ids, pred, y):
    low, high = overlap(formula, p[0] < .5, p[1] >= .5)
    graph = pred.mean(axis=1)
    rows = []
    for key in np.unique(formula[low]):
        for l, h in product(low[formula[low] == key], high[formula[high] == key]):
            gap = y[h] - y[l]
            out = dict(dataset=name, model=kind, formula=key, low=ids[l], high=ids[h], gap=gap)
            losses = np.abs(pred[:, :, [l, h]] - y[[l, h]])
            average = np.abs(graph[:, [l, h]] - y[[l, h]])
            for j, size in enumerate(SIZES):
                observed = graph[j, h] - graph[j, l]
                out[f'gap{size}'] = observed
                out[f'adv{size}'] = abs(gap) - abs(observed - gap)
            out['max_error'] = average.max()
            out['worst_seed_error'] = losses.max()
            for tol in [.1, .05]:
                col = '10' if tol == .1 else '05'
                out['eligible'+col] = int(abs(gap) >= 2*tol)
                out['ensemble'+col] = int(out['eligible'+col] and average.max() < tol)
                out['seeds'+col] = int(out['eligible'+col] * (losses.max(axis=(0, 2)) < tol).sum())
            rows.append(out)
    data = np.array([[r['adv20000'], r['adv55000'], r['adv55000']-r['adv20000']] for r in rows])
    keys, elements = means(data, np.array([r['formula'] for r in rows]))
    summary = dict(dataset=name, model=kind, formulas=len(keys), pairs=len(rows),
                   **intervals(elements, ['adv20000', 'adv55000', 'gain']))
    for col in ['10', '05']:
        summary['eligible'+col] = sum(r['eligible'+col] for r in rows)
        summary['hits'+col] = sum(r['ensemble'+col] for r in rows)
        summary['allseeds'+col] = sum(r['seeds'+col] == 6 for r in rows)
    print(summary)
    return rows, summary


def main():
    verify()
    outputs = defaultdict(list)
    panels = {d: index_rows(d) for d in ('OQ', 'MP')}
    common = np.intersect1d(panels['OQ'][3], panels['MP'][3])
    print('shared test formulas', len(common))
    for name, (table, ix, ids, formula, p) in panels.items():
        pred = predictions('MP' if name == 'MP' else 'graph')
        y = labels(name, ix)
        assert pred.shape == (2, 6, len(y))
        models = {'graph': pred}
        if name == 'OQ':
            models['composition'] = predictions('composition')
        for kind, values in models.items():
            bins, effects = binned(name, kind, formula, p, values, y)
            outputs['bins'].extend(bins)
            outputs['contrasts'].extend(effects)
            pairs, summary = gaps(name, kind, formula, p, ids, values, y)
            outputs['pairs'].extend(pairs)
            outputs['gap_summary'].append(summary)
        outputs['diagnostic'].extend(diagnostic(name, formula, p, ids, pred, y, common))
        for j, row in enumerate(table):
            record = dict(dataset=name, entry=ids[j], formula=formula[j], common=formula[j] in common,
                          sites=row['sites'], poor20=row['poor20000'], poor55=row['poor55000'], y=y[j])
            for kind, values in models.items():
                for k, size in enumerate(SIZES):
                    record[f'{kind}_{size}'] = values[k, :, j].mean()
                    record[f'{kind}_{size}_sd'] = values[k, :, j].std()
            outputs['structures'].append(record)
    for name, records in outputs.items():
        write(name + '.csv', records)
    print('PASS', {name: len(r) for name, r in outputs.items()})


if __name__ == '__main__':
    main()
