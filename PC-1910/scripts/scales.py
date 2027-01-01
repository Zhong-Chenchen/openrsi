"""Conditional necessary scales for observed residual differences (protocol B)."""
import argparse

import numpy as np

from contrasts import SIZES, TOLERANCES, bins, by_formula
from relative_cost import PAIR_DIR
from score import RESULTS, TASKS, checked_panel, write_csv
from uniform import geometry_key


def pairs(panel):
    groups = by_formula(panel.formulas)
    fixed = next(pair for t, key, pair in bins(groups, panel.poor, panel.sites)
                 if t == 0 and key == 'fixed')
    with np.load(PAIR_DIR / f'{geometry_key(panel.task)}.npz') as data:
        np.testing.assert_array_equal(data['te'], panel.rows)
        index = data['index']
        metrics = data['metrics']
    offsets = [0]
    for low, high in zip(fixed.low, fixed.high):
        end = offsets[-1] + len(low) * len(high)
        block = index[offsets[-1]:end]
        np.testing.assert_array_equal(block[:, 0], np.repeat(low, len(high)))
        np.testing.assert_array_equal(block[:, 1], np.tile(high, len(low)))
        offsets.append(end)
    if offsets[-1] != len(index) or metrics.shape != (len(index), 9):
        raise ValueError('Incomplete LL × HH table')
    return fixed.names, np.array(offsets), index.T, metrics


def ratio(gap, cost):
    limits = np.where(gap > 0, np.inf, 0.)
    return np.divide(gap, cost, out=limits, where=cost > 0)


def summarize(panel):
    names, offsets, (lo, hi), cost = pairs(panel)
    labels = panel.labels()
    counts = np.diff(offsets)
    start = offsets[:-1]
    if not np.isfinite(cost).all() or np.any(cost < 0):
        raise ValueError('Invalid descriptor cost')

    def mean_by_formula(x):
        return np.add.reduceat(x, start) / counts

    geometry = []
    summaries = []
    details = []
    for t, n in enumerate(SIZES):
        direct = cost[:, 0]
        l, h, tail, w = cost[:, 1+4*t:5+4*t].T
        if np.any(w <= 0) or np.any(w > np.minimum(l+h, direct) + 1e-11):
            raise ValueError('Strict LL × HH separation or cost bound failed')
        geom = dict(size=n, formulas=len(names), pairs=len(lo), min_w=w.min(),
                    max_w=w.max(), larger_than_tail=int((w - tail > 1e-10).sum()))
        for key, values in [('direct', direct), ('sum', l+h), ('w', w), ('tail', tail),
                            ('gain_direct', direct-w), ('gain_sum', l+h-w)]:
            averages = mean_by_formula(values)
            geom[f'{key}_pair_mean'] = values.mean()
            geom[f'{key}_macro_mean'] = averages.mean()
            geom[f'{key}_macro_median'] = np.median(averages)
            if key.startswith('gain'):
                geom[f'{key}_count'] = int((values > 1e-10).sum())
                geom[f'{key}_macro_rate'] = mean_by_formula(values > 1e-10).mean()
        geometry.append(geom)
        for m, model in enumerate(panel.models):
            residual = panel.pred[t, :, m] - labels
            gap = np.abs(residual[hi] - residual[lo])
            bound = ratio(gap, w)
            g = mean_by_formula(gap)
            k = mean_by_formula(bound)
            arg = int(np.argmax(bound))
            info = dict(size=n, model=model, formulas=len(names), pairs=len(lo),
                        gap_pair_mean=gap.mean(), gap_macro_mean=g.mean(),
                        gap_macro_median=np.median(g), gap_max=gap.max(),
                        K_pair_mean=bound.mean(), K_macro_mean=k.mean(),
                        K_macro_median=np.median(k), K_macro_max=k.max(), K_max=bound[arg],
                        maximum_formula=panel.formulas[lo[arg]], low_id=panel.ids[lo[arg]],
                        high_id=panel.ids[hi[arg]], gap_at_max=gap[arg], W_at_max=w[arg])
            for tol in TOLERANCES:
                suffix = f'{round(1000*tol):03d}'
                either = gap >= 2*tol
                # A residual gap >=2*tau rules out simultaneous strict successes,
                # even after adding a different constant to each formula.
                both = (np.abs(residual[lo]) < tol) & (np.abs(residual[hi]) < tol)
                if (both & either).any():
                    raise ValueError('Conflicting residual gap and success flags')
                info[f'gap_ge_2tau_{suffix}'] = int(either.sum())
                info[f'macro_rate_ge_2tau_{suffix}'] = mean_by_formula(either).mean()
                info[f'formula_any_ge_2tau_{suffix}'] = int(np.logical_or.reduceat(either, start).sum())
                info[f'both_hit_{suffix}'] = int(both.sum())
                info[f'K_slack_max_{suffix}'] = ratio(np.maximum(0., gap-2*tol), w).max()
            summaries.append(info)
            for i, name in enumerate(names):
                block = slice(offsets[i], offsets[i+1])
                details.append(dict(size=n, model=model, formula=name, pairs=counts[i],
                                    gap_mean=g[i], gap_max=gap[block].max(),
                                    K_mean=k[i], K_max=bound[block].max()))
    dest = RESULTS / panel.task
    write_csv(dest / 'costs.csv', geometry)
    write_csv(dest / 'scales.csv', summaries)
    write_csv(dest / 'formula_scales.csv', details)
    for row in summaries:
        if row['model'] == 'graph':
            print(panel.task, row['size'], 'pairs', row['pairs'],
                  'graph gap macro mean', row['gap_macro_mean'],
                  'K median of formula means, maximum', row['K_macro_median'], row['K_max'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', nargs='+', choices=TASKS)
    for task in parser.parse_args().tasks:
        summarize(checked_panel(task))
