#!/usr/bin/env python3
"""Independent numerical replay of the b=0 geometric threshold constants."""
from __future__ import annotations

import math
import random
from fractions import Fraction


def angular_residual(weight: float, bound: float, y: float) -> float:
    return weight * bound - 2.0 * (3.0 - 4.0 * y) ** 2 * (1.0 + (weight - 1.0) * y)


def threshold(weight: Fraction, bound: Fraction) -> Fraction:
    scale = (1 + weight) / 4
    return 1 / (scale * (bound - 1))


def main() -> None:
    cases = {
        "optimized_shared_edge": (Fraction(11, 2), Fraction(85750, 24057)),
        "candidate_weight_6": (Fraction(6), Fraction(6859, 2025)),
    }
    random.seed(1335)
    for name, (w, B) in cases.items():
        residuals = [angular_residual(float(w), float(B), random.random()) for _ in range(200000)]
        tau2 = threshold(w, B)
        print(name)
        print(f"weight={w} B={B}")
        print(f"threshold_squared={tau2} threshold={math.sqrt(float(tau2)):.15f}")
        print(f"sampled_residual_min={min(residuals):.3e}")
        assert min(residuals) >= -1e-12

    tau2 = threshold(Fraction(11, 2), Fraction(85750, 24057))
    a = 0.48
    L = 13.0 / 8.0
    q = (1.0 - (1.0 / float(tau2)) * a * a) / (1.0 + L * a * a)
    print(f"q_at_a_0.48={q:.12f}")
    assert q > 0
    print("all independent threshold checks passed")


if __name__ == "__main__":
    main()
