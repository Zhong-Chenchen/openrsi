#!/usr/bin/env python3
"""Exact certificate for the full-cap translated-RM branch comparison."""
import itertools
from fractions import Fraction
from math import comb
import sympy as sp

# Count the syndrome by direct enumeration, independently of the formulas below.
counts = [[0] * 16 for _ in range(16)]
for mask in range(1 << 15):
    syndrome = 0
    for j in range(15):
        if mask & (1 << j):
            syndrome ^= j + 1
    counts[syndrome][mask.bit_count()] += 1
assert all(counts[s] == counts[1] for s in range(1, 16))
print('zero-syndrome counts:', counts[0])
print('nonzero-syndrome counts:', counts[1])

t, l = sp.symbols('t l')
def polynomials(syndrome):
    coefficients = counts[syndrome]
    terms = [coefficients[w] * t**w * (15 - w + w*l) for w in range(16)]
    return sum(terms), sum(terms[1::2])

a, o = polynomials(0)
b, k = polynomials(1)
differences = {'odd': sp.expand(k*a - o*b), 'even': sp.expand((b-k)*a - o*b)}

# Each displayed factor has nonnegative coefficients and a positive constant
# or positive value at t>0. Exact polynomial equality checks every identity.
Aodd = 2*(35*t**12 + 546*t**10 + 2145*t**8 + 2860*t**6 + 1365*t**4 + 210*t**2 + 7)
Bodd = 15*(1-t**2)*(1+t**2)*(t**4+6*t**2+1)*(t**8+28*t**6+70*t**4+28*t**2+1)
Codd = 14*t**16+420*t**14+2730*t**12+5720*t**10+4290*t**8+1092*t**6+70*t**4
Aeven = t**6+35*t**4+63*t**2+13
Beven = 15*(1-t**2)*(1+t**2)*(t**4+6*t**2+1)
Ceven = 13*t**8+63*t**6+35*t**4+t**2
odd_factor = 15*t*(1-t**2)**6
even_factor = 105*t**2*(1-t**2)**6*(t**2+1)*(t**4+6*t**2+1)
assert sp.expand(differences['odd'] - odd_factor*((1-l)*Aodd+l*Bodd+l*(1-l)*Codd)) == 0
assert sp.expand(differences['even'] - even_factor*((1-l)*Aeven+l*Beven+l*(1-l)*Ceven)) == 0
for poly in (Aodd, Codd, Aeven, Ceven):
    assert all(c >= 0 for c in sp.Poly(poly, t).all_coeffs())
assert Aodd.subs(t, 0) > 0 and Aeven.subs(t, 0) > 0
print('odd and even gap identities: exact; positive for 0 < t < 1, 0 <= l <= 1')

# RM output flip is worse: a-2o is affine in l and positive at both ends.
for value in (0, 1):
    endpoint = sp.factor((a-2*o).subs(l, value))
    quotient = sp.cancel(endpoint/(15*(1-t)**6*(1-t if value else 1)))
    assert quotient.is_polynomial(t)
    assert all(c >= 0 for c in sp.Poly(quotient, t).all_coeffs())
    assert quotient.subs(t, 0) > 0
print('zero-syndrome output-flip gap: positive for 0 < t < 1, 0 <= l <= 1')

# Independent numerical checks use raw fault masks and exact rational arithmetic.
def raw(q, p):
    acceptance = [Fraction(0) for _ in range(16)]
    odd = [Fraction(0) for _ in range(16)]
    for w, c_by_s in enumerate(zip(*counts)):
        mass = Fraction(0)
        if w < 15:
            mass += Fraction(15-w, 15)*(1-q)*p**w*(1-p)**(14-w)
        if w:
            mass += Fraction(w, 15)*q*p**(w-1)*(1-p)**(15-w)
        for s, count in enumerate(c_by_s):
            acceptance[s] += count*mass
            if w % 2:
                odd[s] += count*mass
    return acceptance, odd

for p,q in itertools.product(map(Fraction, ('1/100', '1/7', '1/3', '49/100')),
                              map(Fraction, ('0', '1/2', '1'))):
    q *= p
    av, ov = raw(q,p)
    assert ov[0]*av[1] < ov[1]*av[0]
    assert ov[0]*av[1] < (av[1]-ov[1])*av[0]
    assert 2*ov[0] < av[0]
print('12 exact rational sample batches: passed')

p = Fraction(1, 100)
for q in (Fraction(0),p):
    av, ov = raw(q,p)
    x,y = 1-2*q,1-2*p
    assert 16*av[0] == 1+7*y**8+8*x*y**7
    assert 16*(av[0]-2*ov[0]) == x*y**14+7*x*y**6+8*y**7
    print('q =', q, 'RM acceptance =', float(av[0]), 'RM error =', float(ov[0]/av[0]))
print('Yang S73 endpoint checks: passed exactly')
print('PASS')
