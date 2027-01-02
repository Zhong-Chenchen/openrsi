#!/usr/bin/env python3
"""Finite-path checks of the clock and edge-count identities in leakage.md."""
from fractions import Fraction
from itertools import product


def weight(k):
    return k + 1


def check(path):
    local = {i: 1 for i in range(-20, 21)}
    local[path[0]] += 1
    initial = local.copy()
    directed = {(a, b): 0 for a in range(-4, 5) for b in (a - 1, a + 1)}
    clocks = {edge: Fraction() for edge in directed}
    departure_costs = []
    return_costs = []
    q = 0
    for source, dest in zip(path, path[1:]):
        if (source, dest) in directed:
            directed[source, dest] += 1
            clocks[source, dest] += Fraction(1, weight(local[dest]))
        if source == 2 and dest == 3:
            departure_costs.append(Fraction(1, weight(local[2])))
        if source == 3 and dest == 2:
            return_costs.append(Fraction(1, weight(local[2])))
        if source == 1 and dest == 0:
            q += 1
        local[dest] += 1
    assert return_costs == departure_costs[:len(return_costs)]
    assert len(departure_costs) - len(return_costs) in (0, 1)
    for site in (-2, -1, 0, 1, 2):
        increment = sum((Fraction(1, weight(k)) for k in range(initial[site], local[site])), Fraction())
        assert increment == clocks[site - 1, site] + clocks[site + 1, site]
    for site in (-2, -1, 0, 1):
        assert abs(directed[site, site + 1] - directed[site + 1, site]) <= 1
    error = abs(2 * q - local[0] - local[1] + local[-1])
    assert error <= 2 * (local[2] + local[-2]) + 5
    for left in range(1, 12):
        for right in range(1, 12):
            assert Fraction(weight(right), weight(left) + weight(right)) / weight(right) == Fraction(weight(left), weight(left) + weight(right)) / weight(left)


count = 0
for length in range(13):
    for directions in product((-1, 1), repeat=length):
        path = [0]
        for direction in directions:
            path.append(path[-1] + direction)
        check(path)
        count += 1
print('Finite-path clock identities, returns, flow and centering: PASS')
print(f'Nearest-neighbour paths through 12 steps: {count}')
print('Weight used for exact algebraic diagnostics: w(k)=k+1')
print('Finite diagnostics do not prove the stochastic asymptotic theorem.')
