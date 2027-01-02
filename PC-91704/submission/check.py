#!/usr/bin/env python3
"""Exact finite-path diagnostics for the counting and inverse-weight identities."""
from collections import Counter
from fractions import Fraction
from itertools import product


def weight(k):
    return k + 1


def potential(visits):
    return sum((Fraction(1, weight(k)) for k in range(1, visits + 1)), Fraction())


paths = 0
checks = 0
max_excess = -10
for steps in range(13):
    for directions in product((-1, 1), repeat=steps):
        path = [0]
        for direction in directions:
            path.append(path[-1] + direction)
        paths += 1
        for center in range(-2, 3):
            left, right = center - 1, center + 1
            counts = Counter([path[0]])
            initial = potential(counts[right]) - potential(counts[left])
            martingale = Fraction()
            exterior = Fraction()
            for current, dest in zip(path, path[1:]):
                if dest in (left, right):
                    term = Fraction(1 if dest == right else -1, weight(1 + counts[dest]))
                    if current == center:
                        martingale += term
                        wr = weight(1 + counts[right])
                        wl = weight(1 + counts[left])
                        assert Fraction(wr, wr + wl) / wr - Fraction(wl, wr + wl) / wl == 0
                    else:
                        exterior += term
                counts[dest] += 1
            final = potential(counts[right]) - potential(counts[left])
            assert final == initial + martingale + exterior
            outside = sum(count for site, count in counts.items() if site not in (left, center, right))
            excess = abs(counts[center] - counts[left] - counts[right]) - outside
            max_excess = max(max_excess, excess)
            assert excess <= 2
            checks += 1
print('Exact path identities and centered increments: PASS')
print(f'Paths through 12 steps: {paths}')
print(f'Path-center checks: {checks}')
print(f'Maximum path-count excess: {max_excess}')
print('These finite diagnostics do not prove the asymptotic theorem.')
