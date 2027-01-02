"""Exact relative-orientation calibration for these eight full-sky maps."""
import argparse
from itertools import combinations, product
from math import acos, cos, pi, sin, tan
from pathlib import Path

import healpy as hp
import numpy as np
from scipy.integrate import quad

from analysis import FILES, NAMES, axis_vectors, mvs, sqo


def geometry(alm):
    axis2, axis3 = axis_vectors(alm)
    area2 = np.cross(*mvs(alm, 2))
    length = np.linalg.norm(area2)
    n = area2 / length
    # Cross-check the sky convention used for roots vs. angular momentum.
    assert abs(n @ axis2) > 1 - 1e-11
    normals = np.array([np.cross(x, y) for x, y in combinations(mvs(alm, 3), 2)])
    signs = np.array([(1, s, t) for s, t in product((-1, 1), repeat=2)])
    vectors = length * (signs @ normals) / 3
    order = np.argsort(-np.linalg.norm(vectors, axis=1))
    return n, axis3, vectors[order], length * normals / 3


def angle(dot):
    return acos(min(1., max(-1., dot)))


def intersection(radius, separation):
    """Area shared by two spherical caps of equal radius on a unit sphere."""
    if separation >= 2 * radius:
        return 0.
    if separation < 1e-12:
        return 2 * pi * (1 - cos(radius))
    alpha = angle(tan(separation / 2) / tan(radius))
    gamma = angle((cos(separation) - cos(radius)**2) / sin(radius)**2)
    return 2*pi - 2*gamma - 4*alpha*cos(radius)


def integrated_area(radius, separation):
    """Independently integrate the available azimuth at each polar angle."""
    if separation == 0:
        return 2 * pi * (1 - cos(radius))
    def integrand(theta):
        half = angle((cos(radius) - cos(theta)*cos(separation))
                     / (sin(theta)*sin(separation)))
        return 2 * half * sin(theta)
    splits = [abs(radius - separation)] if 0 < separation < 2*radius else []
    return quad(integrand, 0, radius, epsabs=1e-12, points=splits)[0]


def evaluate(alm):
    n, axis, vectors, _ = geometry(alm)
    lengths = np.linalg.norm(vectors, axis=1)
    score = max(abs(vectors @ n))
    assert abs(score - sqo(alm)) < 1e-12
    assert score > lengths[1]
    shape_p = 1 - score / lengths[0]
    axis_p = 1 - abs(n @ axis)
    u = min(shape_p, axis_p)
    d = angle(abs(axis @ vectors[0]) / lengths[0])
    r = angle(1 - u)
    assert 2*r < pi/2 and u < 1 - lengths[1]/lengths[0]
    overlap = intersection(r, d)
    assert abs(overlap - integrated_area(r, d)) < 2e-10
    joint = 2*u - overlap/(2*pi)
    assert u - 1e-12 <= joint <= 2*u + 1e-12
    return score, lengths[0], lengths[1], axis_p, shape_p, d, joint


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, required=True)
    args = parser.parse_args()
    print('Fixed-shape orientation test and exact two-statistic union (full sky)')
    print('map SQO longest second axis_p% SQO_shape_p% separation_of_cap_centres_deg union_p%')
    rng = np.random.default_rng(54321)
    directions = rng.normal(size=(1000000, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    checks = []
    for name, filename in zip(NAMES, FILES):
        sky = hp.read_map(args.data/'CMBanom/data/real'/filename, dtype=np.float64)
        alm = hp.map2alm(sky, lmax=3, iter=3)
        score, longest, second, pa, ps, d, joint = evaluate(alm)
        print(f'{name:9s} {score:.9f} {longest:.9f} {second:.9f} '
              f'{100*pa:.6f} {100*ps:.6f} {np.degrees(d):.6f} {100*joint:.6f}')
        _, axis, _, area_vectors = geometry(alm)
        # Uniform relative quadrupole normal, with octopole shape held fixed.
        simulated_sqo = np.abs(directions @ area_vectors.T).sum(axis=1)
        simulated_axis = np.abs(directions @ axis)
        u = min(pa, ps)
        observed = [np.mean(simulated_sqo >= score),
                    np.mean(simulated_axis >= 1 - pa),
                    np.mean((simulated_sqo >= longest * (1 - u)) |
                            (simulated_axis >= 1 - u))]
        expected = [ps, pa, joint]
        for measured, exact in zip(observed, expected):
            assert abs(measured - exact) < 6 * np.sqrt(exact * (1 - exact) / len(directions)) + 3 / len(directions)
        checks.append((name, observed, expected))
    print('All 8 single-cap conditions, axis identifications and independent integrals passed.')
    print('Independent uniform-sphere check: 1000000 directions, seed 54321')
    print('map SQO_measured/exact% axis_measured/exact% union_measured/exact%')
    for name, observed, expected in checks:
        pairs = ' '.join(f'{100 * a:.5f}/{100 * b:.5f}' for a, b in zip(observed, expected))
        print(f'{name:9s} {pairs}')


if __name__ == '__main__':
    main()
