"""Outcome-only diagnostics. No fitting or feature extraction takes place here."""
from decimal import Decimal
import numpy as np

from contrasts import SIZES, TOLERANCES


def max_hits(values, tolerance):
    """Most points any single constant can hit, using an open tolerance interval."""
    vals = sorted(Decimal(str(float(x))) for x in values)
    width = 2 * Decimal(str(tolerance))
    result = start = 0
    for stop, value in enumerate(vals):
        while value - vals[start] >= width:
            start += 1
        result = max(result, stop - start + 1)
    return result


def oracle(supports, models, pred, target):
    for (t, scope), pair in supports.items():
        if scope not in ('binary', 'fixed'):
            continue
        groups = [np.r_[l, h] for l, h in zip(pair.low, pair.high)]
        rows = sum(map(len, groups))
        for name in ['constant', 'frozen', 'graph', 'composition']:
            residual = target if name == 'constant' else target - pred[t, :, models.index(name)]
            spread = [np.abs(residual[ids] - np.median(residual[ids])) for ids in groups]
            for tau in TOLERANCES:
                caps = np.array([max_hits(residual[ids], tau) for ids in groups])
                counts = np.array(list(map(len, groups)))
                yield dict(size=SIZES[t], scope=scope, reference=name, tolerance=tau,
                           formulas=len(pair), rows=rows, min_mae=np.concatenate(spread).mean(),
                           formula_min_mae=np.mean([x.mean() for x in spread]),
                           max_hits=int(caps.sum()), max_rate=caps.sum()/rows,
                           formula_max_rate=(caps/counts).mean(),
                           all_feasible_formulas=int((caps == counts).sum()))


def gap_mask(y_low, y_high, tau):
    """Resolve decimal source values at the exact 2*tau boundary."""
    gaps = np.abs(y_high[None, :] - y_low[:, None])
    mask = gaps >= 2 * tau
    for i, j in np.argwhere(np.abs(gaps - 2 * tau) < 1e-12):
        exact = Decimal(str(float(y_high[j]))) - Decimal(str(float(y_low[i])))
        mask[i, j] = abs(exact) >= 2 * Decimal(str(tau))
    return mask


def certificates(supports, models, pred, target):
    tests = [(str(SIZES[t]), scope, pair, [t]) for (t, scope), pair in supports.items()
             if scope in ('binary', 'fixed')]
    if (0, 'fixed') in supports:
        tests.append(('both', 'fixed', supports[0, 'fixed'], [0, 1]))
    for size, scope, pair, times in tests:
        for tau in TOLERANCES:
            masks = [gap_mask(target[l], target[h], tau) for l, h in zip(pair.low, pair.high)]
            for name in ['frozen', 'graph', 'composition']:
                forecast = pred[times, :, models.index(name)]
                successes = (np.abs(forecast - target) < tau).all(axis=0)
                good_pairs = good_high = good_formulas = 0
                pair_hits = high_hits = 0
                errors = []
                for l, h, far in zip(pair.low, pair.high, masks):
                    hits = successes[l, None] & successes[None, h]
                    forced = far & hits
                    good_pairs += int(forced.sum())
                    good_formulas += int(forced.any())
                    good_high += int(forced.any(axis=0).sum())
                    pair_hits += int(hits.sum())
                    high_hits += int(successes[h].sum())
                    truth_gap = target[h][None, :] - target[l][:, None]
                    forecast_gap = forecast[:, h][:, None, :] - forecast[:, l][:, :, None]
                    if (forecast_gap[:, forced] * truth_gap[forced] <= 0).any():
                        raise ValueError('Wrong sign in a simultaneous large-gap hit')
                    errors.append(np.abs(forecast_gap - truth_gap).mean())
                yield dict(size=size, scope=scope, model=name, tolerance=tau, formulas=len(pair),
                           pairs=sum(mask.size for mask in masks), high_rows=sum(map(len, pair.high)),
                           eligible_formulas=sum(int(mask.any()) for mask in masks),
                           eligible_pairs=sum(int(mask.sum()) for mask in masks),
                           eligible_high=sum(int(mask.any(axis=0).sum()) for mask in masks),
                           high_hits=high_hits, pair_hits=pair_hits, certified_formulas=good_formulas,
                           certified_pairs=good_pairs, certified_high=good_high,
                           equal_formula_gap_mae=np.mean(errors))
