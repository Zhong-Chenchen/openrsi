"""Distribution-free bounds for an atomic-H-number-fraction readout.

Uses published aggregate curves and an empirical Z distribution. All rational
intervals are calculated prior to decimal formatting. No per-row energies.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
import json
from math import floor
from pathlib import Path

from drift_bounds import EPS, ZERO, build, enclosure


def historical_inputs():
    paper = json.loads(Path('results/paper.json').read_text(), parse_float=Q)
    splits = json.loads(Path('results/splits.json').read_text(), parse_float=Q)
    for point, split in zip(paper['S19'], splits['sizes'], strict=True):
        assert point['n'] == split['csv_n']
        point['seeds'] = split['sampling_seeds']
    fractions = json.loads(Path('results/h_fractions.json').read_text())
    n = fractions['n']
    assert fractions['ids_sha256'] == splits['h_ids_sha256'] and n == splits['h']
    z = [(Q(key), Q(count, n)) for key, count in fractions['frequencies'].items()]
    assert z == sorted(z) and sum(w for _, w in z) == 1 and min(v for v, _ in z) > 0
    assert sum(v * w for v, w in z) == Q(fractions['mean'])
    return z, paper, splits


def align(*series):
    """Common quantile refinement, preserving repeated values and exact weights."""
    streams = [iter(s) for s in series]
    values, widths = [None]*len(series), [ZERO]*len(series)
    total = ZERO
    while total < 1:
        for k, stream in enumerate(streams):
            if widths[k] == 0:
                values[k], widths[k] = next(stream)
        width = min(widths)
        assert width > 0
        yield (*values, width)
        widths = [v-width for v in widths]
        total += width
    assert total == 1 and not any(widths) and all(next(s, None) is None for s in streams)


def ranks(law, hist, pooled, use_tail):
    # Each weighted group can be relaxed to any position in a closed interval.
    # Sorting every group's lower or upper endpoints bounds every order statistic.
    groups = [b for b in law.bins if b[2] > 0]
    missing = 1 - law.guaranteed
    if use_tail:
        inside = Q(hist['min_denominator'], pooled)
        unresolved = inside - law.guaranteed
        if unresolved:
            known = {int(l * 20) + 20 for l, _, _ in law.bins}
            available = set(range(100)) - known
            groups.append((Q(min(available)-20, 20), Q(max(available)-19, 20), unresolved))
        missing = 1 - inside
    lower = [(None, missing)] + sorted((l, w) for l, _, w in groups)
    upper = sorted((u, w) for _, u, w in groups) + [(None, missing)]
    assert missing > 0
    return lower, upper


def capped_gain(pairs, coefficient, upper):
    # For k >= 0, |x|-|x-kz| = -kz + 2 min(max(x, 0), kz).
    value = ZERO
    for x, z, mass in pairs:
        distance = coefficient * z
        if x is None:
            value += mass * (distance if upper else -distance)
        else:
            value += mass * (2*min(max(x, ZERO), distance) - distance)
    return value


def peak(pairs, lo, hi):
    # The upper envelope is concave. Its maximizing k is a weighted median
    # of positive-part residual divided by Z, with mass w*Z at each ratio.
    weight = ZERO
    events = defaultdict(Q)
    for x, z, mass in pairs:
        weight += mass * z
        if x is not None:
            events[max(x, ZERO) / z] += mass * z
    k, cumulative = hi, ZERO
    for ratio, amount in sorted(events.items()):
        cumulative += amount
        if 2*cumulative >= weight:
            k = max(lo, min(hi, ratio))
            break
    return capped_gain(pairs, k, True), k


def oriented(bounds, sign):
    if sign == 1:
        return bounds
    # A negative coefficient is the positive-coefficient problem for -X.
    lower, upper = bounds
    return tuple([(None if x is None else -x, w) for x, w in reversed(s)] for s in (upper, lower))


def envelope(bounds, z, coefficient):
    lo, hi = coefficient
    assert lo <= hi
    lows, highs = [], []
    for sign in (-1, 1):
        start, stop = sorted([sign*lo, sign*hi])
        if stop < 0:
            continue
        start = max(start, ZERO)
        lower, upper = oriented(bounds, sign)
        anti = list(align(lower, list(reversed(z))))
        same = list(align(upper, z))
        lows.append(min(capped_gain(anti, value, False) for value in (start, stop)))
        gain, arg = peak(same, start, stop)
        highs.append((gain, sign*arg))
    high, arg = max(highs)
    return min(lows), high, arg


def compare(b, shift, order, z, mean):
    coeff = tuple(d / mean for d in shift)
    lower, upper, _ = envelope(order, z, coeff)
    post = max(ZERO, b.mae-EPS-upper), b.mae+EPS-lower
    return dict(coefficient=enclosure(coeff), mae_gain=enclosure((lower, upper)), mae_after=enclosure(post))


def cases(paper, splits):
    curve, hist = paper['S19'], paper['S20']
    for mode in ('flat', 'endpoints', 'flat_retention'):
        facts = build(curve, hist, splits['h'], mode)
        use_tail = mode != 'flat_retention'
        boxes = {}
        for key, law in facts.items():
            point = next(row for row in curve if row['fraction'] == Q(int(key[:-1]), 100))
            boxes[key] = ranks(law, hist[key], splits['h'] * point['seeds'], use_tail)
        yield mode, facts, boxes


def main():
    z, paper, splits = historical_inputs()
    mean = sum(v*w for v, w in z)
    result = {}
    for mode, facts, order in cases(paper, splits):
        oracle, pairs = {}, {}
        for key, law in facts.items():
            limit = 2*(law.mae+EPS) / mean
            _, high, coefficient = envelope(order[key], z, (-limit, limit))
            bound = max(ZERO, law.mae-EPS-high)
            oracle[key] = dict(mae_floor=floor(bound*10**6) / 1e6, rational=str(bound),
                               relaxed_gain_arg=float(coefficient))
        for i, j in product(facts, repeat=2):
            a, b = facts[i], facts[j]
            shift = (ZERO, ZERO) if i == j else (b.bias[0]-a.bias[1], b.bias[1]-a.bias[0])
            pairs[f'{i} to {j}'] = compare(b, shift, order[j], z, mean)
        result[mode] = dict(oracle=oracle, pairs=pairs)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
