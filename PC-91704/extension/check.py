"""Check the weighted-flow identity on all short nearest-neighbor paths."""

from collections import Counter
from fractions import Fraction
from itertools import product


def inverse_weight(k):
    return Fraction(1, k + 1)


def primitive(visits):
    return sum((inverse_weight(k) for k in range(1, visits + 1)), Fraction())


checked = 0
for length in range(13):
    for steps in product((-1, 1), repeat=length):
        for center in range(-2, 3):
            position = 0
            visits = Counter({0: 1})
            incoming = Fraction()
            outgoing = Fraction()
            initial_center = primitive(visits[center])
            for step in steps:
                destination = position + step
                if position in (center - 1, center + 1):
                    increment = inverse_weight(1 + visits[destination])
                    if destination == center:
                        incoming += increment
                    else:
                        outgoing += increment
                visits[destination] += 1
                position = destination

            assert incoming == primitive(visits[center]) - initial_center
            outer_primitive = primitive(visits[center - 2]) + primitive(visits[center + 2])
            assert outer_primitive >= outgoing
            exterior = sum(count for site, count in visits.items() if abs(site - center) > 1)
            assert 2 * primitive((exterior + 1) // 2) >= outer_primitive
            assert outer_primitive >= primitive(visits[center]) - initial_center + outgoing - incoming
            checked += 1

print(f"checked {checked} path-center pairs through 12 steps")
