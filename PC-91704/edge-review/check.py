#!/usr/bin/env python3
"""Exhaustive finite-path checks; all arithmetic is exact."""
from collections import defaultdict
from fractions import Fraction
from itertools import product


def check_path(steps, centre, weight):
    positions = [0]
    for step in steps:
        positions.append(positions[-1] + step)
    local = defaultdict(lambda: 1)
    local[0] += 1
    initial = dict(local)
    clocks = defaultdict(Fraction)
    h = lambda k: sum((Fraction(1, weight(j)) for j in range(1, k)), Fraction())
    crossing_prefix = {1: [Fraction()], -1: [Fraction()]}
    centre_levels = [local[centre]]
    for x, y in zip(positions, positions[1:]):
        m = local[centre]
        for side in (1, -1):
            edge = centre + side
            increment = Fraction((x == centre and y == edge) -
                                 (x == edge and y == centre), m)
            crossing_prefix[side].append(crossing_prefix[side][-1] + increment)
        clocks[x, y] += Fraction(1, weight(local[y]))
        local[y] += 1
        centre_levels.append(local[centre])
    m = local[centre]
    cm = initial.get(centre, 1)
    for side in (1, -1):
        outer = centre + 2 * side
        inner = centre + side
        exterior = centre + 3 * side
        opposite = centre - side
        lhs = h(local[outer]) - h(m)
        rhs = (clocks[exterior, outer] - clocks[opposite, centre]
               - (clocks[inner, centre] - clocks[inner, outer])
               + h(initial.get(outer, 1)) - h(cm))
        assert lhs == rhs
        values = crossing_prefix[side]
        for s in range(len(positions)):
            for t in range(s, len(positions)):
                assert abs(values[t] - values[s]) <= Fraction(1, centre_levels[s])
    return 2 * len(positions) * (len(positions) + 1) // 2


def main():
    length = 10
    paths = 0
    intervals = 0
    # Rational increasing sequences, including a constant weight.
    weights = (lambda k: 1, lambda k: k, lambda k: k * k + 1)
    for steps in product((-1, 1), repeat=length):
        for centre in range(-2, 3):
            for weight in weights:
                intervals += check_path(steps, centre, weight)
                paths += 1
    print(f"path-centre-weight cases: {paths}")
    print(f"edge-interval alternation checks: {intervals}")
    print(f"exact clock identities checked: {2 * paths}")
    print("PASS")


if __name__ == '__main__':
    main()
