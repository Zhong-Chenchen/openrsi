#!/usr/bin/env python3
"""Audits for the proposed Poisson--Voronoi/random-grain construction.

The script keeps the infinite-volume claims separate from finite diagnostics.
It checks exact formulas for a Boolean Poisson union, the Bragg weight of an
i.i.d.-jittered triangular lattice, and a deterministic mismatch between
Voronoi face adjacency and a Delaunay graph recomputed on polygon centroids.
It also replays a few finite Poisson--Voronoi samples from bpositive_explore.py.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np
from scipy.spatial import Delaunay, Voronoi
from scipy.special import j0


ROOT = Path(__file__).resolve().parent


def disk_overlap(radius: float, distance: float) -> float:
    """Area of the overlap of two equal disks."""
    if distance >= 2.0 * radius:
        return 0.0
    if distance <= 0.0:
        return math.pi * radius * radius
    q = distance / (2.0 * radius)
    return 2.0 * radius * radius * math.acos(q) - 0.5 * distance * math.sqrt(4.0 * radius * radius - distance * distance)


def boolean_disk_covariance(radius: float, intensity: float, distance: float) -> float:
    """Covariance of the covered indicator in a Boolean Poisson disk model.

    For a Poisson process of disk centers,
      Cov(I(0), I(r)) = exp(-2 lambda |B|) (exp(lambda |B cap (B+r)|)-1).
    """
    area = math.pi * radius * radius
    overlap = disk_overlap(radius, distance)
    return math.exp(-2.0 * intensity * area) * math.expm1(intensity * overlap)


def boolean_disk_spectrum(radius: float, intensity: float, wave_number: float) -> float:
    """Radial Fourier transform of the Boolean disk covariance."""
    # The integral is only a numerical check.  The no-gap conclusion in the
    # audit follows analytically from compact support and real analyticity.
    grid = np.linspace(0.0, 2.0 * radius, 20001)
    values = np.array([boolean_disk_covariance(radius, intensity, float(r)) for r in grid])
    integrand = values * j0(wave_number * grid) * grid
    return float(2.0 * math.pi * np.trapezoid(integrand, grid))


def triangular_jitter_bragg(spacing: float, sigma: float, displacement_bound: float) -> dict[str, float]:
    """Return exact/rigorous first-reciprocal Bragg weights for jitter.

    For independent Gaussian displacements, phi(G)=exp(-sigma^2 |G|^2/2).
    For any displacement supported in a disk of radius d,
    |phi(G)| >= 1-|G|d.  The latter is a deterministic lower bound.
    """
    g1 = 4.0 * math.pi / (math.sqrt(3.0) * spacing)
    gaussian_phi = math.exp(-0.5 * sigma * sigma * g1 * g1)
    support_lower = max(0.0, 1.0 - g1 * displacement_bound)
    return {
        "spacing": spacing,
        "first_reciprocal_magnitude": g1,
        "gaussian_sigma": sigma,
        "gaussian_characteristic_modulus": gaussian_phi,
        "bounded_jitter_radius": displacement_bound,
        "bounded_jitter_characteristic_lower_bound": support_lower,
        "gaussian_bragg_weight_relative_to_undisturbed": gaussian_phi**2,
        "bounded_jitter_bragg_weight_lower_bound": support_lower**2,
    }


def triangular_local_perimeter_check() -> dict[str, float]:
    """Numerically check the quadratic local Voronoi-edge variation.

    This is a geometry sanity check for the conditional-variance lemma in the
    audit. It is not used as an infinite-volume proof. The regular triangular
    grid is truncated far from the tested site, and the total Voronoi-ridge
    length in a fixed interior window is compared after moving one generator.
    """
    from scipy.spatial import Voronoi

    def lattice(radius: int = 8) -> np.ndarray:
        points = []
        for i in range(-radius, radius + 1):
            for j in range(-radius, radius + 1):
                points.append((i + 0.5 * j, math.sqrt(3.0) * j / 2.0))
        return np.asarray(points, dtype=float)

    def total_ridge_length(delta: float) -> float:
        points = lattice()
        center = int(np.argmin(np.sum(points * points, axis=1)))
        points[center] += np.asarray([delta, 0.0])
        voronoi = Voronoi(points)
        total = 0.0
        for ridge, _ in zip(voronoi.ridge_vertices, voronoi.ridge_points):
            if len(ridge) != 2 or min(ridge) < 0:
                continue
            segment = voronoi.vertices[np.asarray(ridge, dtype=int)]
            midpoint = segment.mean(axis=0)
            if np.linalg.norm(midpoint) < 2.5:
                total += float(np.linalg.norm(segment[1] - segment[0]))
        return total

    base = total_ridge_length(0.0)
    delta = 1.0e-2
    moved = total_ridge_length(delta)
    quadratic_coefficient = (moved - base) / (delta * delta)
    return {
        "delta": delta,
        "base_local_ridge_length": base,
        "moved_local_ridge_length": moved,
        "quadratic_coefficient": quadratic_coefficient,
        "warning": "finite local geometry check only, not an infinite-volume theorem",
    }


def _polygon_area_centroid(vertices: np.ndarray, region: Iterable[int]) -> np.ndarray:
    ids = np.asarray(list(region), dtype=int)
    polygon = vertices[ids]
    return polygon.mean(axis=0)


def centroid_delaunay_mismatch(seed: int = 20261230, length: float = 24.0, margin: float = 4.0) -> dict[str, object]:
    """Find a reproducible face-adjacency/centroid-Delaunay mismatch."""
    rng = np.random.default_rng(seed)
    points = rng.uniform(0.0, length, size=(int(round(length * length)), 2))
    vor = Voronoi(points)

    selected: list[int] = []
    centroids: list[np.ndarray] = []
    for point, region_id in enumerate(vor.point_region):
        region = vor.regions[region_id]
        if not region or -1 in region:
            continue
        polygon = vor.vertices[region]
        if not np.all((polygon >= margin) & (polygon <= length - margin)):
            continue
        if not (margin <= points[point, 0] <= length - margin and margin <= points[point, 1] <= length - margin):
            continue
        selected.append(point)
        centroids.append(_polygon_area_centroid(vor.vertices, region))

    index = {point: i for i, point in enumerate(selected)}
    face_edges: set[tuple[int, int]] = set()
    for first, second in vor.ridge_points:
        if first in index and second in index:
            u, v = sorted((index[first], index[second]))
            face_edges.add((u, v))

    center_array = np.asarray(centroids)
    triangulation = Delaunay(center_array)
    center_edges: set[tuple[int, int]] = set()
    for simplex in triangulation.simplices:
        for i in range(3):
            u, v = sorted((int(simplex[i]), int(simplex[(i + 1) % 3])))
            center_edges.add((u, v))

    missing = sorted(face_edges - center_edges)
    extra = sorted(center_edges - face_edges)
    return {
        "seed": seed,
        "selected_cells": len(selected),
        "face_adjacency_edges": len(face_edges),
        "centroid_delaunay_edges": len(center_edges),
        "face_edges_missing_after_centroid_delaunay": len(missing),
        "centroid_delaunay_extra_edges": len(extra),
        "example_missing_edge": missing[0] if missing else None,
        "example_extra_edge": extra[0] if extra else None,
        "conclusion": (
            "A centroid-based Delaunay graph is not the Voronoi face adjacency on this sample."
            if missing or extra
            else "No mismatch found for this seed; this is not evidence of equality."
        ),
    }


def poisson_voronoi_samples() -> list[dict[str, object]]:
    # Import the existing finite diagnostic without copying its implementation.
    import sys

    sys.path.insert(0, str(ROOT))
    import bpositive_explore  # type: ignore

    return [
        bpositive_explore.poisson_voronoi_sample(length=40.0, margin=7.0, seed=20261230),
        bpositive_explore.poisson_voronoi_sample(length=40.0, margin=7.0, seed=20261231),
    ]


def main() -> None:
    radius = 0.24
    intensity = 1.0
    distances = [0.0, radius, 2.0 * radius, 2.1 * radius]
    covariances = {str(distance): boolean_disk_covariance(radius, intensity, distance) for distance in distances}
    wave_numbers = [0.0, 1.0, 5.0, 10.0, 20.0, 40.0]
    spectra = {str(k): boolean_disk_spectrum(radius, intensity, k) for k in wave_numbers}
    result = {
        "analytic_boolean_poisson_disk_obstruction": {
            "radius": radius,
            "intensity": intensity,
            "covariance_samples": covariances,
            "spectrum_samples": spectra,
            "covariance_at_zero_positive": covariances["0.0"] > 0.0,
            "covariance_zero_outside_two_radius": covariances[str(2.1 * radius)] == 0.0,
            "theorem": (
                "For bounded grain G in a Poisson Boolean union, C(r)=exp(-2 lambda |G|)"
                "(exp(lambda |G cap (G+r)|)-1) is compactly supported and nonzero."
                " Its Fourier transform is real-analytic. It cannot vanish on any open"
                " wave-number ball, so this independent-grain route has no stealth gap K>0."
            ),
        },
        "triangular_jitter_bragg_obstruction": triangular_jitter_bragg(
            spacing=1.0, sigma=0.05, displacement_bound=0.05
        ),
        "triangular_local_perimeter_check": triangular_local_perimeter_check(),
        "centroid_vs_face_adjacency": centroid_delaunay_mismatch(),
        "finite_poisson_voronoi_diagnostic_warning": (
            "The following values are finite-window diagnostics only. They do not prove"
            " an infinite-volume construction, no-Bragg property, g6 decay, or spectral gap."
        ),
        "finite_poisson_voronoi_samples": poisson_voronoi_samples(),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
