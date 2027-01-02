#!/usr/bin/env python3
"""Exact cyclotomic checks for equal-spin SU(2) recoupling and exponent bounds."""
from fractions import Fraction
from math import lcm
import sympy as s

x = s.Symbol('x')


def check_recoupling(L, m):
    mod = s.Poly(s.cyclotomic_poly(2 * L, x), x, domain=s.QQ)
    one = s.Poly(1, x, domain=s.QQ)
    X = s.Poly(x, x, domain=s.QQ)
    inv_x = s.invert(X, mod)
    def mul(a, b):
        return (a * b).rem(mod)
    def power(a, n):
        result = one
        for _ in range(n):
            result = mul(result, a)
        return result
    def quantum(n):
        return sum((mul(power(X, n - 1 - i), power(inv_x, i))
                    for i in range(n)), s.Poly(0, x, domain=s.QQ)).rem(mod)
    factorial = [one]
    for n in range(1, L):
        factorial.append(mul(factorial[-1], quantum(n)))
    def inverse(v):
        return s.invert(v, mod)
    def product(items):
        value = one
        for item in items:
            value = mul(value, item)
        return value
    def delta2(a):
        return mul(product([factorial[m-a], factorial[a], factorial[a]]),
                   inverse(factorial[m+a+1]))
    def entry(a, b):
        total = s.Poly(0, x, domain=s.QQ)
        lower = max(m+a, m+b)
        upper = min(2*m, m+a+b)
        for z in range(lower, upper+1):
            denominator = product([factorial[z-m-a], factorial[z-m-a],
                factorial[z-m-b], factorial[z-m-b], factorial[2*m-z],
                factorial[m+a+b-z], factorial[m+a+b-z]])
            numerator = factorial[z+1] if z+1 < L else s.Poly(0, x, domain=s.QQ)
            total += (-1)**z * mul(numerator, inverse(denominator))
        return product([quantum(2*a+1), quantum(2*b+1),
                        power(delta2(a), 2), power(delta2(b), 2), power(total, 2)])
    n = min(m, L-2-m)
    matrix = [[entry(a,b) for b in range(n+1)] for a in range(n+1)]
    for row in matrix:
        assert sum(row, s.Poly(0,x,domain=s.QQ)).rem(mod) == one
        for value in row:
            if L % 2 == 0:
                assert s.Poly(value.as_expr().subs(x, -x), x, domain=s.QQ).rem(mod) == value
    return n + 1


def check_exponents(k, r, t):
    amax = min(r-1, k-2-r)
    bmax = min(t-1, k-1-t)
    h = Fraction((k*r-(k-1)*t)**2-1, 4*k*(k-1))
    exponents = []
    for a in range(amax+1):
        for b in range(bmax+1):
            D = k*a-(k-1)*b
            exponents.append(Fraction(D*(D+1), k*(k-1))-4*h/3)
    assert len(exponents) == len(set(exponents))
    N = lcm(*(v.denominator for v in exponents))
    assert not amax or (2*N) % (k-1) == 0
    assert not bmax or (2*N) % k == 0


print('Exact q-6j squared row sums and q -> -q invariance for even L')
for L in range(4, 11):
    for m in range(L-1):
        channels = check_recoupling(L, m)
        print(f'L={L:2} m={m:2} channels={channels} PASS')
count = 0
for k in range(4, 31):
    for r in range(1, k-1):
        for t in range(1, k):
            check_exponents(k, r, t)
            count += 1
print(f'{count} minimal-model Kac labels, k=4..30, exponent divisibility PASS')
