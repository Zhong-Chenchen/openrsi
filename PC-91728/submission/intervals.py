"""Exact continuum check of the residual four-mode ranges. Standard library only."""
from fractions import Fraction
from math import comb, factorial
from four import shell, dimension

LAST = 69
ORDER = 72
DEGREE = ORDER + 6
SCALE = 1 << 300
NFACT = factorial(DEGREE)
BERNSTEIN = [[comb(i, j)*factorial(j)*factorial(DEGREE-j) for j in range(i+1)]
             for i in range(DEGREE+1)]


def ceiling(n, d):
    return (n+d-1)//d


def exponential_base(a):
    """Round down from the odd Taylor sum at a/64, then square six times."""
    assert 0 <= a <= 64 and factorial(100) > SCALE
    term = Fraction(1)
    total = term
    for j in range(1, 100):
        term *= -a/(64*j)
        total += term
    value = int(total*SCALE)
    for _ in range(6):
        value = value*value//SCALE
    return value


def exponential_table(offset, h, max_rate):
    """Integer lower endpoints for exp(-q * offset * h) in units of 1/SCALE."""
    base = exponential_base(offset*h)
    values = [SCALE]
    for q in range(max_rate):
        values.append(values[-1]*base//SCALE)
    return values


def shift_matrix(offset, u, v):
    # Entry (i,j) gives [z^i] v^6 ((offset+z)*u/v)^j.
    return [[comb(j, i)*offset**(j-i)*u**j*v**(6-j) for j in range(i, 7)]
            for i in range(7)]


def scaled_exp_poly(rate, u, v, scale):
    # scale = v^ORDER ORDER!, so all divisions here are exact.
    out = [scale]
    for j in range(1, ORDER+1):
        out.append(out[-1]*(-rate*u)//(v*j))
    return out


def lower_polynomials(offset, h, last):
    """One lower polynomial per rank, scaled by a common integer on a cell."""
    u, v = h.numerator, h.denominator
    matrix = shift_matrix(offset, u, v)
    upper_powers = [(u*(offset+1))**j*v**(6-j) for j in range(7)]
    bases = exponential_table(offset, h, last**2)
    exp_scale = v**ORDER * factorial(ORDER)
    scale = 288 * v**6 * SCALE * exp_scale
    rem = ceiling(SCALE, offset**(ORDER+1))
    # The base error is < 192/SCALE. At most LAST^2 rounded products follow.
    assert 193 * last**2 < 2**21
    error_unit = (2**21 + rem) * exp_scale
    exponentials = {}
    prefixes = [[0]*(DEGREE+1) for _ in range(3)]
    for s in range(last+1):
        poly = [0]*(DEGREE+1)
        for q, p in shell(s).items():
            magnitude = sum(abs(c)*power for c, power in zip(p, upper_powers))
            poly[0] -= error_unit*magnitude
            if bases[q] == 0:
                continue
            if q not in exponentials:
                exponentials[q] = scaled_exp_poly(q, u, v, exp_scale)
            for j, row in enumerate(matrix):
                value = bases[q]*sum(c*b for c, b in zip(p[j:], row))
                if value:
                    for i, t in enumerate(exponentials[q]):
                        poly[i+j] += value*t
        # Three prefix sums implement binom(k-s+2,2), including all error terms.
        for prefix in prefixes:
            for j, value in enumerate(poly):
                prefix[j] += value
            poly = prefix
        if s:
            yield s, poly, scale


def cells():
    # Adjacent dyadic bands, with eight equal cells per band.
    for power in range(-3, 8):
        h = Fraction(2)**power/48
        for offset in range(8, 16):
            a = offset*h
            last = LAST
            if a < Fraction(1, 6):
                while last and (last+3)**2*a >= 36:
                    last -= 1
            else:
                while last and (last//2+1)**2*a >= 216:
                    last -= 1
            yield offset, h, last


def check():
    end = [Fraction(1, 48)]*(LAST+1)
    count = 0
    minimum = None
    worst = None
    for offset, h, last in cells():
        a, b = offset*h, (offset+1)*h
        for k, p, scale in lower_polynomials(offset, h, last):
            if a != end[k]:
                assert end[k]*(k+3)**2 >= 36 and a == Fraction(1, 6)
            end[k] = b
            bound = min(sum(c*t for c, t in zip(p, row)) for row in BERNSTEIN)
            denom = NFACT * scale * dimension(k)
            assert bound > 0, (k, a, b, float(Fraction(bound, denom)))
            if minimum is None or bound*minimum.denominator < minimum.numerator*denom:
                minimum = Fraction(bound, denom)
                worst = k, a, b
            count += 1
    for k, b in enumerate(end[1:], 1):
        assert b >= 40 or (b >= Fraction(1, 6) and b*(k//2+1)**2 >= 216)
    print(f'Ranks 1..{LAST}, {count} rank-interval pairs, degree {DEGREE}, all Bernstein bounds positive')
    k, left, right = worst
    bits = 0
    while minimum * 2**bits < 1:
        bits += 1
    print(f'All tested epsilon bounds >= 2^-{bits}. Smallest bound at k={k}, [{left},{right}]')
    print('Coverage checked from 1/48 to the large-x or Fejer threshold, allowing the analytic weak range.')


if __name__ == '__main__':
    check()
