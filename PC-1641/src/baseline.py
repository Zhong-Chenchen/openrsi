"""Exact replication of Physics Commons #4542 and Bowman's shell identities.

All fields here are even, real trigonometric polynomials on the 2 pi torus.
The key (kx, ky) labels the coefficient of exp(i (kx x + ky y)).
"""
from fractions import Fraction as Q
from itertools import product
import json


def clean(a):
    return {k: v for k, v in a.items() if v}


def conv(a, b):
    c = {}
    for ((x, y), u), ((s, t), v) in product(a.items(), b.items()):
        k = x + s, y + t
        c[k] = c.get(k, 0) + u * v
    return clean(c)


def average(a, b):
    return sum(u * b.get((-x, -y), 0) for (x, y), u in a.items())


def low(a, radius):
    return {k: u for k, u in a.items() if k[0]**2 + k[1]**2 <= radius**2}


def euler(w):
    n = {}
    for ((x, y), u), ((s, t), v) in product(w.items(), repeat=2):
        k = x + s, y + t
        n[k] = n.get(k, 0) + Q(y * s - x * t, x*x + y*y) * u * v
    return clean(n)


def signed_pairs(points):
    return {(a*x, a*y): c for x, y, c in points for a in (-1, 1)}


def derivatives(w, n, radius):
    z, t = low(w, radius), low(n, radius)
    zz, ww, wn = conv(z, z), conv(w, w), conv(w, n)
    www = conv(ww, w)
    return {
        'C': 4 * average(conv(zz, z), t),
        'B': 4 * average(low(ww, radius), low(wn, radius)),
        'S': average(t, www) + 3 * average(z, conv(w, wn)),
    }


def main():
    w = signed_pairs([(1, 0, 1), (1, 1, 1), (2, 0, 1)])
    n = euler(w)
    expected = signed_pairs([(0, 1, Q(1, 2)), (3, 1, Q(1, 2)),
                             (2, 1, Q(-1, 2)), (1, -1, Q(-1, 2))])
    assert n == expected
    rates = derivatives(w, n, 2)
    assert rates['C'] == 12 and rates['B'] == -8
    assert average(n, w) == 0
    assert sum(n.get(k, 0)*u / Q(x*x + y*y) for k, u in w.items() for x, y in [k]) == 0
    full = derivatives(w, n, 8)
    assert set(full.values()) == {0}
    # Bowman (3.10) and (3.13): reconstruct shell export from the high side.
    www, wwn = conv(w, conv(w, w)), conv(w, conv(w, n))
    high = sum(n.get(k, 0)*www.get(k, 0) + 3*w.get(k, 0)*wwn.get(k, 0)
               for k in set(w) | set(n) if k[0]**2 + k[1]**2 > 4)
    assert high == -rates['S']
    print(json.dumps({
        'N': {str(k): str(n[k]) for k in sorted(n)},
        'K': 2,
        'd_dt': {k: str(v) for k, v in rates.items()},
        'export': {k: str(-v) for k, v in rates.items()},
        'Bowman_high_side': str(high),
        'unfiltered_d_dt': {k: str(v) for k, v in full.items()},
        'challenge_max_abs_error': '0',
    }, indent=2))


if __name__ == '__main__':
    main()
