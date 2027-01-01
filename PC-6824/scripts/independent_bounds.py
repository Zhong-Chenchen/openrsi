#!/usr/bin/env python3
"""Audit common-offset MAE bounds using aggregate data and explicit dual envelopes."""

import argparse
from dataclasses import dataclass
import heapq
import json
from math import inf
import os
from pathlib import Path
import warnings

for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = ''

import numpy as np
from scipy.optimize import linprog, OptimizeWarning
from scipy.sparse import coo_matrix

ROOT = Path(__file__).resolve().parents[1]
TOLERANCE = 1e-6  # S19 plot-coordinate allowance, in eV/atom.
PAD = 1e-9  # Outward numerical guard for the explicit support-function evaluation.


@dataclass
class Law:
    label: str
    mae: tuple
    mass: np.ndarray
    support: list


def build_law(label, plot, splits, mask, retained=None):
    histogram = plot['S20'][label]
    fraction = int(label[:-1]) / 100
    point = next(item for item in plot['S19'] if item['fraction'] == fraction)
    split = next(item for item in splits['sizes'] if item['fraction'] == fraction)
    assert point['n'] == split['csv_n'] == split['paper_n']
    total = splits['h'] * split['sampling_seeds']
    inside = histogram['min_denominator']
    count = np.array(histogram['heights_as_counts'], float)
    assert len(count) == 100 and inside - np.nansum(count) == histogram['unresolved_count']
    if mask not in ('endpoints', 'endpoint-floor'):
        count[~np.isin(np.arange(100), histogram['single_bin'])] = np.nan
    weights, support = [], []
    # The optional retention-only comparison discounts normalized heights
    # by 1e-8 before converting them to unconditional mass floors.
    for i in np.flatnonzero(count > 0):
        mass = count[i] / total
        if retained is not None:
            mass = retained * max(0., count[i] / inside - 1e-8)
        weights.append(mass)
        support.append([((i - 20) / 20, (i - 19) / 20)])
    if mask in ('floor', 'endpoint-floor'):
        weights.append(1 - sum(weights))
        support.append([(-inf, inf)])
    else:
        assert retained is None
        missing = inside - np.nansum(count)
        if missing:
            weights.append(missing / total)
            support.append([((i - 20) / 20, (i - 19) / 20) for i in np.flatnonzero(np.isnan(count))])
        weights.append(1 - inside / total)
        support.append([(-inf, -1.), (4., inf)])
    assert abs(sum(weights) - 1) < 1e-12 and min(weights) > 0
    return Law(label, (point['h'] - TOLERANCE, point['h'] + TOLERANCE), np.array(weights), support)


def witness(label, plot, splits):
    """Place each resolved count inside its bin, the rest in the first missing bin."""
    fraction = int(label[:-1]) / 100
    histogram = plot['S20'][label]
    mae = next(p['h'] for p in plot['S19'] if p['fraction'] == fraction)
    runs = next(p['sampling_seeds'] for p in splits['sizes'] if p['fraction'] == fraction)
    size = splits['h'] * runs
    inside = histogram['min_denominator']
    counts = np.array(histogram['heights_as_counts'], float)
    if histogram['unresolved_count']:
        counts[np.flatnonzero(np.isnan(counts))[0]] = histogram['unresolved_count']
    counts = np.nan_to_num(counts)
    assert counts.sum() == inside
    # If two denominators round within 1/20000 of integer counts, the
    # discrepancy between cross-products is at most (D + inside)/20000.
    candidates = np.arange(1, size + 1, dtype=np.int64)
    assert histogram['max_count_roundoff'] < 1 / 20000
    for i in histogram['single_bin']:
        residue = (histogram['heights_as_counts'][i] * candidates) % inside
        error = np.minimum(residue, inside - residue)
        candidates = candidates[20000 * error <= inside + candidates]
    assert candidates.tolist() == [inside]
    lows = np.arange(-20, 80) / 20
    near = np.where(lows < 0, lows + .05, lows)
    locations = near + np.where(lows < 0, -.005, .005)
    tail = size - inside
    value = -(mae * size - counts @ abs(locations)) / tail
    assert value < -1 and abs((counts @ abs(locations) + tail * abs(value)) / size - mae) < 1e-12
    needed_negatives = ((counts @ abs(near) + 4 * tail) - (mae + TOLERANCE) * size) / 3
    return dict(n=size, flat_denominator_candidates=candidates.tolist(), missing_tail=tail, equal_negative_tail=value,
                min_negative_tail_count=max(0, int(np.ceil(needed_negatives))),
                mu=(counts @ locations + tail * value) / size,
                minimum_mae=(counts @ abs(near) + tail) / size,
                all_positive_tail_minimum=(counts @ abs(near) + 4 * tail) / size)


def vertices(law, middle):
    """Finite kinks of (x, |x|, |x-middle|) within each group's allowed set."""
    group, x = [], []
    for j, intervals in enumerate(law.support):
        points = set()
        for left, right in intervals:
            points.update(t for t in (left, right, 0., middle) if left <= t <= right and abs(t) < inf)
        group.extend([j] * len(points))
        x.extend(sorted(points))
    # Both tail rays add one unit of |x|, with either sign of the first moment.
    return np.array(group), np.array(x)


def support_function(interval, slope):
    return max(interval[0] * slope, interval[1] * slope)


def cell(law, sign, segment=None, anchor=None):
    """Upper bound sign * loss, or sign * mean if segment is absent."""
    center = sum(segment) / 2 if segment else 0.
    group, x = vertices(law, center)
    a = np.r_[abs(x), 1., 1.]
    mu = np.r_[x, -1., 1.]
    cost = sign * mu
    bounds = [(0., None)] * len(mu)
    rhs = [law.mae[1], -law.mae[0]]
    if segment:
        left = np.array([max(b for _, b in spans) <= segment[0] for spans in law.support])
        right = np.array([min(a for a, _ in spans) >= segment[1] for spans in law.support])
        slope = law.mass[left].sum() - law.mass[right].sum()
        radius = law.mass[~(left | right)].sum() * ((segment[1] - segment[0]) / 2)
        # The last variable is d. The anchor constraint is mu_b - d in [B-, B+].
        cost = sign * np.r_[abs(x - center), 1., 1., slope]
        bounds.append(segment)
        a = np.r_[a, 0.]
        mu = np.r_[mu, -1.]
        rhs.extend([anchor[1], -anchor[0]])
    eq = coo_matrix((np.ones(len(x)), (group, np.arange(len(x)))), shape=(len(law.mass), len(cost)))
    constraints = [a, -a, mu, -mu] if segment else [a, -a]
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', message='Unrecognized options detected.*threads', category=OptimizeWarning)
        res = linprog(-cost, A_ub=np.array(constraints), b_ub=rhs, A_eq=eq, b_eq=law.mass,
                      bounds=bounds, method='highs', options={'threads': 1})
    if not res.success:
        raise RuntimeError(res.message)
    # Any u, v satisfying the tail inequality give a valid bound. Use the LP
    # to choose them, then re-evaluate the dual independently on exact kinks.
    dual = -res.ineqlin.marginals
    v = dual[2] - dual[3] if segment else 0.
    u = max(dual[0] - dual[1], sign + abs(v) if segment else 1.)
    kink = cost[:len(x)] - u * abs(x) - v * x
    maxima = np.full(len(law.mass), -inf)
    np.maximum.at(maxima, group, kink)
    bound = support_function(law.mae, u) + law.mass @ maxima
    if not segment:
        assert abs(bound + res.fun) < 1e-7
        return bound + PAD
    bound += support_function(anchor, v) + support_function(segment, sign * slope + v) - sign * slope * center
    assert abs(bound + res.fun + sign * slope * center) < 1e-7
    d = res.x[-1]
    primal = sign * (res.x[:len(x)] @ abs(x - d) + res.x[-3:-1].sum())
    return float(bound + radius + PAD), float(primal)


def envelope(law, sign, segment, anchor, resolution):
    """Keep every leaf in a heap. Stopping never discards a certified bound."""
    first, best = cell(law, sign, segment, anchor)
    leaves = [(-first, segment)]
    while -leaves[0][0] - best > resolution and len(leaves) < 800:
        _, (left, right) = heapq.heappop(leaves)
        middle = (left + right) / 2
        for part in ((left, middle), (middle, right)):
            upper, value = cell(law, sign, part, anchor)
            heapq.heappush(leaves, (-upper, part))
            best = max(best, value)
    return dict(outer=sign * -leaves[0][0], gap=-leaves[0][0] - best, cells=len(leaves))


def audit(plot, splits, mask, resolution, retained):
    laws = {key: build_law(key, plot, splits, mask, retained) for key in plot['S20']}
    means = {key: (-cell(law, -1), cell(law, 1)) for key, law in laws.items()}
    shifts, oracle = {}, {}
    for b, law in laws.items():
        # A median minimizes expected absolute deviation. At least half of the
        # mass is as far from zero as the median, so |median| <= 2 E|X|.
        limit = law.mae[1]
        oracle[b] = envelope(law, -1, (-2 * limit, 2 * limit), (-3 * limit, 3 * limit), resolution)
        for a, ref in means.items():
            if a == b:
                shifts[a + '->' + b] = dict(d=[0., 0.], loss=list(law.mae))
                continue
            interval = (means[b][0] - ref[1], means[b][1] - ref[0])
            checks = [envelope(law, sign, interval, ref, resolution) for sign in (-1, 1)]
            shifts[a + '->' + b] = dict(d=interval, loss=[r['outer'] for r in checks],
                                         cells=[r['cells'] for r in checks], gap=[r['gap'] for r in checks])
    return dict(bias=means, adjusted=shifts, all_constant_loss_floor=oracle)


def window_certificate(plot, splits, use_endpoints):
    """Exact integer enumeration for a universal constant-offset lower bound."""
    data = plot['S20']['100%']
    total = splits['h']
    assert next(p['sampling_seeds'] for p in splits['sizes'] if p['fraction'] == 1) == 1
    inside = data['min_denominator']
    tail = total - inside
    counts = {i: n for i, n in enumerate(data['heights_as_counts'])
              if n is not None and (use_endpoints or i in data['single_bin'])}
    unresolved = inside - sum(counts.values())
    candidates = []
    for k in range(-20, 81):
        # All distances are integer multiples of 1/20. A missing count may
        # occupy any unresolved bin. The weaker certificate drops it entirely.
        distances = [max(i - 20 - k, k - (i - 19), 0) for i in range(100)]
        known = sum(n * distances[i] for i, n in counts.items())
        unknown = unresolved * min((distances[i] for i in range(100) if i not in counts), default=0)
        candidates.append((known, min(k + 20, 80 - k), unknown, k))
    denominator = 20 * total
    baseline = next(row['h'] for row in plot['S19'] if row['fraction'] == .33)
    comparison = round((baseline + TOLERANCE) * 10**8)
    least_tail = next(t for t in range(tail + 1) if all(
        (known + t * distance) * 10**8 > comparison * denominator
        for known, distance, _, _ in candidates))
    loose = min((n + tail * d, k) for n, d, _, k in candidates)
    tight = min((n + tail * d + u, k) for n, d, u, k in candidates)
    return dict(denominator=denominator, tail=tail, unresolved=unresolved,
                ignoring_unresolved_numerator_and_k=loose, using_support_numerator_and_k=tight,
                sufficient_tail_count_ignoring_unresolved=least_tail)


def retention_counterexample(plot, witnesses):
    """A constructed law under unknown retained weights, never a fitted network."""
    data = plot['S20']['100%']
    weights = np.array(data['heights_as_counts'], float) / data['min_denominator']
    lower = np.arange(-20, 80) / 20
    x = np.where(lower < 0, lower + .045, lower + .005)
    q = .6
    mae = next(row['h'] for row in plot['S19'] if row['fraction'] == 1)
    tail = -(mae - q * (weights @ abs(x))) / (1 - q)
    assert tail < -1 and abs(weights.sum() - 1) < 1e-12
    mu = q * (weights @ x) + (1 - q) * tail
    shift = mu - witnesses['33%']['mu']
    after = q * (weights @ abs(x - shift)) + (1 - q) * abs(tail - shift)
    assert after > mae
    return dict(retention=q, tail=tail, bias=mu, shift=shift, before=mae, after=after)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mask', choices=['floor', 'endpoint-floor', 'endpoints', 'single'], default='endpoints')
    parser.add_argument('--retained', type=float, help='Optional common lower fraction of in-window mass')
    parser.add_argument('--resolution', type=float, default=0.00002)
    parser.add_argument('--certificates-only', action='store_true', help='Skip numerical LP bounds')
    args = parser.parse_args()
    if args.retained is not None and (args.mask != 'floor' or not 0 < args.retained <= 1):
        parser.error('Use --mask floor and a retained mass in (0,1].')
    plot = json.loads((ROOT / 'results/paper.json').read_text())
    splits = json.loads((ROOT / 'results/splits.json').read_text())
    result = dict(mask=args.mask, retained=args.retained, resolution=args.resolution,
                  witnesses={k: witness(k, plot, splits) for k in plot['S20']})
    result['distance_only'] = dict(single=window_certificate(plot, splits, False),
                                   endpoints=window_certificate(plot, splits, True))
    result['counterexample'] = retention_counterexample(plot, result['witnesses'])
    if not args.certificates_only:
        result.update(audit(plot, splits, args.mask, args.resolution, args.retained))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
