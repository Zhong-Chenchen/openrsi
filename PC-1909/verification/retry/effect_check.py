"""Independent rational series check and a finite experiment with dependent pairs."""
from fractions import Fraction as Q
from itertools import product
from math import prod

from check import sample_tail


def log_bounds(value):
    """Enclose log(value) for value >= 1 by a positive atanh series."""
    y = (value - 1) / (value + 1)
    assert 0 <= y <= Q(1, 3)
    partial = sum(2 * y**m / m for m in range(1, 64, 2))
    remainder = 2 * y**65 / (65 * (1 - y*y))
    return partial, partial + remainder


def check_endpoint(pp, candidate):
    up = log_bounds(Q(33, 32))
    down = log_bounds(Q(32, 31))
    penalty = log_bounds(Q(3200 + pp, 3200))
    two = log_bounds(Q(2))
    residual = log_bounds(Q(1800, 1024))
    threshold = [10 * two[i] + residual[i] for i in (0, 1)]
    for k in (candidate - 1, candidate):
        if k < 0:
            continue
        lower, upper = [(17789 - k) * up[i] - 6231 * down[1-i]
                        - (57655 - k) * penalty[1-i] - threshold[1-i] for i in (0, 1)]
        if k == candidate - 1:
            assert lower > 0
        else:
            assert upper < 0
    print("log series endpoint checked", pp, candidate)


def toy():
    # For each composition the entries are probabilities, in eighths,
    # of (AIRSS, UniMat) = (0,0), (0,1), (1,0), (1,1).
    laws = [(1, 3, 1, 3), (1, 1, 5, 1), (3, 1, 1, 3), (1, 5, 0, 2)]
    laws.sort(key=lambda law: law[1] - law[2])
    differences = [Q(law[1] - law[2], 8) for law in laws]
    rate = Q(1, 2)
    crossing = Q(2)
    mass = crossed = Q(0)
    for outcome in product(range(4), repeat=len(laws)):
        weight = prod(Q(law[i], 8) for law, i in zip(laws, outcome))
        mass += weight
        signed = [(0, 1, -1, 0)[i] for i in outcome]
        wealth = maximum = Q(1)
        for d, value in zip(differences, signed):
            wealth *= (1 + rate * value) / (1 + rate * d)
            maximum = max(maximum, wealth)
        if maximum >= crossing:
            crossed += weight
        for margin in (Q(0), Q(1, 8), Q(1, 4), Q(1, 2)):
            count = sum(d > margin and sign == 1 for d, sign in zip(differences, signed))
            lower = ((1 + rate)**(signed.count(1) - count) * (1 - rate)**signed.count(-1)
                     / (1 + rate * margin)**(len(signed) - count))
            assert lower <= maximum
    assert mass == 1 and crossed <= 1 / crossing
    print("256 paired outcomes x 4 margins, crossing probability", crossed, "PASS")


def main():
    for population, sample, observed, cutoff in ((25738, 309, 231, 17789), (31917, 157, 137, 25686)):
        assert sample_tail(population, cutoff - 1, sample, observed) < Q(1, 60)
        assert sample_tail(population, cutoff, sample, observed) >= Q(1, 60)
    for pp, lower in ((0, 11117), (5, 8630), (10, 5866), (15, 2777), (18, 743), (19, 31), (20, 0)):
        check_endpoint(pp, lower)
    toy()


if __name__ == "__main__":
    main()
