"""Pairing-free prevalence and displacement bounds for the original runs."""
from fractions import Fraction as Q
from itertools import combinations
import json
from math import floor
from pathlib import Path

from drift_bounds import build, EPS


def tail_bounds(a, b):
    # Fractions at or above each threshold are bounded before choosing a
    # coupling. A shared crystal's reference cancels from each difference.
    left = [sum(w for _, u, w in a.bins if u*20 <= x) for x in range(-20, 81)]
    right = [sum(w for l, _, w in b.bins if l*20 >= x) for x in range(-20, 81)]
    curve = []
    for displacement in range(101):
        count = max(Q(0), max(m + n - 1 for m, n in zip(left, right[displacement:])))
        curve.append(floor(count * 10**6) / 1e6)
    return curve


def main():
    stats = json.loads(Path('results/paper.json').read_text(), parse_float=Q)
    splits = json.loads(Path('results/splits.json').read_text())
    for point, trial in zip(stats['S19'], splits['sizes'], strict=True):
        assert point['n'] == trial['csv_n']
        point['seeds'] = trial['sampling_seeds']
    report = {'grid_eV_per_atom': '0, 0.05, ..., 5.00'}
    for mode in ('flat', 'endpoints', 'flat_retention'):
        populations = build(stats['S19'], stats['S20'], splits['h'], mode)
        results = {}
        for (s, a), (t, b) in combinations(populations.items(), 2):
            displaced = tail_bounds(a, b)
            floor_mae = max(Q(0), b.floor() - (a.mae + EPS))
            results[f'{s} to {t}'] = dict(min_fraction=displaced,
                min_mean_absolute_change_after_any_translation=floor(floor_mae * 10**6) / 1e6)
        report[mode] = results
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
