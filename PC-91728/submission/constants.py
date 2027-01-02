"""Rational checks of the constants in the two proofs."""
from collections import Counter
from fractions import Fraction as Q
from math import factorial

from four import TERMS


def bessel_checks():
    b = Q(10, 3)
    bounds = []
    for d in (0, 1):
        terms = [(-1)**j*(b/2)**(2*j+d)/(factorial(j)*factorial(j+d)) for j in range(12)]
        bounds.append((sum(terms), sum(terms[:-1])))
    (j0lo, j0hi), (j1lo, j1hi) = bounds
    assert j0lo < j0hi < 0 < j1lo < j1hi
    variance = b*b*(j0hi**2+j1lo**2)/2 - b*j0hi*j1lo/2
    assert variance > Q(209, 200)
    assert Q(22, 7)**2 < b*b - Q(3, 4)
    print('J1(10/3) > 0, V(10/3) > 209/200 and first gap comparison OK')


def multiply_linear(poly, linear):
    output = Counter()
    for powers, coef in poly.items():
        for index, factor in enumerate(linear):
            if factor:
                term = list(powers)
                term[index] += 1
                output[tuple(term)] += factor*coef
    return output


def corner_polynomial(forms):
    # Substitute the three unsquared Hadamard coordinates as forms in p,a,b.
    result = Counter()
    for i, j, l, _, coef in TERMS:
        term = {(0, 0, 0): coef}
        for power, linear in zip((2*i, 2*j, 2*l), forms):
            for _ in range(power):
                term = multiply_linear(term, linear)
        result.update(term)
    return {m: v for m, v in result.items() if v}


def corner_check():
    same = corner_polynomial(((0, -1, -1), (1, 1, 0), (1, 0, 1)))
    opposite = corner_polynomial(((0, -1, 1), (1, 1, 1), (1, 0, 0)))
    assert (len(same), len(opposite)) == (243, 224)
    assert same.pop((10, 0, 0)) == opposite.pop((10, 0, 0)) == -8
    errors = Counter()
    for m in same.keys() | opposite.keys():
        j, a, b = m
        moment = (2 if a else 1)*factorial(a)*(2 if b else 1)*factorial(b)
        exponent = 10-j+a+b
        assert exponent >= 2 and exponent % 2 == 0
        errors[exponent] += moment * max(0, same.get(m, 0), opposite.get(m, 0))
    margin = 8 - sum(Q(v, 6**d) for d, v in errors.items())
    assert margin == Q(90657717935, 297538935552) and margin/24 > Q(1, 100)
    print('Two-free error coefficients:', [errors[i] for i in sorted(errors)])
    print('Two-free margin at p=6:', margin)


def estimates():
    e = Q(8, 3)  # strict lower bound, used only to upper bound exponentials of negative numbers
    assert Q(2, 3)**6 * Q(11, 4)**6 < 288
    assert 128*40**6 / e**40 < 1
    assert Q(2, 3)*9*Q(5, 3) >= 10
    assert Q(3**10, 18)*Q(5, 3)*Q(9, 10)**2 > 4000
    # Dyadic lift counts. For r>=2, consecutive r*exp(-27(r^2-1))
    # terms have ratio below 1/2. The second bound starts at r=3.
    assert 8 + 2*16/e**81 < 9 and 24 + 2*24/e**135 < 25
    assert 4*25*Q(2, 3)**6 / 288 < 1
    assert 4*343*83**6 * 6**9 / e**162 < Q(1, 16)
    # Fejer error bounds, normalized by x^(-3/2) exp(-pi^2/x).
    assert 512*3*6**3*144**9 / e**84 < Q(1, 16)
    assert 512*6**2*13*144**9 / e**84 < Q(1, 16)
    # Partial Poisson bounds and the two sides of the crossover.
    assert Q(1, 6)**1 < Q(5, 12)**2
    assert 2*Q(22, 7) < Q(31, 12)**2 and 4*Q(22, 7) < Q(43, 12)**2
    assert 48*3*4*3 + 14*7*9 < 3000
    assert 3000*Q(2, 3)**6 / 288 < 1
    assert 100*Q(33**6, 9**5)*36 / e**27 < 1
    assert 2*Q(33**6, 10)*6**3*Q(5, 2) / e**27 < Q(1, 2)
    # Inner contour. Squared norm of x Lambda is at most 72 x + x^2/2.
    assert 1 - (Q(72, 48)+Q(1, 2*48**2))/6 > Q(7, 10)
    assert Q(7, 10) - Q(15, 48) - 4*256/e**12 > Q(1, 3)
    assert 256/e**11 + Q(54*96**7, factorial(7))/e**59 < Q(1, 6)
    print('Wrapped densities, Fejer tails, partial transforms, crossover and contour bounds OK')


if __name__ == '__main__':
    bessel_checks()
    corner_check()
    estimates()
