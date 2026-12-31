#!/usr/bin/env python3
"""Independent exact and numerical audit of the equality endpoint.

The checks mirror only the endpoint part of
research/verification/PC-1335/geometry.md. They use exact rational arithmetic
for the threshold, angular equality roots, and six-side counting, then a finite
global-rotation ensemble for phase invariance.
"""

from __future__ import annotations

import cmath
import math
from fractions import Fraction


def angular_residual(weight: Fraction, bound: Fraction, y: Fraction) -> Fraction:
    return weight * bound - 2 * (3 - 4 * y) ** 2 * (1 + (weight - 1) * y)


def endpoint_constants() -> None:
    weight = Fraction(11, 2)
    bound = Fraction(85750, 24057)
    scale = (1 + weight) / 4
    threshold_sq = 1 / (scale * (bound - 1))

    assert scale == Fraction(13, 8)
    assert threshold_sq == Fraction(192456, 802009)
    q_numerator = 1 - scale * (bound - 1) * threshold_sq
    q_denominator = 1 + scale * threshold_sq
    assert q_numerator == 0
    assert q_numerator / q_denominator == 0

    print(f"scale_L={scale}")
    print(f"threshold_squared={threshold_sq}")
    print(f"threshold={math.sqrt(float(threshold_sq)):.15f}")
    print(f"q_at_threshold={q_numerator / q_denominator}")


def equality_roots_and_face_ratio() -> None:
    weight = Fraction(11, 2)
    bound = Fraction(85750, 24057)
    y_star = Fraction(11, 108)

    residual_at_zero = angular_residual(weight, bound, Fraction(0))
    residual_at_star = angular_residual(weight, bound, y_star)
    assert residual_at_zero > 0
    assert residual_at_star == 0

    # The displayed factorization is nonnegative on [0, 1]. Its only zero
    # there is y=11/108 because the other root 29/27 lies outside the interval.
    for y in (Fraction(0), y_star, Fraction(1)):
        factorized = (29 - 27 * y) * (108 * y - 11) ** 2 / 2187
        assert angular_residual(weight, bound, y) == factorized
    assert Fraction(29, 27) > 1

    cos6_at_star = 1 - 2 * y_star * (3 - 4 * y_star) ** 2
    assert cos6_at_star == Fraction(-7267, 19683)

    # Cauchy equality gives Q=kH. With y=X^2/(H^2+X^2),
    # H=k(1-y)/(1+(w-1)y).
    h_ratio_at_star = (1 - y_star) / (1 + (weight - 1) * y_star)
    assert h_ratio_at_star == Fraction(194, 315)

    # If p0 is the fraction of six directions with y=0, zero mean of cos(6 theta)
    # requires p0 + (1-p0) cos6 = 0. A face has p0=n0/6.
    required_p0 = -cos6_at_star / (1 - cos6_at_star)
    assert required_p0 == Fraction(7267, 26950)
    zero_face_counts = []
    face_means = {}
    for n0 in range(7):
        p0 = Fraction(n0, 6)
        mean_cos = p0 + (1 - p0) * cos6_at_star
        face_means[n0] = mean_cos
        if mean_cos == 0:
            zero_face_counts.append(n0)
    assert not zero_face_counts
    assert required_p0 not in {Fraction(n, 6) for n in range(7)}

    print(f"angular_residual_y0={residual_at_zero}")
    print(f"angular_residual_y11_over_108={residual_at_star}")
    print(f"cos6_y11_over_108={cos6_at_star}")
    print(f"cauchy_H_ratio_y11_over_108={h_ratio_at_star}")
    print(f"required_y0_proportion={required_p0}")
    print(f"required_six_site_count={required_p0 * 6}")
    print(f"six_site_zero_mean_counts={zero_face_counts}")
    print(f"six_site_face_means={face_means}")


def ordinary_face_counting() -> None:
    # A finite counting analogue makes the incidence identity explicit. Each
    # edge belongs to two faces. Every six-sided face contributes six sides.
    edge_lengths = (1, 2, 3, 4, 5, 6)
    edge_count = len(edge_lengths)
    face_count = 2 * edge_count // 6
    assert face_count == 2
    assert 6 * face_count == 2 * edge_count

    edge_average = Fraction(sum(edge_lengths), edge_count)
    face_side_average = Fraction(2 * sum(edge_lengths), 6 * face_count)
    ordered_pair_average = Fraction(2 * sum(edge_lengths), 2 * edge_count)
    assert face_side_average == edge_average
    assert ordered_pair_average == edge_average

    # The same relation holds for every integrable edge mark, since the two
    # face-side incidences of each edge carry the same mark.
    edge_marks = tuple(length * length for length in edge_lengths)
    assert Fraction(2 * sum(edge_marks), 6 * face_count) == Fraction(
        sum(edge_marks), edge_count
    )

    print(f"face_to_edge_intensity_ratio={Fraction(face_count, edge_count)}")
    print(f"six_face_sides={6 * face_count}, two_edge_sides={2 * edge_count}")
    print(f"edge_mark_average={edge_average}")
    print(f"face_side_mark_average={face_side_average}")
    print(f"ordered_pair_mark_average={ordered_pair_average}")
    print("ordinary_face_counting_identity=passed")


def random_global_rotation() -> None:
    # A uniform discrete set of phases e^(6 i phi) has zero first moment.
    # The projected mark and pair products retain their values because U and
    # every sixth-order mark rotate together.
    sample_count = 12
    phase0 = 0.37
    mark0 = 0.91
    mark1 = -0.44
    u0 = cmath.exp(1j * phase0)
    psi0 = 0.73 * cmath.exp(1j * mark0)
    psi1 = 0.58 * cmath.exp(1j * mark1)

    phases = [cmath.exp(2j * math.pi * k / sample_count) for k in range(sample_count)]
    rotations = [u0 * phase for phase in phases]
    marks = [psi0 * phase for phase in phases]
    raw_mean = sum(marks) / sample_count
    projected_mean = sum(mark * u.conjugate() for mark, u in zip(marks, rotations)) / sample_count
    expected_projected = psi0 * u0.conjugate()
    pair_products = [
        (psi0 * phase) * (psi1 * phase).conjugate() for phase in phases
    ]
    expected_pair = psi0 * psi1.conjugate()

    assert abs(raw_mean) < 1e-14
    assert abs(projected_mean - expected_projected) < 1e-14
    assert max(abs(value - expected_pair) for value in pair_products) < 1e-14

    print(f"raw_mark_mean_abs={abs(raw_mean):.3e}")
    print(f"projected_mean={projected_mean.real:.12f}{projected_mean.imag:+.12f}j")
    print(f"projected_expected={expected_projected.real:.12f}{expected_projected.imag:+.12f}j")
    print(f"pair_product_spread={max(abs(value - expected_pair) for value in pair_products):.3e}")
    print("global_rotation_invariance=passed")


def assigned_point_sign_caveat() -> None:
    # Distinct arbitrary assigned points need not lie on their respective
    # cell sides. With opposite inward normals n_F=(0,1), n_G=(0,-1), the
    # distinct points C_F=(0,-1), C_G=(0,2) give h_F=-1, h_G=-2, H=-3.
    # Thus distinctness alone does not imply H>0. At equality, however,
    # Cauchy-Schwarz gives H=kQ with k=E[H]/E[Q]>0 and Q>0, which repairs the
    # endpoint step for the assigned-point extension.
    h_f = Fraction(-1)
    h_g = Fraction(-2)
    h_sum = h_f + h_g
    assert h_sum == -3
    assert h_sum < 0
    print(f"distinct_assigned_point_example_H={h_sum}")
    print("assigned_point_H_sign_requires_cauchy_repair=passed")


def main() -> None:
    endpoint_constants()
    equality_roots_and_face_ratio()
    ordinary_face_counting()
    random_global_rotation()
    assigned_point_sign_caveat()
    print("endpoint equality audit passed")


if __name__ == "__main__":
    main()
