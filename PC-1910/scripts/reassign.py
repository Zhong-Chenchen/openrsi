"""Exact same-formula reassignment diagnostics on locked, unmodified predictions."""
import argparse
from itertools import permutations

import numpy as np
from scipy.optimize import linear_sum_assignment

from contrasts import SIZES, TOLERANCES, bins, by_formula
from score import RESULTS, TASKS, VERSIONS, checked_panel, write_csv


def moments(a):
    """Cost of assigning k target rows to distinct columns of an m-member formula."""
    k, m = a.shape
    observed = a[np.arange(k), np.arange(k)].sum()
    expected = a.mean(axis=1).sum()
    centered = a - a.mean(axis=1, keepdims=True)
    variance = (np.square(centered).sum() - np.square(centered.sum(axis=0)).sum()/m)/(m-1)
    minimum = a[linear_sum_assignment(a)].sum()
    maximum = a[linear_sum_assignment(a, maximize=True)].sum()
    if not (minimum - 1.e-10 <= observed <= maximum + 1.e-10 and variance >= -1.e-10):
        raise ValueError('Impossible permutation summary')
    result = np.array([observed, expected, max(0., variance), minimum, maximum])
    if m <= 5:
        # All injections, checked on the actual outcomes of every small formula.
        sample = np.array([sum(a[i, j] for i, j in enumerate(p)) for p in permutations(range(m), k)])
        reference = [sample.mean(), sample.var(), sample.min(), sample.max()]
        if np.max(np.abs(result[1:] - reference)) > 1e-10:
            raise ValueError('Permutation moments differ from direct enumeration')
    return result


def summarize(matrices, names, metric):
    values = np.array([moments(a) for a in matrices])
    sizes = np.array([a.shape[0] for a in matrices])
    n = int(sizes.sum())
    actual, expected, variance, minimum, maximum = values.sum(axis=0)
    net = values[:, 0] - values[:, 1]
    largest = int(np.argmax(sizes))
    result = dict(metric=metric, formulas=len(names), rows=n, observed=actual,
                  reassign_mean=expected, reassign_sd=np.sqrt(variance),
                  minimum=minimum, maximum=maximum, actual_mean=actual/n,
                  reassigned_mean=expected/n, observed_minus_reassigned=(actual-expected)/n,
                  equal_formula_delta=np.mean(net/sizes),
                  biggest_formula=names[largest], biggest_n=int(sizes[largest]),
                  biggest_share=sizes[largest]/n,
                  without_one_min='', without_one_max='',
                  successful_formulas='', individually_inevitable='')
    if len(sizes) > 1:
        loo = (actual - values[:, 0]) / (n - sizes)
        result.update(without_one_min=loo.min(), without_one_max=loo.max())
    if metric.startswith('hit'):
        inevitable = sum(int((a.min(axis=1) == 1).sum()) for a in matrices)
        result.update(successful_formulas=int((values[:, 0] > 0).sum()),
                      individually_inevitable=inevitable)
    return result


def diagnostics(panel, y, supports):
    cases = [(str(SIZES[t]), scope, pair, [t]) for (t, scope), pair in supports.items()
             if scope in ('binary', 'fixed')]
    if (0, 'fixed') in supports:
        cases.append(('both', 'fixed', supports[0, 'fixed'], [0, 1]))
    for endpoint, scope, pair, times in cases:
        for model in VERSIONS:
            forecasts = panel.pred[times, :, panel.models.index(model)]
            for side, own, other in [('low', pair.low, pair.high), ('high', pair.high, pair.low)]:
                errors = []
                for a, b in zip(own, other):
                    # Put scored rows first for the observed diagonal. Each injection has
                    # the same number of completions to a full permutation.
                    assigned = forecasts[:, np.r_[a, b]]
                    errors.append(np.abs(assigned[:, None, :] - y[a][None, :, None]))
                info = dict(endpoint=endpoint, scope=scope, model=model, side=side)
                if len(times) == 1:
                    yield {**info, **summarize([e[0] for e in errors], pair.names, 'mae')}
                for tol, metric in zip(TOLERANCES, ('hit100', 'hit050')):
                    hit = [(e < tol).all(axis=0).astype(float) for e in errors]
                    yield {**info, **summarize(hit, pair.names, metric)}


def overlap(panel, y, supports):
    for (t, scope), pair in supports.items():
        if t or scope != 'fixed':
            continue
        graph = panel.pred[:, :, panel.models.index('graph')]
        composition = panel.pred[:, :, panel.models.index('composition')]
        for side, members in [('LL', pair.low), ('HH', pair.high)]:
            for tol in TOLERANCES:
                g = (np.abs(graph - y) < tol).all(axis=0)
                c = (np.abs(composition - y) < tol).all(axis=0)
                for f, idx in zip(pair.names, members):
                    yield dict(side=side, tolerance=tol, formula=f, rows=len(idx),
                               both=int((g[idx] & c[idx]).sum()),
                               graph_only=int((g[idx] & ~c[idx]).sum()),
                               composition_only=int((~g[idx] & c[idx]).sum()),
                               neither=int((~g[idx] & ~c[idx]).sum()))


def run(task):
    panel = checked_panel(task)
    y = panel.labels()
    supports = {(t, scope): s for t, scope, s in
                bins(by_formula(panel.formulas), panel.poor, panel.sites)}
    write_csv(RESULTS / task / 'reassignment.csv', diagnostics(panel, y, supports))
    write_csv(RESULTS / task / 'overlap.csv', overlap(panel, y, supports))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks', nargs='+', choices=TASKS)
    for task in parser.parse_args().tasks:
        run(task)
