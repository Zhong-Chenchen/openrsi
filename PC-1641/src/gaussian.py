"""Rigorous Gaussian shell export intervals for the phase-selected target (2, 3).

The exact phase algebra is from phase_check. Exponential enclosures are rational,
using range reduction and outward dyadic rounding. No floating point decisions.
"""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
import json

from phase_check import make_solution, multiply_terms, product


SCALE = 1 << 160


def round_down(x):
    return Q((x*SCALE).__floor__(), SCALE)


def round_up(x):
    return Q((x*SCALE).__ceil__(), SCALE)


@lru_cache(maxsize=8192)
def exp_minus(x):
    """Return rational lower and upper bounds on exp(-x) for x >= 0."""
    assert x >= 0
    steps = 0
    while x > 1:
        x /= 2
        steps += 1
    term = total = Q(1)
    for i in range(1, 41):
        term *= -x/i
        total += term
    lo = round_down(total - term*x/41)
    hi = round_up(total)
    for _ in range(steps):
        lo = round_down(lo*lo)
        hi = round_up(hi*hi)
    return lo, hi


def cosines(n, moving):
    # Invert (6) of the stationary calculation for beta=2 and sigma=3.
    a = 2*n + 1 + Q(1, 2*n+1)
    md = (4*n*n + (1+moving)*a*a)/2
    u = -Q(n*n*(3*n*n+4), 8*(n*n+1))
    v = 16*n**3*(-Q(3, 5)+Q(3*n*n, 45*n*n-12*n+1))
    ct = 3/u
    cp = (3+Q(3, 4)+9*md/4+51*n*n-Q(9, 4))/v
    assert abs(ct) <= 1 and abs(cp) <= 1
    return ct, cp


def shells(n, moving):
    """Compute the two S derivative terms grouped by squared filtered frequency."""
    w, _, nl, _, _ = make_solution(n, moving)
    ww = product(w, w)
    buckets = defaultdict(Q)
    by_mode = defaultdict(list)
    for k, a in ww.items():
        by_mode[k.x, k.y].append((k, a))
    for p, a in nl.items():
        for q, b in w.items():
            for r, c in by_mode[-p.x-q.x, -p.y-q.y]:
                pq, sign1 = multiply_terms(p, q)
                key, sign2 = multiply_terms(pq, r)
                coeff = -a*b*c*sign1*sign2
                buckets[p.norm2(), key] += coeff
                buckets[q.norm2(), key] += 3*coeff
    ct, cp = cosines(n, moving)
    multipliers = {(0, 0): Q(1), (1, 0): ct, (0, 1): cp}
    amplitudes = defaultdict(Q)
    for (radius2, term), val in buckets.items():
        if not val:
            continue
        assert not term.imag and not term.root
        assert buckets[radius2, term._replace(theta=-term.theta, psi=-term.psi)] == val
        amplitudes[radius2] += val*multipliers[abs(term.theta), abs(term.psi)]
    amplitudes = {r: a for r, a in sorted(amplitudes.items()) if a}
    assert amplitudes[1] == 3 and sum(amplitudes.values()) == 0
    assert all(r == 1 or r >= (n-4)**2 for r in amplitudes)
    return amplitudes


def interval(amplitudes, k2):
    lo = hi = Q(0)
    for radius2, a in amplitudes.items():
        x, y = exp_minus(Q(radius2, 2)/k2)
        assert x <= y
        lo += a*x if a > 0 else a*y
        hi += a*y if a > 0 else a*x
    return lo, hi


def decimal_box(lower, upper, digits=15):
    scale = 10**digits
    l, h = (lower*scale).__floor__(), (upper*scale).__ceil__()
    return [l, h]


def run(moving):
    values = []
    for n in range(16, 96):
        amplitudes = shells(n, moving)
        lo, hi = interval(amplitudes, n)
        assert lo <= hi
        assert (hi < 0 if n <= 23 else lo > 0)
        assert hi - lo < Q(1, 10**30)
        values.append([n, *decimal_box(lo, hi)])
    a = shells(16, moving)
    bands = []
    for first, last in [(1, 1), (2, 256), (257, 289), (290, 617), (618, max(a))]:
        part = {r: v for r, v in a.items() if first <= r <= last}
        bands.append([first, last, *decimal_box(*interval(part, 16))])
    return {'moving': moving, 'signs_negative_at': [n for n, _, h in values if h < 0],
            'intervals': values, 'n16_shells': {r: str(x) for r, x in a.items()},
            'n16_contributions_by_squared_radius': bands}


if __name__ == '__main__':
    tail = 4*16**3*17*112*96**5*exp_minus(Q(92**2, 192))[1]
    assert tail < Q(1, 20)
    print(json.dumps({'interval_columns': ['n', 'floor(1e15*lower)', 'ceil(1e15*upper)'],
                      'cases': [run(0), run(1)],
                      'uniform_tail_n_ge_96_upper': str(tail)}, indent=2))
