"""Independent residual proof. No imports of the other solution programs.

Use the four-variable Laplacian, sorted weights without reversal, an alternative
band partition, centered signed Taylor series, and a half-interval power test.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb, factorial, prod

MAX_RANK = 69
N = 66
BITS = 600
ONE = 1 << BITS
ERROR = ONE >> 225


def heat_polynomial():
    terms = {(0, 0, 0, 0): 1}
    for i in range(4):
        for j in range(i):
            result = Counter()
            for monomial, value in terms.items():
                for left, coefficient in enumerate((1, -2, 1)):
                    powers = list(monomial)
                    powers[i] += left
                    powers[j] += 2-left
                    result[tuple(powers)] += coefficient*value
            terms = {m: v for m, v in result.items() if v}
    out = []
    for j in range(7):
        out.extend((6-j, *powers, value) for powers, value in terms.items())
        laplacian = Counter()
        for monomial, value in terms.items():
            for index, degree in enumerate(monomial):
                if degree >= 2:
                    powers = list(monomial)
                    powers[index] -= 2
                    laplacian[tuple(powers)] -= value*degree*(degree-1)
        divisor = 2*(j+1)
        assert all(value % divisor == 0 for value in laplacian.values())
        terms = {m: v//divisor for m, v in laplacian.items() if v}
    return out


def generate():
    heat = heat_polynomial()
    rows = [defaultdict(lambda: [0]*7) for _ in range(MAX_RANK+1)]
    powers = {v: [v**j for j in range(7)] for v in range(-MAX_RANK, MAX_RANK+1)}
    for a in range(-MAX_RANK, 1):
        for b in range(a, -a//3+1):
            for c in range(b, (-a-b)//2+1):
                d = -a-b-c
                mass = d + max(c, 0) + max(b, 0)
                if mass > MAX_RANK:
                    continue
                assert a <= b <= c <= d
                count = 24 // prod(factorial(n) for n in Counter((a, b, c, d)).values())
                q = (a*a+b*b+c*c+d*d)//2
                assert q <= mass**2
                poly = rows[mass][q]
                x, y, z, w = powers[a], powers[b], powers[c], powers[d]
                for j, r, s, t, u, coeff in heat:
                    poly[j] += count*coeff*x[r]*y[s]*z[t]*w[u]
    for k in range(MAX_RANK+1):
        at_zero = sum(comb(k-s+2, 2)*sum(p[0] for p in rows[s].values()) for s in range(k+1))
        assert at_zero == 288*(comb(k+3, 3)**2-comb(k+2, 3)**2)
    print('Independent 4D inverse heat expansion:', len(heat), 'monomials,',
          sum(map(len, rows)), 'shell-rate rows. All dimensions agree.', flush=True)
    return rows


def exp_center(center, qmax):
    # Approximate exp(-center) by (1+center/2^288)^(-2^288).
    assert 0 < center < 43
    inv = Fraction(1, 1) / (1 + center / (1 << 288))
    value = int(inv*ONE)
    for _ in range(288):
        value = value*value >> BITS
    table = [ONE]
    for _ in range(qmax):
        table.append(table[-1]*value >> BITS)
    return table


def half_test(poly):
    # Check both (1+y)^d p(+/- y/(1+y)) by their ordinary coefficients.
    degree = len(poly)-1
    for i in range(degree+1):
        even = sum(poly[j]*comb(degree-j, i-j) for j in range(0, i+1, 2))
        odd = sum(poly[j]*comb(degree-j, i-j) for j in range(1, i+1, 2))
        if even <= abs(odd):
            return False
    return True


def check_cell(rows, offset, radius, ranks):
    u, v = radius.numerator, radius.denominator
    a = (offset-1)*radius
    bases = exp_center(offset*radius, min(ranks[-1]**2, int(180/a)))
    scale = factorial(N)*v**N
    norm = [(u*(offset+1))**j*v**(6-j) for j in range(7)]
    shifts = [[comb(j, i)*offset**(j-i)*u**j*v**(6-j) for j in range(i, 7)]
              for i in range(7)]
    exp_coeffs = {}
    shells = []
    for row in rows[:ranks[-1]+1]:
        total = [0]*(N+7)
        for q, poly in row.items():
            total[0] -= ERROR*scale*sum(abs(t)*z for t, z in zip(poly, norm))
            if q >= len(bases):
                continue
            if q not in exp_coeffs:
                coeffs = [scale*bases[q]]
                for i in range(1, N+1):
                    coeffs.append(coeffs[-1]*(-q*u)//(i*v))
                exp_coeffs[q] = coeffs
            for i, shift in enumerate(shifts):
                factor = sum(t*z for t, z in zip(poly[i:], shift))
                if factor:
                    for j, exp_term in enumerate(exp_coeffs[q]):
                        total[i+j] += factor*exp_term
        shells.append(total)
    for k in ranks:
        lower = [0]*(N+7)
        for s in range(k+1):
            weight = (k-s+1)*(k-s+2)//2
            for i, term in enumerate(shells[s]):
                lower[i] += weight*term
        assert half_test(lower), (a, radius, k)


def check():
    # Uniform error budget proved in independent.md.
    base_error = Fraction(43**2, 1 << 288) + Fraction(1 << 289, ONE)
    center_error = MAX_RANK**2 * (base_error + Fraction(1, ONE))
    assert center_error * 3**15 + Fraction(1, 12**(N+1)) < Fraction(ERROR, ONE)
    assert Fraction(8, 3)**180 > 2**225
    rows = generate()
    count = 0
    start = Fraction(1, 48)
    for band in range(11):
        radius = Fraction(2**band, 576)
        for step in range(6):
            offset = 13+2*step
            left, right = (offset-1)*radius, (offset+1)*radius
            assert left == start
            assert not left < Fraction(1, 6) < right
            start = right
            ranks = []
            for k in range(1, MAX_RANK+1):
                if right <= Fraction(1, 6) and (k+3)**2*left >= 36:
                    continue
                if left >= Fraction(1, 6) and (k//2+1)**2*left >= 216:
                    continue
                ranks.append(k)
            if ranks:
                check_cell(rows, offset, radius, ranks)
                count += len(ranks)
    assert start >= 40
    assert (MAX_RANK+4)**2 >= 36*48 and ((MAX_RANK+1)//2+1)**2 >= 6*216
    print(f'Independent centered proof: {count} rank-interval pairs, {2*count} half-intervals, degree {N+6}. PASS')


if __name__ == '__main__':
    check()
