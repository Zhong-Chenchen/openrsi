#!/usr/bin/env python3
"""Finite periodic honeycomb displacement experiment for PC-1335.

This is an independent diagnostic, not a solution of the infinite-volume
problem.  A regular honeycomb supercell is given independent Gaussian vertex
displacements, while its trivalent topology is kept fixed.  The script
computes the three geometric statistics and the FFT of the *union* of disks
and wall tubes on a periodic pixel grid.  Every sample remains periodic at the
supercell scale, so the no-Bragg condition is not claimed.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass

import numpy as np


@dataclass
class Network:
    n1: int
    n2: int
    ell: float
    a1: np.ndarray
    a2: np.ndarray
    frac: np.ndarray
    edges: list[tuple[int, int, np.ndarray]]
    out_edges: list[list[tuple[int, np.ndarray]]]

    @property
    def area(self) -> float:
        return self.n1 * self.n2 * abs(self.a1[0] * self.a2[1] - self.a1[1] * self.a2[0])

    @property
    def rho(self) -> float:
        return len(self.frac) / self.area

    @property
    def lattice_vectors(self) -> tuple[np.ndarray, np.ndarray]:
        return self.n1 * self.a1, self.n2 * self.a2


def frac_to_real(frac: np.ndarray, a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    return frac[..., 0, None] * a1 + frac[..., 1, None] * a2


def build_network(n1: int = 8, n2: int = 8, seed: int = 1234, sigma: float = 0.0) -> Network:
    rho = 1.0
    ell = math.sqrt(4.0 / (3.0 * math.sqrt(3.0) * rho))
    a1 = np.array([math.sqrt(3.0) * ell, 0.0])
    a2 = np.array([math.sqrt(3.0) * ell / 2.0, 1.5 * ell])
    cell_a = np.array([n1, n2], dtype=float)
    nodes: dict[tuple[int, int, int], int] = {}
    frac_rows: list[np.ndarray] = []
    for i in range(n1):
        for j in range(n2):
            for sub, base in enumerate((np.array([0.0, 0.0]), np.array([-1.0 / 3.0, 2.0 / 3.0]))):
                nodes[(i, j, sub)] = len(frac_rows)
                frac_rows.append((np.array([i, j], dtype=float) + base) % cell_a)
    frac = np.array(frac_rows)
    rng = np.random.default_rng(seed)
    if sigma:
        real_shift = rng.normal(scale=sigma, size=(len(frac), 2))
        mat = np.column_stack((a1, a2))
        frac += real_shift @ np.linalg.inv(mat).T
        frac %= cell_a

    edges: list[tuple[int, int, np.ndarray]] = []
    # A(i,j) -> B(i,j), B(i+1,j-1), B(i,j-1).
    offsets = ((0, 0), (1, -1), (0, -1))
    for i in range(n1):
        for j in range(n2):
            u = nodes[(i, j, 0)]
            for di, dj in offsets:
                v = nodes[((i + di) % n1, (j + dj) % n2, 1)]
                base_delta = np.array([-1.0 / 3.0 + di, 2.0 / 3.0 + dj])
                raw = frac[v] - frac[u]
                image = np.rint((base_delta - raw) / cell_a)
                delta = raw + image * cell_a
                vec = frac_to_real(delta, a1, a2)
                edges.append((u, v, vec))

    out_edges: list[list[tuple[int, np.ndarray]]] = [[] for _ in range(len(frac))]
    for u, v, vec in edges:
        out_edges[u].append((v, vec))
        out_edges[v].append((u, -vec))
    if any(len(x) != 3 for x in out_edges):
        raise RuntimeError("topology lost trivalence")
    return Network(n1, n2, ell, a1, a2, frac, edges, out_edges)


def geometry(net: Network) -> tuple[float, float, float, float, list[np.ndarray], list[set[int]]]:
    lengths = np.array([np.linalg.norm(vec) for _, _, vec in net.edges])
    cv = float(lengths.std(ddof=0) / lengths.mean())
    angle_devs: list[float] = []
    ordered_out: list[list[tuple[int, np.ndarray]]] = []
    for adj in net.out_edges:
        vectors = [vec for _, vec in adj]
        ordered_out.append(sorted(adj, key=lambda item: math.atan2(item[1][1], item[1][0])))
        for i in range(3):
            for j in range(i + 1, 3):
                c = np.dot(vectors[i], vectors[j]) / (np.linalg.norm(vectors[i]) * np.linalg.norm(vectors[j]))
                angle_devs.append(math.degrees(math.acos(float(np.clip(c, -1.0, 1.0)))) - 120.0)
    angle_rms = float(np.sqrt(np.mean(np.square(angle_devs))))

    directed: dict[tuple[int, int], np.ndarray] = {}
    for u, adj in enumerate(net.out_edges):
        for v, vec in adj:
            directed[(u, v)] = vec
    pos = frac_to_real(net.frac, net.a1, net.a2)
    visited: set[tuple[int, int]] = set()
    faces: list[np.ndarray] = []
    face_edges: list[list[tuple[int, int]]] = []
    for start in directed:
        if start in visited:
            continue
        cur = start
        local = [np.zeros(2)]
        used: list[tuple[int, int]] = []
        while cur not in visited:
            visited.add(cur)
            used.append(cur)
            local.append(local[-1] + directed[cur])
            u, v = cur
            neigh = ordered_out[v]
            reverse = next(k for k, (w, _) in enumerate(neigh) if w == u)
            # Turn clockwise from the reversed edge to keep the face on one side.
            nxt = neigh[(reverse - 1) % 3][0]
            cur = (v, nxt)
        if cur != start:
            continue
        poly = np.array(local[:-1])
        signed_area = 0.5 * float(np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - poly[:, 1] * np.roll(poly[:, 0], -1)))
        if abs(signed_area) > 1e-8:
            faces.append(poly + pos[start[0]])
            face_edges.append(used)
    areas = np.array([abs(0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))) for p in faces])
    mean_area = float(areas.mean())
    small_fraction = float(np.mean(areas < 0.5 * mean_area))
    face_map: dict[tuple[int, int], list[int]] = {}
    for fi, used in enumerate(face_edges):
        for u, v in used:
            key = tuple(sorted((u, v)))
            face_map.setdefault(key, []).append(fi)
    adjacency = [set() for _ in faces]
    for fs in face_map.values():
        if len(fs) == 2:
            a, b = fs
            adjacency[a].add(b)
            adjacency[b].add(a)
    return cv, angle_rms, small_fraction, mean_area, faces, adjacency


def periodic_distance_to_segment(grid: np.ndarray, p: np.ndarray, vec: np.ndarray, shifts: list[np.ndarray]) -> np.ndarray:
    best = np.full(grid.shape[:2], np.inf)
    vv = float(np.dot(vec, vec))
    for shift in shifts:
        q = grid - (p + shift)
        t = np.clip((q[..., 0] * vec[0] + q[..., 1] * vec[1]) / vv, 0.0, 1.0)
        d = q - t[..., None] * vec
        best = np.minimum(best, np.sum(d * d, axis=-1))
    return best


def g6_summary(net: Network, faces: list[np.ndarray], adjacency: list[set[int]]) -> tuple[float, float, int]:
    """Return mean |psi6| and a far-distance pair correlation."""
    centers = np.array([poly.mean(axis=0) for poly in faces])
    total_a1, total_a2 = net.lattice_vectors
    shifts = [i * total_a1 + j * total_a2 for i in (-1, 0, 1) for j in (-1, 0, 1)]
    psi: list[complex] = []
    for i, neigh in enumerate(adjacency):
        angles = []
        for j in neigh:
            vecs = [centers[j] - centers[i] + shift for shift in shifts]
            vec = min(vecs, key=lambda x: float(np.dot(x, x)))
            angles.append(math.atan2(vec[1], vec[0]))
        psi.append(sum(np.exp(6j * angle) for angle in angles) / max(1, len(angles)))
    psi_arr = np.array(psi)
    correlations: list[float] = []
    min_box = min(np.linalg.norm(total_a1), np.linalg.norm(total_a2))
    for i in range(len(centers)):
        for j in range(i + 1, len(centers)):
            vec = min((centers[j] - centers[i] + shift for shift in shifts), key=lambda x: float(np.dot(x, x)))
            dist = float(np.linalg.norm(vec))
            if dist >= 0.35 * min_box:
                correlations.append(float(np.real(psi_arr[i] * np.conj(psi_arr[j]))))
    return float(np.mean(np.abs(psi_arr))), float(np.mean(correlations)) if correlations else float("nan"), len(correlations)


def union_mask(net: Network, grid_size: int = 96, radius: float = 0.24, wall: float = 0.08) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    total_a1, total_a2 = net.lattice_vectors
    uu, vv = np.meshgrid(np.arange(grid_size) / grid_size * net.n1, np.arange(grid_size) / grid_size * net.n2, indexing="ij")
    grid_frac = np.stack((uu, vv), axis=-1)
    grid = frac_to_real(grid_frac, net.a1, net.a2)
    shifts = [i * total_a1 + j * total_a2 for i in (-1, 0, 1) for j in (-1, 0, 1)]
    mask = np.zeros((grid_size, grid_size), dtype=bool)
    vertices = frac_to_real(net.frac, net.a1, net.a2)
    for p in vertices:
        d2 = np.full(mask.shape, np.inf)
        for shift in shifts:
            q = grid - (p + shift)
            d2 = np.minimum(d2, np.sum(q * q, axis=-1))
        mask |= d2 <= radius * radius
    for u, v, vec in net.edges:
        p = vertices[u]
        mask |= periodic_distance_to_segment(grid, p, vec, shifts) <= (wall * 0.5) ** 2
    return mask, grid_frac, grid


def low_k_spectrum(net: Network, mask: np.ndarray, chi_cut: float) -> tuple[float, float, int]:
    g = mask.shape[0]
    fft = np.fft.fft2(mask.astype(float) - float(mask.mean())) / (g * g)
    cell_cross = net.a1[0] * net.a2[1] - net.a1[1] * net.a2[0]
    b1 = 2.0 * math.pi * np.array([net.a2[1], -net.a2[0]]) / cell_cross
    b2 = 2.0 * math.pi * np.array([-net.a1[1], net.a1[0]]) / cell_cross
    p = np.fft.fftfreq(g) * g
    vals: list[float] = []
    target_vals: list[float] = []
    for i, m in enumerate(p):
        for j, n in enumerate(p):
            if m == 0 and n == 0:
                continue
            k = (m / net.n1) * b1 + (n / net.n2) * b2
            chi = float(np.dot(k, k) / (16.0 * math.pi * net.rho))
            if chi <= chi_cut:
                vals.append(float(abs(fft[i, j]) ** 2))
            if chi <= math.pi * math.pi / 32.0:
                target_vals.append(float(abs(fft[i, j]) ** 2))
    return max(vals, default=0.0), max(target_vals, default=0.0), len(vals)


def run_one(sigma: float, n: int = 8, seed: int = 1234) -> dict[str, float | int]:
    net = build_network(n, n, seed=seed, sigma=sigma)
    cv, angle_rms, small_fraction, mean_area, faces, adjacency = geometry(net)
    psi6_abs, g6_far, g6_count = g6_summary(net, faces, adjacency)
    mask, _, _ = union_mask(net)
    low, target, count = low_k_spectrum(net, mask, 0.24)
    return {
        "sigma": sigma,
        "seed": seed,
        "n1": n,
        "n2": n,
        "vertices": len(net.frac),
        "rho": net.rho,
        "mean_cell_area": mean_area,
        "bond_cv": cv,
        "bond_angle_rms_deg": angle_rms,
        "small_cell_fraction": small_fraction,
        "low_k_max_power_chi024": low,
        "low_k_max_power_target": target,
        "low_k_mode_count": count,
        "mask_volume_fraction": float(mask.mean()),
        "face_count": len(faces),
        "face_degree_min": min((len(a) for a in adjacency), default=0),
        "face_degree_max": max((len(a) for a in adjacency), default=0),
        "psi6_abs_mean": psi6_abs,
        "g6_far_real": g6_far,
        "g6_far_pair_count": g6_count,
    }


def main() -> None:
    rows = [run_one(sigma, n=8, seed=1234) for sigma in (0.0, 0.01, 0.03, 0.06)]
    print(json.dumps(rows, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
