"""Exact-candidate scan of 64 deterministic nonidentically distributed axes.

Run: python -B verification/counterexample_nonidentical.py
The count is numerical, but every candidate is evaluated from explicit input
axes; the margin is reported.  This is an illustration of why the iid theorem
cannot be extended to arbitrary independent-but-nonidentical observations.
"""
from math import sqrt, cos, sin, pi
import json

H = 0.8
TOL = 2e-12


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def points(n):
    # One closed-hemisphere representative for each axis.
    golden_angle = pi * (3-sqrt(5))
    for i in range(n):
        z = (i+0.5)/n
        r = sqrt(1-z*z)
        yield (r*cos(i*golden_angle), r*sin(i*golden_angle), z)


def candidates(axes):
    yield from axes
    for i, a in enumerate(axes):
        for b in axes[i+1:]:
            c = dot(a, b)
            q = 1-c*c
            if q < 1e-15:
                continue
            v = cross(a, b)
            for sign in (-1, 1):
                # u.a=H, u.b=sign*H and |u|=1.
                base = tuple(H*((1-sign*c)*a[k]+(sign-c)*b[k])/q for k in range(3))
                remaining = 1-dot(base, base)
                if remaining < -TOL:
                    continue
                offset = sqrt(max(0.0, remaining)/q)
                for direction in (-1, 1):
                    yield tuple(base[k]+direction*offset*v[k] for k in range(3))


def main():
    axes = list(points(64))
    tested = 0
    maximum = -1
    best = None
    strict_count = 0
    for u in candidates(axes):
        tested += 1
        products = [abs(dot(u, w)) for w in axes]
        count = sum(p >= H-TOL for p in products)
        if count > maximum:
            maximum, best = count, u
            strict_count = sum(p > H+TOL for p in products)
    assert maximum < 19
    print(json.dumps({"axes": len(axes), "threshold": H,
                      "tolerance": TOL, "candidate_count": tested,
                      "maximum_including_tolerance": maximum,
                      "strict_interior_count_at_witness": strict_count,
                      "witness_axis": best,
                      "probability_of_S_at_least_19_under_deterministic_nonidentical_axes": 0}))


if __name__ == "__main__":
    main()
