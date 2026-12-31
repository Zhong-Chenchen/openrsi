#!/usr/bin/env python3
"""Recompute the local identities of geometry.md with exact SymPy arithmetic."""

import sympy as sp


def check_equal(left, right):
    difference = sp.factor(left - right)
    if difference != 0:
        raise AssertionError(difference)


def verify_polygon():
    p, q, r, t, mu, sx, sy = sp.symbols("p q r t mu sx sy", real=True)
    root3 = sp.sqrt(3)
    origin = sp.zeros(2, 1)
    sides = [(p, q, r)[j % 3] + (-1) ** j * t for j in range(6)]
    tangent = [sp.Matrix([sp.cos(j * sp.pi / 3), sp.sin(j * sp.pi / 3)]) for j in range(6)]
    normal = [sp.Matrix([-u[1], u[0]]) for u in tangent]
    vertices = [origin]
    for length, direction in zip(sides, tangent):
        vertices.append(vertices[-1] + length * direction)
    for coordinate in vertices[-1] - vertices[0]:
        check_equal(coordinate, 0)
    vertex_mean = sum(vertices[:-1], origin) / 6
    vertices = [z - vertex_mean for z in vertices]
    pairs = list(zip(vertices, vertices[1:]))
    areas = [sp.det(sp.Matrix.hstack(a, b)) / 2 for a, b in pairs]
    area = sp.factor(sum(areas))
    moment = sum(((a + b) * weight / 3 for (a, b), weight in zip(pairs, areas)), origin)
    centroid = (moment / area).applyfunc(sp.factor)
    total = p * q + p * r + q * r
    denominator = total - t**2
    check_equal(area, root3 * denominator / 2)
    check_equal(centroid[0], p * t * (q - r) / (2 * denominator))
    check_equal(centroid[1], root3 * t * (p * q + p * r - 2 * q * r) / (6 * denominator))
    norm_sq = t**2 * (total**2 - 3 * p * q * r * (p + q + r)) / (3 * denominator**2)
    check_equal(centroid.dot(centroid), norm_sq)
    x, y, z = p * q, p * r, q * r
    remainder = sum((u - t**2) * v for u, v in ((x, y), (y, z), (z, x)))
    check_equal(denominator**2 - (total**2 - 3 * p * q * r * (p + q + r)),
                3 * remainder + t**2 * total + t**4)
    print("area =", area)
    print("area centroid relative to vertex mean =", tuple(centroid))
    print("centroid norm bound certified by nonnegative remainder")

    midpoints = [(a + b) / 2 for a, b in pairs]
    shift = sp.Matrix([sx, sy])
    h = [(shift - mid).dot(n) for mid, n in zip(midpoints, normal)]
    x = [(shift - mid).dot(u) for mid, u in zip(midpoints, tangent)]
    mean = (p + q + r) / 3
    variance = sum((v - mean)**2 for v in (p, q, r)) / 3
    check_equal(sum((v - mu)**2 for v in sides) / 6, (mean - mu)**2 + variance + t**2)
    check_equal(h[0], root3 * (q + r - 2 * t / 3) / 4 + sy)
    check_equal(x[0], (q - r) / 4 + sx)
    check_equal(sum(h) / 6, root3 * mean / 2)
    check_equal(sum(v**2 for v in h) / 6,
                3 * mean**2 / 4 + 3 * variance / 16 + t**2 / 12 + shift.dot(shift) / 2)
    check_equal(sum(v**2 for v in x) / 6, 3 * variance / 16 + shift.dot(shift) / 2)
    print("edge RMS, side-zero components, mean normal and both component energies verified")


def verify_angular_bound():
    w, y = sp.symbols("w y", real=True)
    check_equal(3 * (1 + w) / 16 - (sp.Rational(1, 12) + (1 + w) / 6), (w - 3) / 48)
    for weight, bound, factorization in [
        (sp.Rational(11, 2), sp.Rational(85750, 24057), (29 - 27 * y) * (108 * y - 11)**2 / 2187),
        (sp.Integer(6), sp.Rational(6859, 2025), 2 * (16 - 15 * y) * (60 * y - 7)**2 / 675),
    ]:
        residual = weight * bound - 2 * (3 - 4 * y)**2 * (1 + (weight - 1) * y)
        check_equal(residual, factorization)
        scale = (1 + weight) / 4
        assert weight >= 3 and scale * bound < 6
        threshold_sq = 1 / (scale * (bound - 1))
        print(f"weight {weight}, angular residual = {sp.factor(residual)}")
        print(f"CV threshold = sqrt({threshold_sq}) = {sp.sqrt(threshold_sq).evalf(15)}")


def verify_delaunay_bound():
    d = sp.Rational(1, 6)
    h = sp.sqrt(3) / 2
    disk_radius = h * (1 + sp.sqrt(2) * d)
    patch_radius = sp.sqrt(7) * (1 - d) / 2
    flank_radius = 3 * (1 - d) / 4 + sp.Rational(3, 4) - h * d
    assert disk_radius < patch_radius and disk_radius < flank_radius
    cost_per_face = 4 / d**2
    missing_fraction_cost = 4 * cost_per_face
    loss = 6 + 4 * missing_fraction_cost
    assert loss == 2310
    print("disk upper radius, patch and flank lower radii =",
          *(v.evalf(15) for v in (disk_radius, patch_radius, flank_radius)))
    print(f"Delaunay CV threshold = 1/sqrt({loss}) = {(1 / sp.sqrt(loss)).evalf(15)}")
    inradius = sp.sqrt(3) * sp.sqrt(4 / (3 * sp.sqrt(3))) / 3
    assert inradius > sp.Rational(24, 100)
    print("large alternating face inradius lower bound =", inradius.evalf(15))


if __name__ == "__main__":
    print("SymPy", sp.__version__)
    verify_polygon()
    verify_angular_bound()
    verify_delaunay_bound()
    print("All exact identities and constant comparisons passed.")
