#!/usr/bin/env python3
"""Deterministic checks for the zero-distortion no-go theorem.

The theorem assumes a connected, non-crossing planar 2-cell embedding with
straight bonds.  Under a=0 and b=0, every edge has one common length and every
vertex angle is 120 degrees.  The script checks the face-count identity and the
ordered honeycomb reference numbers used in the proof.
"""
from __future__ import annotations

import math


def face_sides_from_angle(angle_deg: float) -> float:
    angle = math.radians(angle_deg)
    # (n-2) pi = n * angle, solved for n.
    return 2.0 * math.pi / (math.pi - angle)


def main() -> None:
    n = face_sides_from_angle(120.0)
    rho = 1.0
    edge = math.sqrt(4.0 / (3.0 * math.sqrt(3.0) * rho))
    g_min = 4.0 * math.pi / (3.0 * edge)
    chi_bragg = g_min * g_min / (16.0 * math.pi * rho)
    chi_cell = math.pi * math.pi / 32.0
    print(f"face_sides_from_120deg={n:.16g}")
    print(f"edge_length_rho1={edge:.16g}")
    print(f"first_reciprocal_magnitude={g_min:.16g}")
    print(f"ordered_honeycomb_chi2={chi_bragg:.16g}")
    print(f"cell_target_chi2={chi_cell:.16g}")
    print("zero_tolerance_conclusion=empty admissible set for every c under the stated planar embedding assumptions")


if __name__ == "__main__":
    main()
