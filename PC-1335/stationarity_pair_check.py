#!/usr/bin/env python3
"""Small deterministic checks for the stationary g6 obstruction.

The first part checks the rational endpoint constants used in geometry.md.
The second part groups a finite marked point set by exact radial shells and
verifies that the diagonal plus the real ordered-pair shell sums equal
|sum psi|^2.  This is an algebra check, not a stationarity simulation.
"""

from __future__ import annotations

import cmath
import math
from fractions import Fraction


def check_constants() -> None:
    weight = Fraction(11, 2)
    bound = Fraction(85750, 24057)
    scale = (1 + weight) / 4
    threshold_sq = 1 / (scale * (bound - 1))
    assert scale == Fraction(13, 8)
    assert threshold_sq == Fraction(192456, 802009)

    q_numerator = 1 - scale * (bound - 1) * threshold_sq
    assert q_numerator == 0
    print(f"L={scale}")
    print(f"threshold_squared={threshold_sq}")
    print(f"threshold={math.sqrt(float(threshold_sq)):.15f}")
    print(f"q_endpoint={q_numerator / (1 + scale * threshold_sq)}")


def check_radial_shell_expansion() -> None:
    # Integer coordinates make squared radial distances exact shell labels.
    points = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0)]
    marks = [
        cmath.exp(0.37j),
        cmath.exp(1.11j),
        cmath.exp(2.03j),
        cmath.exp(3.07j),
        cmath.exp(4.19j),
    ]
    total = sum(marks)
    direct = abs(total) ** 2

    shells: dict[int, list[float]] = {}
    for i, (x_i, y_i) in enumerate(points):
        for j, (x_j, y_j) in enumerate(points):
            if i == j:
                continue
            d2 = (x_j - x_i) ** 2 + (y_j - y_i) ** 2
            value = (marks[i] * marks[j].conjugate()).real
            shells.setdefault(d2, []).append(value)

    shell_sum = sum(sum(values) for values in shells.values())
    reconstructed = len(points) + shell_sum
    error = abs(direct - reconstructed)

    print(f"shell_squared_radii={sorted(shells)}")
    print(f"shell_pair_counts={[len(shells[key]) for key in sorted(shells)]}")
    print(f"direct_abs_sum_squared={direct:.15f}")
    print(f"diagonal_plus_real_shells={reconstructed:.15f}")
    print(f"shell_expansion_error={error:.3e}")
    assert error < 1e-12
    assert len(shells) >= 3


def check_second_moment_cover_bound() -> None:
    # If m unit squares cover a window and E[N_i^2] <= C2, then
    # E[(sum_i N_i)^2] <= m sum_i E[N_i^2] <= C2 m^2.
    m = 37
    c2 = Fraction(11, 3)
    upper_bound = m * m * c2
    print(f"cover_boxes={m}")
    print(f"unit_box_second_moment_bound={c2}")
    print(f"window_count_second_moment_bound={upper_bound}")
    assert upper_bound == Fraction(11 * m * m, 3)


def main() -> None:
    check_constants()
    check_radial_shell_expansion()
    check_second_moment_cover_bound()
    print("stationarity pair checks passed")


if __name__ == "__main__":
    main()
