#!/usr/bin/env python3
"""Lightweight analytical baseline for PC-1335.

This script only uses quantities stated on the problem page.  It does not
claim to reproduce the unpublished/source optimization coordinates.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Baseline:
    rho: float = 1.0
    disk_radius: float = 0.24
    wall_width: float = 0.08


def chi_from_k(k: float, rho: float = 1.0) -> float:
    return k * k / (16.0 * math.pi * rho)


def k_from_chi(chi: float, rho: float = 1.0) -> float:
    return math.sqrt(16.0 * math.pi * rho * chi)


def honeycomb_reference(rho: float = 1.0) -> dict[str, float]:
    # Honeycomb primitive cell has two vertices and area 3*sqrt(3)*ell^2/2.
    ell = math.sqrt(4.0 / (3.0 * math.sqrt(3.0) * rho))
    primitive_area = 3.0 * math.sqrt(3.0) * ell * ell / 2.0
    vertex_density = 2.0 / primitive_area
    mean_cell_area = 2.0 / rho
    cell_diameter = 2.0 * math.sqrt(2.0 / (math.pi * rho))
    first_bragg = 4.0 * math.pi / (3.0 * ell)
    return {
        "bond_length": ell,
        "primitive_area": primitive_area,
        "vertex_density_check": vertex_density,
        "mean_cell_area": mean_cell_area,
        "equivalent_circle_diameter": cell_diameter,
        "first_honeycomb_bragg_k": first_bragg,
        "first_bragg_chi2": chi_from_k(first_bragg, rho),
        "bond_cv": 0.0,
        "bond_angle_rms_deg": 0.0,
        "small_cell_fraction": 0.0,
    }


def main() -> None:
    b = Baseline()
    chi_source = 0.24
    chi_cell = math.pi * math.pi / 32.0
    h = honeycomb_reference(b.rho)
    print(f"rho={b.rho:.16g}")
    print(f"disk_radius={b.disk_radius:.16g}")
    print(f"wall_width={b.wall_width:.16g}")
    print(f"source_reported_chi2={chi_source:.16g}")
    print(f"source_reported_K={k_from_chi(chi_source, b.rho):.16g}")
    print(f"source_reported_wavelength={2*math.pi/k_from_chi(chi_source, b.rho):.16g}")
    print(f"cell_target_chi2=pi^2/32={chi_cell:.16g}")
    print(f"cell_target_K={k_from_chi(chi_cell, b.rho):.16g}")
    print(f"cell_target_wavelength={2*math.pi/k_from_chi(chi_cell, b.rho):.16g}")
    for key, value in h.items():
        print(f"honeycomb_{key}={value:.16g}")


if __name__ == "__main__":
    main()
