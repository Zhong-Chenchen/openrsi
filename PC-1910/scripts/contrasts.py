"""Matched supports, crystal counts, formula bootstrap and fixed-row comparisons."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
import re

import numpy as np


SIZES = (20000, 55000)
TOLERANCES = (.10, .05)
METRICS = ('mae', 'hit100', 'hit050')


def order_key(formula):
    # Match the tuple ordering of the published reference bootstrap exactly.
    items = re.findall(r'([A-Z][a-z]?)([0-9]*)', formula)
    if ''.join(a + b for a, b in items) != formula:
        raise ValueError(f'Invalid formula {formula}')
    return tuple((a, int(b or 1)) for a, b in items)


def by_formula(formulas):
    members = defaultdict(list)
    for i, f in enumerate(formulas):
        members[f].append(i)
    return {f: np.asarray(members[f]) for f in sorted(members, key=order_key)}


@dataclass
class Support:
    names: list
    low: list
    high: list

    def __len__(self):
        return len(self.names)

    def restrict(self, names):
        selected = [i for i, f in enumerate(self.names) if f in names]
        return Support([self.names[i] for i in selected], [self.low[i] for i in selected],
                       [self.high[i] for i in selected])

    def rows(self):
        return np.concatenate(self.low), np.concatenate(self.high)

    def paired(self, values):
        """One high-minus-low difference of means per represented formula."""
        return np.array([values[h].mean(axis=0) - values[l].mean(axis=0)
                         for l, h in zip(self.low, self.high)])


def support(groups, low_mask, high_mask):
    if np.any(low_mask & high_mask):
        raise ValueError('Overlapping bins')
    result = Support([], [], [])
    for f, rows in groups.items():
        low, high = rows[low_mask[rows]], rows[high_mask[rows]]
        if len(low) and len(high):
            result.names.append(f)
            result.low.append(low)
            result.high.append(high)
    return result


def bins(groups, poor, n):
    if (n <= 0).any() or (poor < 0).any() or (poor > n).any() or (poor[1] > poor[0]).any():
        raise ValueError('Inconsistent poor counts')
    high = 2 * poor >= n
    binary = [support(groups, ~h, h) for h in high]
    common = set(binary[0].names) & set(binary[1].names)
    fixed = support(groups, ~high[0], high[1])
    if set(fixed.names) != common:
        raise ValueError('Common support differs from endpoint witnesses')
    for t, full in enumerate(binary):
        if full:
            yield t, 'binary', full
        if fixed:
            yield t, 'common', full.restrict(common)
            yield t, 'fixed', fixed
        quarters = np.minimum(3, 4 * poor[t] // n)
        for a, b in combinations(range(4), 2):
            pair = support(groups, quarters == a, quarters == b)
            if pair:
                yield t, f'q{a}{b}', pair


def interval(diff):
    """4,000 resamples of entire formulas, sharing the draws across all columns."""
    rng = np.random.default_rng(72)
    k = len(diff)
    if k == 0:
        raise ValueError('Undefined comparison')
    x = diff.reshape(k, -1)
    samples = []
    batch = 200
    for _ in range(4000 // batch):
        indices = rng.choice(k, (batch, k)) + k * np.arange(batch)[:, None]
        counts = np.bincount(indices.ravel(), minlength=batch*k).reshape(batch, k)
        samples.append(counts @ x / k)
    limits = np.quantile(np.vstack(samples), [.025, .975], axis=0)
    return limits.reshape((2, *diff.shape[1:]))


def outcomes(pred, labels):
    error = np.abs(pred - labels[None, :, None])
    return np.stack([error, *(error < tau for tau in TOLERANCES)], axis=-1)


def bin_results(supports, models, scores):
    for (t, scope), pair in supports.items():
        low, high = pair.rows()
        z = scores[t]
        left = z[low].mean(axis=0)
        right = z[high].mean(axis=0)
        diff = pair.paired(z)
        lower, upper = interval(diff)
        mean = diff.mean(axis=0)
        for m, model in enumerate(models):
            rec = dict(size=SIZES[t], scope=scope, model=model, formulas=len(pair),
                       low_n=len(low), high_n=len(high))
            for j, metric in enumerate(METRICS):
                if j:
                    rec[f'low_{metric}_count'] = int(z[low, m, j].sum())
                    rec[f'high_{metric}_count'] = int(z[high, m, j].sum())
                rec[f'low_{metric}'] = left[m, j]
                rec[f'high_{metric}'] = right[m, j]
                rec[f'pooled_{metric}'] = right[m, j] - left[m, j]
                rec[f'paired_{metric}'] = mean[m, j]
                rec[f'lower_{metric}'] = lower[m, j]
                rec[f'upper_{metric}'] = upper[m, j]
            yield rec


def longitudinal(supports, models, scores):
    """Endpoint changes on LL, movers and HH. Individual paired observations only."""
    if (0, 'fixed') not in supports:
        return
    fixed = supports[0, 'fixed']
    ll, hh = fixed.rows()
    movers = np.setdiff1d(supports[0, 'common'].rows()[1], hh)
    if not np.array_equal(movers, np.setdiff1d(supports[1, 'common'].rows()[0], ll)):
        raise ValueError('Migration identity failed')
    for name, rows in [('LL', ll), ('HL', movers), ('HH', hh)]:
        for m, model in enumerate(models):
            if not len(rows):
                continue
            z = scores[:, rows, m]
            r = dict(group=name, model=model, count=len(rows), mae20=z[0,:,0].mean(),
                     mae55=z[1,:,0].mean(), delta_mae=(z[1,:,0] - z[0,:,0]).mean(),
                     decreased=int((z[1,:,0] < z[0,:,0]).sum()))
            for j, metric in enumerate(METRICS[1:], 1):
                hits = z[:, :, j].astype(bool)
                r[f'{metric}_20'] = int(hits[0].sum())
                r[f'{metric}_55'] = int(hits[1].sum())
                r[f'{metric}_both'] = int(hits.all(axis=0).sum())
                r[f'{metric}_fraction_both'] = hits.all(axis=0).mean()
            yield r


def decomposition(supports, models, scores):
    if (0, 'fixed') not in supports:
        return
    for weighting in ('pooled', 'paired'):
        changes = {}
        for scope in ('binary', 'common', 'fixed'):
            levels = []
            for t in (0, 1):
                pair = supports[t, scope]
                z = scores[t]
                if weighting == 'pooled':
                    low, high = pair.rows()
                    levels.append(z[high].mean(axis=0) - z[low].mean(axis=0))
                else:
                    levels.append(pair.paired(z).mean(axis=0))
            changes[scope] = levels[1] - levels[0]
        total, common, fixed = [changes[key] for key in ('binary', 'common', 'fixed')]
        for m, model in enumerate(models):
            for j, metric in enumerate(METRICS):
                yield dict(weighting=weighting, model=model, metric=metric,
                           change=total[m, j], fixed_rows=fixed[m, j],
                           migration=common[m, j] - fixed[m, j],
                           turnover=total[m, j] - common[m, j])


def exposure(poor, n):
    """Numerator uses exact integer comparisons. Return per-row contrast weights."""
    numerator = n[:, None] * poor[1, None, :] - poor[0, :, None] * n[None, :]
    w = np.maximum(numerator, 0) / (n[:, None] * n[None, :])
    total = w.sum()
    if not total:
        return None
    return (w.sum(axis=0) - w.sum(axis=1)) / total, np.count_nonzero(w), total


def by_intervals(poor, n):
    """Independent integration of counts on exact rational intervals."""
    first, last = [[Fraction(int(k), int(q)) for k, q in zip(side, n)] for side in poor]
    endpoints = sorted({Fraction(0), Fraction(1), *first, *last})
    result = np.zeros(len(n))
    mass = Fraction(0)
    for a, b in zip(endpoints, endpoints[1:]):
        low = np.array([p < b for p in first])
        high = np.array([p >= b for p in last])
        nl, nh = int(low.sum()), int(high.sum())
        mass += (b-a) * nl * nh
        result[low] -= float(b-a) * nh
        result[high] += float(b-a) * nl
    if not mass:
        return None
    return result / float(mass), float(mass)


def integrated(groups, poor, n, models, scores):
    effects = []
    pair_count = 0
    num_rows = 0
    for ids in groups.values():
        a, b = poor[:, ids], n[ids]
        x = exposure(a, b)
        check = by_intervals(a, b)
        if x is None:
            if check is not None:
                raise ValueError('Different exposure supports')
            continue
        if check is None:
            raise ValueError('Unverified exposure weights')
        np.testing.assert_allclose(x[0], check[0], atol=1e-12, rtol=1e-12)
        np.testing.assert_allclose(x[2], check[1], atol=1e-12, rtol=1e-12)
        effects.append(np.einsum('i,timj->tmj', x[0], scores[:, ids]))
        pair_count += x[1]
        num_rows += len(ids)
    if not effects:
        return
    diff = np.stack(effects)
    diff = np.concatenate([diff, diff[:, 1:2] - diff[:, 0:1]], axis=1)
    lower, upper = interval(diff)
    estimate = diff.mean(axis=0)
    for t, endpoint in enumerate(('20000', '55000', 'change')):
        for m, model in enumerate(models):
            for j, metric in enumerate(METRICS):
                yield dict(endpoint=endpoint, model=model, metric=metric,
                           formulas=len(effects), rows_in_formulas=num_rows,
                           positive_pairs=pair_count, contrast=estimate[t, m, j],
                           lower=lower[t, m, j], upper=upper[t, m, j])
