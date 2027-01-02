"""Variance-one four-mode shell polynomials, scaled by Z4 = 288."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
from math import comb, factorial, prod


def hermite_even(n):
    """Coefficients of He_{2n}(sqrt(X)) in ascending order."""
    return [(-1)**(n-j) * factorial(2*n) // (2**(n-j)*factorial(n-j)*factorial(2*j))
            for j in range(n+1)]


def components():
    """Apply inverse heat flow to Delta(a^2,b^2,c^2)^2."""
    out = Counter()
    perms = list(permutations((0, 1, 2)))
    for p in perms:
        for r in perms:
            sign = (-1)**sum(t[i] > t[j] for t in (p, r) for j in range(3) for i in range(j))
            a, b, c = (hermite_even(i+j) for i, j in zip(p, r))
            for i, u in enumerate(a):
                for j, v in enumerate(b):
                    for l, w in enumerate(c):
                        out[i, j, l] += sign*u*v*w
    return [(i, j, l, i+j+l, v) for (i, j, l), v in out.items() if v]


TERMS = components()


def polynomial(m):
    """m has four coordinates summing to zero. Return 288 times the polynomial."""
    a, b, c = [[(m[0]+v)**(2*j) for j in range(5)] for v in m[1:]]
    result = [0]*7
    for i, j, l, degree, coef in TERMS:
        result[degree] += coef*a[i]*b[j]*c[l]
    return result


def partitions(s, length, least=1):
    if length == 1:
        if s >= least:
            yield (s,)
        return
    for first in range(least, s//length+1):
        for rest in partitions(s-first, length-1, first):
            yield (first,) + rest


def orbits(s):
    if s == 0:
        yield (0, 0, 0, 0), 1
        return
    for p in range(1, 4):
        for r in range(1, 5-p):
            for pos in partitions(s, p):
                for neg in partitions(s, r):
                    if pos > neg:
                        continue
                    m = pos + (0,)*(4-p-r) + tuple(-v for v in neg)
                    size = 24 // prod(factorial(j) for j in Counter(m).values())
                    yield m, size if pos == neg else 2*size


@lru_cache(None)
def shell(s):
    polys = defaultdict(lambda: [0]*7)
    count = 0
    for m, size in orbits(s):
        q = sum(v*v for v in m)//2
        count += size
        for j, c in enumerate(polynomial(m)):
            polys[q][j] += size*c
    assert count == (10*s*s+2 if s else 1)
    return dict(polys)


def dimension(k):
    return comb(k+3, 3)**2 - comb(k+2, 3)**2
