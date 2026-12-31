"""Exact local checks for the parity certificate, using only the standard library."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import prod, sqrt


def sign(n):
    return (n > 6)-(n < 6)


def h(n):
    if n <= 5:
        return F(41*(5-n), n)
    if n >= 7:
        return F(29*(n-7), n)
    return F(0)


def check_types():
    # Compare the expression after completing squares with its factorization.
    good = set()
    smallest_bad = None
    count = 0
    for ns in combinations_with_replacement(range(3, 100), 3):
        count += 1
        denominator = prod(ns)
        d = sum(map(sign, ns))
        raw = denominator*d*d
        factored = denominator*d*(d-1)
        for n in ns:
            sigma = sign(n)
            raw += (denominator//n)*(
                (34*sigma-3)*(n-6)-3*n*sigma**2-17*int(n != 6))
            factored += (denominator//n)*(
                41*max(5-n, 0)+29*max(n-7, 0))
        assert raw == factored >= 0
        if not raw:
            good.add(ns)
        else:
            assert raw >= 2*denominator
            gap = F(raw, denominator)
            if smallest_bad is None or gap < smallest_bad:
                smallest_bad = gap
    print("triples", count, "good", sorted(good), "minimum bad gap", smallest_bad)
    assert good == {(5, 6, 7), (5, 7, 7), (6, 6, 6), (6, 6, 7)}
    # For all n >= 8, 29(n-7)/n >= 29/8 by cross multiplication.
    assert h(8) == F(29, 8) and h(4) == F(41, 4)
    assert all(h(n) >= F(29, 8) for n in (8, 9, 99, 100, 10**16))
    return good


def check_rings(good):
    for n in (5, 7):
        residuals = []
        for adjacent in product([5, 6, 7], repeat=n):
            stars = [tuple(sorted((n, adjacent[j-1], adjacent[j]))) for j in range(n)]
            if any(star not in good for star in stars):
                continue
            ds = [sum(map(sign, star)) for star in stars]
            assert sum(ds) % 2 == 1
            error = 17*(n-6)-sum(3*sign(n)-d for d in ds)
            assert abs(error) >= 1
            residuals.append(error)
        print("sides", n, "cyclic words with labeled start", len(residuals),
              "residual sums", sorted(set(residuals)))
        assert min(map(abs, residuals)) == 1


if __name__ == "__main__":
    check_rings(check_types())
    # The largest possible projected component at a reflex corner is 4.
    projections = [3*star[0]-sum(star) for star in product((-1, 0, 1), repeat=3)]
    assert max(projections) == 4
    # Expand 3/2 (13+t)^2 - 68t and its completed square coefficientwise.
    shift = F(29, 3)
    assert (F(3, 2), 39-68, F(3*13**2, 2)) == (
        F(3, 2), -3*shift, F(3, 2)*shift**2+F(340, 3))
    print("minimum reflex reserve", F(340, 3))
    coefficient = (F(17, 2) + F(1, 35))/51**2
    assert coefficient == F(199, 60690)
    assert coefficient > F(43, 13230) + F(1, 455625)
    print("b^2/pi^2 per unit p", coefficient, "inverse", 1/coefficient)
    print("relative reduction in p upper bound", float(1 - 1/(315*coefficient)))
    for p in (F(1, 2), F(1), F(292, 1000)):
        print("p", p, "old minimum degrees", 180*sqrt(p/315),
              "new minimum degrees", 180*sqrt(coefficient*p))
    print("parity check PASS")
