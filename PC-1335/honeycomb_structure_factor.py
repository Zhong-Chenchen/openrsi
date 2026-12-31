#!/usr/bin/env python3
"""Finite periodic honeycomb structure-factor sanity check.

The check is an ordered reference only.  It tests the lattice sum, not the
two-phase wall/disk form factor and not the disordered optimization.
"""
from __future__ import annotations

import math
import numpy as np


def main() -> None:
    rho = 1.0
    ell = math.sqrt(4.0 / (3.0 * math.sqrt(3.0) * rho))
    a1 = np.array([math.sqrt(3.0) * ell, 0.0])
    a2 = np.array([math.sqrt(3.0) * ell / 2.0, 1.5 * ell])
    basis = [np.array([0.0, 0.0]), np.array([0.0, ell])]
    b1 = np.array([2.0 * math.pi / (math.sqrt(3.0) * ell), -2.0 * math.pi / (3.0 * ell)])
    b2 = np.array([0.0, 4.0 * math.pi / (3.0 * ell)])
    n1 = n2 = 16
    points = np.array([i * a1 + j * a2 + q for i in range(n1) for j in range(n2) for q in basis])
    n_points = len(points)
    k_cut = math.sqrt(16.0 * math.pi * 0.24)
    low = []
    for m in range(-n1 + 1, n1):
        for n in range(-n2 + 1, n2):
            if m == 0 and n == 0:
                continue
            k = (m / n1) * b1 + (n / n2) * b2
            kmag = float(np.linalg.norm(k))
            if kmag < k_cut:
                amp = np.sum(np.exp(-1j * (points @ k)))
                low.append((kmag, abs(amp) ** 2 / n_points))
    first_amp = np.sum(np.exp(-1j * (points @ b1)))
    print(f"N_vertices={n_points}")
    print(f"K_cut_chi024={k_cut:.16g}")
    print(f"low_k_grid_count={len(low)}")
    print(f"low_k_max_S={max(v for _, v in low):.3e}")
    print(f"first_bragg_k={np.linalg.norm(b1):.16g}")
    print(f"first_bragg_S={abs(first_amp) ** 2 / n_points:.16g}")


if __name__ == "__main__":
    main()
