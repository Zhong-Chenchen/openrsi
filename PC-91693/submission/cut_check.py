#!/usr/bin/env python3
"""Check the common-unmatched cut certificate against the literal graph."""
from fractions import Fraction
from itertools import product
from math import asin, comb, erf, exp, pi, sqrt

from exact import crossing, walk


def unmatched(bits):
    stack = []
    remaining = []
    for i, bit in enumerate(bits, 1):
        if bit == 1:
            stack.append(i)
        elif stack:
            stack.pop()
        else:
            remaining.append(i)
    return remaining + stack


def main():
    for m in range(1, 10, 2):
        paths = []
        for bits in product((-1, 1), repeat=m):
            positions = unmatched(bits)
            minus = sum(bits[i - 1] == -1 for i in positions)
            paths.append((walk(bits), positions, minus))
        z_sum = z_square_sum = certificates = 0
        for u, up, s in paths:
            for v, vp, t in paths:
                common = set(up[::2]) & set(vp[::2])
                z = 0
                for i in common:
                    j, h = up.index(i) + 1, vp.index(i) + 1
                    if j <= s and h > t:
                        z += 1
                    if s < j and t >= h:
                        certificates += 1
                        assert not crossing(u, v)
                z_sum += z
                z_square_sum += z * z
        count = 4 ** m
        def q(d):
            return Fraction(comb(2*d, d), 4**d)
        expected_second = Fraction(1, 4) + sum(
            (q(d)**2 / 8 for d in range(1, (m-1)//2 + 1)), Fraction())
        assert Fraction(z_sum, count) == Fraction(1, 4)
        assert Fraction(z_square_sum, count) == expected_second
        print(f'm={m} pairs={count} forced_zero_certificates={certificates} '
              f'E_Z={Fraction(z_sum, count)} E_Z2={expected_second}')

    p = exp(-2) - exp(-4.5)
    q = erf(1 / sqrt(2)) - sqrt(2 / pi) * exp(-0.5)
    window = 2 * (asin(sqrt(2 / 3)) - asin(sqrt(1 / 3)))
    mu = (p * q)**2 * window / (4 * pi)
    coefficient = pi * mu**2 / 49
    assert p > 0 and q > 0 and coefficient > 0
    print(f'P={p:.12g} Q={q:.12g} mu={mu:.12g} '
          f'upper_correction_coefficient={coefficient:.12g}')


if __name__ == '__main__':
    main()
