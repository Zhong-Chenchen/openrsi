#!/usr/bin/env python3
"""Exact integer certificate for the face-balance improvement."""
from fractions import Fraction as F
from itertools import combinations_with_replacement
from math import pi, sqrt


def quantities(n):
    s = F(n - 6, n)
    p = F(0) if n == 6 else F(2, n)
    g = s * s / 27 - F(43, 13230) * p + F(17, 19845) * s
    return s, p, g


values = {n: quantities(n) for n in range(3, 100)}
smallest = None
count = 0
for sides in combinations_with_replacement(range(3, 100), 3):
    a, b, c = (values[n] for n in sides)
    q = a[0] + b[0] + c[0]
    p = a[1] + b[1] + c[1]
    m = sides.count(6)
    slack = q * q / 81 + a[2] + b[2] + c[2]
    assert slack >= 0, (sides, slack)
    certificate = 2000 * slack + (F(1, 2) - m) * q - p / 25
    assert certificate >= 0, (sides, certificate)
    if p and (smallest is None or certificate < smallest[0]):
        smallest = (certificate, sides)
    count += 1

# For n >= 100, g(n) >= (752-9051/100)/19845; the other
# two g terms are >= -1/19845.  |(1/2-m)q| <= 21/2 and p/25 <= 2/25.
tail_margin = 2000 * (F(752) - F(9051, 100) - 2) / 19845 - F(21, 2) - F(2, 25)
assert tail_margin > 0
assert smallest == (F(1, 875), (5, 6, 7))
t = F(43, 13230)
u = F(1, 455625)
assert 2 * 2000 * F(1, 25) < 729
for p in [F(1, 10), F(1, 2), F(1)]:
    old = pi * sqrt(float(t * p))
    new = pi * sqrt(float(t * p + u * p * p))
    print(f'p={float(p):.1f} old_b_rad={old:.12f} new_b_rad={new:.12f}')
print('finite_sorted_triples_checked=', count)
print('minimum_nonzero_type_slack=', smallest)
print('tail_lower_margin=', tail_margin)
print('base_coefficient=', t, 'quadratic_coefficient=', u)
print('certificate=PASS')
