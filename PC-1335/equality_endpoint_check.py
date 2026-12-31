#!/usr/bin/env python3
"""Exact arithmetic check for strict positivity at the optimized endpoint."""
from fractions import Fraction


def main() -> None:
    y = Fraction(11, 108)
    # cos(6 theta) after substituting sin^2(theta)=11/108.
    cos6 = 1 - 2 * y * (3 - 4 * y) ** 2
    assert cos6 == Fraction(-7267, 19683)
    # Proportion of y=0 values required for zero mean of cos(6 theta).
    proportion_y0 = -cos6 / (1 - cos6)
    assert proportion_y0 == Fraction(7267, 26950)
    print(f"cos6_at_y_11_over_108={cos6}")
    print(f"required_y0_proportion={proportion_y0}")
    print(f"six-site_multiple={proportion_y0 * 6}")
    assert (proportion_y0 * 6).denominator != 1
    assert all(proportion_y0 != Fraction(k, 6) for k in range(7))
    print("endpoint equality contradiction passed")


if __name__ == "__main__":
    main()
