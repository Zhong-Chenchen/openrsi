"""Small exact tests of the variance-one GUE character formula (standard library)."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement, permutations
from math import comb, factorial, prod


def multiply(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            c[i + j] += u * v
    return c


@lru_cache(None)
def vandermonde_square(n):
    signs = {}
    for p in permutations(range(n)):
        signs[p] = (-1) ** sum(p[i] > p[j] for j in range(n) for i in range(j))
    terms = Counter()
    for p, a in signs.items():
        for q, b in signs.items():
            terms[tuple(i + j for i, j in zip(p, q))] += a * b
    return {p: v for p, v in terms.items() if v}


@lru_cache(None)
def shifted_moment(n, m):
    # Ordinary polynomial in t, before substitution t = i sigma.
    out = [0] * (n + 1)
    for pairs in range(n // 2 + 1):
        j = n - 2 * pairs
        out[j] = factorial(n) // (2**pairs * factorial(pairs) * factorial(j)) * m**j
    return out


@lru_cache(None)
def fourier(m):
    n = len(m)
    coeff = [0] * (n * (n - 1) + 1)
    for powers, v in vandermonde_square(n).items():
        term = [v]
        for j, u in zip(powers, m):
            term = multiply(term, shifted_moment(j, u))
        for i, value in enumerate(term):
            coeff[i] += value
    assert all(c == 0 for c in coeff[1::2])
    z = prod(factorial(j) for j in range(1, n + 1))
    return tuple(Fraction((-1)**i * c, z) for i, c in enumerate(coeff[::2]))


def spectrum(n, k):
    sums = defaultdict(lambda: [0] * (n * (n - 1) // 2 + 1))
    for m in combinations_with_replacement(range(-k, k + 1), n):
        if sum(m):
            continue
        s = sum(max(0, u) for u in m)
        if s > k:
            continue
        q = sum(u*u for u in m) // 2
        count = factorial(n) // prod(factorial(c) for c in Counter(m).values())
        weight = count * comb(k - s + n - 2, n - 2)
        for i, a in enumerate(fourier(m)):
            sums[q][i] += weight * a
    return dict(sums)


def check():
    for n, limit in [(2, 12), (3, 7), (4, 4), (5, 2)]:
        for k in range(1, limit + 1):
            f = spectrum(n, k)
            dim = comb(k + n - 1, n - 1)**2 - comb(k + n - 2, n - 1)**2
            lam = k * (n + k - 1)
            series = [sum(multiply(p, [1, -q, Fraction(q*q, 2)])[i]
                          for q, p in f.items()) / dim for i in range(3)]
            assert series == [1, -lam, Fraction(6*lam**2 - n*lam, 12)]
            assert f[0][0] == comb(k + n - 2, n - 2) and not any(f[0][1:])
            if n == 2:
                assert f == {0: [1, 0], **{j*j: [2, -4*j*j] for j in range(1, k + 1)}}
        print(f'M={n}, k=1..{limit}: weak coefficients and strong limits OK')
    print('M=2 finite theta sum OK')
    assert fourier((-1, 0, 0, 1)) == (1, -4, Fraction(23, 6), Fraction(-16, 9),
                                        Fraction(25, 72), Fraction(-1, 36), 0)
    print('M=4 root polynomial OK')


if __name__ == '__main__':
    check()
