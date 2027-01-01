"""Outer bounds on the prespecified mean-preserving readout, no fitted offsets.

Only published aggregate summaries enter this *evaluation*. Use fractions for
all mass, loss and optimization calculations after the source digitization.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json
from math import ceil, floor
from pathlib import Path


EPS = Q(1, 10**6)
ZERO = Q(0)


def enclosure(bounds):
    """Outward rounding to six decimal places for display only."""
    lo, hi = bounds
    assert lo <= hi
    return [floor(10**6 * lo) / 1e6, ceil(10**6 * hi) / 1e6]


@dataclass(frozen=True)
class Distribution:
    mae: Q
    bins: tuple  # (left endpoint, right endpoint, guaranteed probability mass)

    @property
    def guaranteed(self):
        return sum(mass for _, _, mass in self.bins)

    @property
    def bias(self):
        positive = sum(mass * max(l, 0) for l, _, mass in self.bins)
        negative = sum(mass * max(-u, 0) for _, u, mass in self.bins)
        assert positive + negative <= self.mae + EPS
        return 2*positive - self.mae - EPS, self.mae + EPS - 2*negative

    def gain(self, c):
        """Bounds on E[|e| - |e-c|] for this particular value of c."""
        # The integrand is monotone on each side of c=0 as a function of e.
        hidden = (1 - self.guaranteed) * abs(c)
        lo, hi = -hidden, hidden
        for l, u, mass in self.bins:
            a, b = abs(l) - abs(l-c), abs(u) - abs(u-c)
            lo += mass * min(a, b)
            hi += mass * max(a, b)
        return lo, hi

    def gain_over(self, shift):
        l, u = shift
        # Each envelope is piecewise affine. Only endpoints, zero and visible
        # bin boundaries can be breakpoints, even with arbitrary unseen tails.
        knots = {l, u}
        knots.update(x for a, b, _ in self.bins for x in (a, b, ZERO) if l <= x <= u)
        vals = [self.gain(c) for c in knots]
        return min(g[0] for g in vals), max(g[1] for g in vals)

    def floor(self):
        # For |c| >= 2 A the reverse triangle inequality already gives L(c)>=A.
        r = 2 * (self.mae + EPS)
        max_gain = self.gain_over((-r, r))[1]
        return max(ZERO, self.mae - EPS - max_gain)


def compare(a, b, same):
    if same:
        shift = ZERO, ZERO
    else:
        shift = b.bias[0] - a.bias[1], b.bias[1] - a.bias[0]
    gain = b.gain_over(shift)
    loss = max(ZERO, b.mae - EPS - gain[1]), b.mae + EPS - gain[0]
    return dict(shift=enclosure(shift), mae_after=enclosure(loss),
                mae_gain=enclosure(gain), bias_after=enclosure(a.bias))


def build(curve, hist, n_h, mode, retained=Q(9, 10)):
    facts = {}
    for datum in curve:
        fraction = datum['fraction']
        label = f'{int(100*fraction)}%'
        if fraction not in (Q(1, 100), Q(33, 100), Q(1)):
            continue
        path = hist[label]
        den = path['min_denominator']
        total = n_h * datum['seeds']
        assert den <= total < 2 * den
        assert [i for i in path['compatible_through_120000'] if i <= total] == [den]
        bins = []
        for j, count in enumerate(path['heights_as_counts']):
            if count is None or (mode != 'endpoints' and j not in path['single_bin']):
                continue
            if mode == 'flat_retention':
                # Lower the plot-derived conditional masses by 1e-8, then use
                # only the asserted minimum fraction of in-window observations.
                mass = retained * max(ZERO, Q(count, den) - Q(1, 10**8))
            else:
                mass = Q(count, total)
            bins.append((Q(j - 20, 20), Q(j - 19, 20), mass))
        facts[label] = Distribution(datum['h'], tuple(bins))
        assert ZERO <= facts[label].guaranteed <= 1
    return facts


def audit(facts):
    summary = {}
    for label, x in facts.items():
        pos = sum(m for l, _, m in x.bins if l >= 0)
        neg = sum(m for _, u, m in x.bins if u <= 0)
        all_floor = x.floor()
        summary[label] = dict(guaranteed_mass=enclosure((x.guaranteed, x.guaranteed)),
                              negative_fraction=enclosure((neg, 1-pos)), bias=enclosure(x.bias),
                              universal_offset_mae_floor=floor(10**6 * all_floor) / 1e6)
    pairs = {f'{i} to {j}': compare(facts[i], facts[j], i == j)
             for i, j in product(facts, repeat=2)}
    return dict(marginals=summary, pairs=pairs)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('paper', type=Path)
    parser.add_argument('splits', type=Path)
    args = parser.parse_args()
    paper = json.loads(args.paper.read_text(), parse_float=Q)
    splits = json.loads(args.splits.read_text(), parse_float=Q)
    curve = paper['S19']
    for point, split in zip(curve, splits['sizes'], strict=True):
        assert point['n'] == split['csv_n']
        point['seeds'] = split['sampling_seeds']
    result = {}
    for mode in ('flat', 'endpoints', 'flat_retention'):
        facts = build(curve, paper['S20'], splits['h'], mode)
        result[mode] = audit(facts)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
