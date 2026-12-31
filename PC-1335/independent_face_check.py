#!/usr/bin/env python3
"""Integer-only replay using a common polynomial denominator."""
from itertools import combinations_with_replacement
from fractions import Fraction

count = 0
for a, b, c in combinations_with_replacement(range(3, 100), 3):
    ns = (a, b, c)
    product = a * b * c
    qnum = sum((n - 6) * (product // n) for n in ns)
    pnum = sum(2 * (product // n) for n in ns if n != 6)
    m = ns.count(6)
    jnum = 245 * qnum * qnum
    for n in ns:
        if n != 6:
            jnum += (752 * n * n - 9051 * n + 26460) * (product // n) ** 2
    cert = 100000 * jnum + 25 * (1 - 2 * m) * qnum * 19845 * product - 2 * pnum * 19845 * product
    assert jnum >= 0 and cert >= 0, ns
    count += 1
print('independent_integer_triples_passed=', count)

# A regular 4.8.8 or 3.12.12 tiling has p=1.  Their uniform
# angles yield b^2/pi^2 equal to 1/72 or 1/18, respectively.
new_cost = Fraction(43, 13230) + Fraction(1, 455625)
for name, angle_cost in [('4.8.8', Fraction(1, 72)), ('3.12.12', Fraction(1, 18))]:
    assert angle_cost >= new_cost
    print(name, 'angle_cost=', angle_cost, 'certificate_slack=', angle_cost - new_cost)
print('independent_check=PASS')
