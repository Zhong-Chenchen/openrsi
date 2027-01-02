#!/usr/bin/env python3
"""Exact finite checks of the formulas proved for all k in proof.md."""
from fractions import Fraction
from functools import reduce
from math import gcd, lcm
import sympy as s

t = s.Symbol('t')


def check(k):
    modulus = s.Poly(s.cyclotomic_poly(k, t), t, domain=s.QQ)

    def multiply(a, b):
        return (a * b).rem(modulus)

    def inverse(a):
        return s.invert(a, modulus)

    def power(a, n):
        return reduce(multiply, [a] * n, s.Poly(1, t, domain=s.QQ))

    T = s.Poly(t, t, domain=s.QQ)
    one = s.Poly(1, t, domain=s.QQ)
    it = inverse(T)
    q3 = multiply(it, one + T + power(T, 2))
    q5 = multiply(power(it, 2), sum((power(T, n) for n in range(5)), s.Poly(0, t, domain=s.QQ)))
    q2sq = multiply(it, power(one + T, 2))
    q6over4 = multiply(it, multiply(one - power(T, 6), inverse(one - power(T, 4))))
    q2sqover4sq = multiply(q2sq, multiply(power(T, 3), inverse(power(one + T + power(T, 2) + power(T, 3), 2))))
    a = inverse(q3)
    matrix = [
        [power(a, 2), a, multiply(q5, power(a, 2))],
        [a, multiply(power(q6over4, 2), power(a, 2)), multiply(multiply(q2sqover4sq, q5), a)],
        [multiply(q5, power(a, 2)), multiply(multiply(q2sqover4sq, q5), a), multiply(q2sqover4sq, power(a, 2))],
    ]
    for row in matrix:
        assert sum(row, s.Poly(0, t, domain=s.QQ)).rem(modulus) == one
    h = Fraction(1, 16) + Fraction(k - 2, k)
    weights = [Fraction(a, 2) + b for a in (0, 1) for b in (Fraction(0), Fraction(k-2, k), Fraction(4*k-6, k))]
    exponents = [v - 4*h/3 for v in weights]
    assert len(set(exponents)) == 6
    N = lcm(*(v.denominator for v in exponents))
    assert 2*N % k == 0
    print(f'k={k:2} N={N:3} six distinct exponents; k divides 2N; exact squared row sums=1')


print('Exact cyclotomic quotient checks, t = exp(2 pi i/k)')
for k in range(6, 17):
    check(k)
print('PASS')
