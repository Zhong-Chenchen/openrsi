#!/usr/bin/env python3
"""Local b>0 exploration for PC-1335.

The first part evaluates two elementary bounds that hold for a stationary
trivalent planar edge-to-edge tessellation with the cyclic sector angles used
in the RMS.  For convex faces this is the usual pairwise bond-angle measure.
If delta is the deviation of a cyclic face angle from 2*pi/3 and b is its RMS
over vertex corners, then

    E_face |N-6| <= 18*b/pi,
    P_face(N != 6) <= 378*b**2/pi**2.

The second part is a finite Poisson--Voronoi diagnostic.  A Voronoi graph is
planar and trivalent at its interior vertices.  The script reports bond-length
CV, angle RMS, cell-area statistics and a finite-window g6 correlation.  The
sample is not a proof about the infinite-volume PC-1335 constraints.
"""
from __future__ import annotations

import argparse
import json
import math
from itertools import combinations
from typing import Iterable

import numpy as np
from scipy.spatial import Voronoi


def angle_bounds() -> dict[str, float]:
    """Return constants in the face-count bounds."""
    return {
        "l1_constant_18_over_pi": 18.0 / math.pi,
        "quadratic_constant_378_over_pi2": 378.0 / (math.pi**2),
        "b_for_l1_bound_one": math.pi / 18.0,
        "b_for_quadratic_bound_one": math.pi / math.sqrt(378.0),
    }


def _prune_trivalent(
    edge_pairs: Iterable[tuple[int, int]],
) -> tuple[set[int], list[tuple[int, int]]]:
    """Keep the interior core whose finite-window degree is exactly three."""
    edges = list(edge_pairs)
    neighbors: dict[int, set[int]] = {}
    for u, v in edges:
        neighbors.setdefault(u, set()).add(v)
        neighbors.setdefault(v, set()).add(u)
    degree_three = {v for v, adjacent in neighbors.items() if len(adjacent) == 3}
    active = {
        v for v in degree_three
        if all(neighbor in degree_three for neighbor in neighbors[v])
    }
    return active, [(u, v) for u, v in edges if u in active and v in active]


def _finite_voronoi_graph(
    length: float, margin: float, seed: int
) -> tuple[Voronoi, set[int], list[tuple[int, int]]]:
    rng = np.random.default_rng(seed)
    number = int(round(length * length))
    points = rng.uniform(0.0, length, size=(number, 2))
    vor = Voronoi(points)
    vertices = vor.vertices
    interior = np.all((vertices >= margin) & (vertices <= length - margin), axis=1)
    finite_edges: list[tuple[int, int]] = []
    for ridge in vor.ridge_vertices:
        if len(ridge) != 2 or ridge[0] < 0 or ridge[1] < 0:
            continue
        u, v = ridge
        if interior[u] and interior[v]:
            finite_edges.append((u, v))
    active, edges = _prune_trivalent(finite_edges)
    return vor, active, edges


def _angle_rms(vertices: np.ndarray, active: set[int], edges: list[tuple[int, int]]) -> float:
    outgoing: dict[int, list[np.ndarray]] = {v: [] for v in active}
    for u, v in edges:
        outgoing[u].append(vertices[v] - vertices[u])
        outgoing[v].append(vertices[u] - vertices[v])
    deviations: list[float] = []
    for vectors in outgoing.values():
        if len(vectors) != 3:
            continue
        for i, j in combinations(range(3), 2):
            denominator = np.linalg.norm(vectors[i]) * np.linalg.norm(vectors[j])
            cosine = float(np.dot(vectors[i], vectors[j]) / denominator)
            deviations.append(math.acos(float(np.clip(cosine, -1.0, 1.0)))-2.0 * math.pi / 3.0)
    if not deviations:
        raise RuntimeError("no trivalent interior vertices survived")
    return float(np.sqrt(np.mean(np.square(deviations))))


def _core_faces(
    vor: Voronoi,
    active: set[int],
    length: float,
    margin: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[list[int]]]:
    vertices = vor.vertices
    candidate_points: list[int] = []
    centers: list[np.ndarray] = []
    areas: list[float] = []
    sides: list[int] = []
    for point, region_id in enumerate(vor.point_region):
        region = vor.regions[region_id]
        if not region or -1 in region or not all(vertex in active for vertex in region):
            continue
        polygon = vertices[region]
        center = polygon.mean(axis=0)
        if np.any(center < margin + 2.0) or np.any(center > length - margin - 2.0):
            continue
        area = 0.5 * abs(
            float(np.sum(polygon[:, 0] * np.roll(polygon[:, 1], -1)
                        - polygon[:, 1] * np.roll(polygon[:, 0], -1)))
        )
        if area <= 0.0:
            continue
        candidate_points.append(point)
        centers.append(center)
        areas.append(area)
        sides.append(len(region))

    candidate_set = set(candidate_points)
    adjacency: dict[int, set[int]] = {point: set() for point in candidate_points}
    for first, second in vor.ridge_points:
        if first in candidate_set and second in candidate_set:
            adjacency[first].add(second)
            adjacency[second].add(first)

    # Remove the thin boundary layer again, so every retained face has all of
    # its Voronoi neighbours available for the bond-orientational mark.
    core_points = [
        point for point in candidate_points
        if len(adjacency[point]) >= 3
        and all(neighbor in candidate_set for neighbor in adjacency[point])
    ]
    old_index = {point: index for index, point in enumerate(candidate_points)}
    core_index = {point: index for index, point in enumerate(core_points)}
    core_centers = np.array([centers[old_index[point]] for point in core_points])
    core_areas = np.array([areas[old_index[point]] for point in core_points])
    core_sides = np.array([sides[old_index[point]] for point in core_points])
    core_adjacency = [
        [core_index[neighbor] for neighbor in adjacency[point] if neighbor in core_index]
        for point in core_points
    ]
    return core_centers, core_areas, core_sides, core_adjacency


def _g6_diagnostic(
    centers: np.ndarray,
    adjacency: list[list[int]],
    length: float,
    margin: float,
) -> tuple[float, float, int, list[dict[str, float | int]]]:
    psi = np.empty(len(centers), dtype=complex)
    for i, neighbors in enumerate(adjacency):
        angles = [
            math.atan2(centers[j, 1] - centers[i, 1], centers[j, 0] - centers[i, 0])
            for j in neighbors
        ]
        if not angles:
            raise RuntimeError("core face has no neighbours")
        psi[i] = np.mean(np.exp(6j * np.asarray(angles)))

    first, second = np.triu_indices(len(centers), 1)
    distances = np.linalg.norm(centers[first] - centers[second], axis=1)
    correlations = np.real(psi[first] * np.conj(psi[second]))
    span = length - 2.0 * (margin + 2.0)
    far_mask = distances >= 0.4 * span
    far = float(np.mean(correlations[far_mask])) if np.any(far_mask) else float("nan")

    edges = np.linspace(0.0, 0.8 * span, 7)
    bins: list[dict[str, float | int]] = []
    for left, right in zip(edges[:-1], edges[1:]):
        mask = (distances >= left) & (distances < right)
        if np.any(mask):
            bins.append({
                "r_lo": float(left),
                "r_hi": float(right),
                "mean_re_g6": float(np.mean(correlations[mask])),
                "pairs": int(np.count_nonzero(mask)),
            })
    return float(np.mean(np.abs(psi))), far, int(np.count_nonzero(far_mask)), bins


def poisson_voronoi_sample(
    length: float = 50.0, margin: float = 8.0, seed: int = 20261230
) -> dict[str, object]:
    vor, active, edges = _finite_voronoi_graph(length, margin, seed)
    vertices = vor.vertices
    lengths = np.array([np.linalg.norm(vertices[u] - vertices[v]) for u, v in edges])
    if lengths.size == 0:
        raise RuntimeError("no finite Voronoi edges survived")
    centers, areas, sides, adjacency = _core_faces(vor, active, length, margin)
    if len(centers) < 10:
        raise RuntimeError("too few core cells survived")
    psi_abs, g6_far, far_pairs, bins = _g6_diagnostic(centers, adjacency, length, margin)
    b_rad = _angle_rms(vertices, active, edges)
    mean_area = float(np.mean(areas))
    return {
        "seed": seed,
        "graph_vertices": len(active),
        "graph_edges": len(edges),
        "cells": len(centers),
        "bond_cv": float(np.std(lengths) / np.mean(lengths)),
        "b_rad": b_rad,
        "b_deg": math.degrees(b_rad),
        "mean_area": mean_area,
        "small_cell_fraction": float(np.mean(areas < 0.5 * mean_area)),
        "mean_sides": float(np.mean(sides)),
        "nonhex_fraction": float(np.mean(sides != 6)),
        "mean_abs_psi6": psi_abs,
        "g6_far_re": g6_far,
        "g6_far_pairs": far_pairs,
        "g6_bins": bins,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--length", type=float, default=50.0)
    parser.add_argument("--margin", type=float, default=8.0)
    parser.add_argument("--seeds", type=int, nargs="+", default=[20261230, 20261231, 20261232])
    args = parser.parse_args()
    result = {
        "angle_bounds": angle_bounds(),
        "diagnostic_warning": (
            "Finite Poisson--Voronoi samples are diagnostic only. They do not prove"
            " the infinite-volume PC-1335 constraints."
        ),
        "samples": [poisson_voronoi_sample(args.length, args.margin, seed) for seed in args.seeds],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
