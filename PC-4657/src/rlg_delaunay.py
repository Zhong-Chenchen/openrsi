#!/usr/bin/env python3
"""Periodic 2-D Poisson--Delaunay CALiPPSO and basin accounting.

The implementation follows Eq. (4) of Folena et al. (arXiv:2410.05784):
the Delaunay triangle containing a point is replaced by its circumcenter;
iteration ends at a triangle whose circumcenter is inside the triangle. A
periodic 3x3 image construction makes the tessellation exact in the central
torus. Areas are summed from clipped Delaunay triangles, rather than from
initial-point counts, so volume-weighted and state-uniform statistics can be
compared from the same basin map.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np
from scipy.spatial import Delaunay

try:
    from shapely.geometry import Polygon, box
except Exception:  # pragma: no cover
    Polygon = None
    box = None

Array = np.ndarray


def circumcenter(tri: Array) -> Tuple[Array, float]:
    """Return circumcenter and radius for a non-collinear 2-D triangle."""
    a, b, c = np.asarray(tri, dtype=float)
    u = b - a
    v = c - a
    den = 2.0 * np.cross(u, v)
    if abs(den) < 1.0e-14:
        raise ValueError("degenerate Delaunay triangle")
    # Solve [u; v] cc = (|b|^2-|a|^2, |c|^2-|a|^2)/2.
    mat = np.array([u, v], dtype=float)
    rhs = 0.5 * np.array([np.dot(b, b) - np.dot(a, a),
                           np.dot(c, c) - np.dot(a, a)])
    cc = np.linalg.solve(mat, rhs)
    return cc, float(np.linalg.norm(cc - a))


def signed_area(tri: Array) -> float:
    a, b, c = np.asarray(tri, dtype=float)
    return 0.5 * float(np.cross(b - a, c - a))


def barycentric(point: Array, tri: Array) -> Array:
    a, b, c = np.asarray(tri, dtype=float)
    den = np.cross(b - a, c - a)
    if abs(den) < 1.0e-14:
        return np.array([np.nan, np.nan, np.nan])
    l1 = np.cross(b - point, c - point) / den
    l2 = np.cross(c - point, a - point) / den
    l3 = 1.0 - l1 - l2
    return np.array([l1, l2, l3])


@dataclass
class BasinRecord:
    key: Tuple
    center: Array
    radius: float
    area: float
    n_simplex: int
    simplex_areas: List[float]
    simplex_shapes: List[float]
    simplex_radii: List[float]
    depth_values: List[int]
    bottleneck_values: List[float]

    @property
    def log_area(self) -> float:
        return float(np.log(self.area))


class PeriodicRLG:
    """A periodic Poisson obstacle realization and its exact 2-D map."""

    def __init__(self, points: Array, L: float, tol: float = 2.0e-10, image_layers: int = 1):
        if Polygon is None:
            raise RuntimeError("Shapely is required for exact clipped basin areas")
        self.points = np.asarray(points, dtype=float) % float(L)
        self.L = float(L)
        self.tol = float(tol)
        self.image_layers = int(image_layers)
        if self.image_layers < 1:
            raise ValueError("image_layers must be >= 1")
        if self.points.ndim != 2 or self.points.shape[1] != 2:
            raise ValueError("points must have shape (n, 2)")
        shifts = np.array([(i * self.L, j * self.L)
                           for i in range(-self.image_layers, self.image_layers + 1) for j in range(-self.image_layers, self.image_layers + 1)], dtype=float)
        tiled = np.concatenate([self.points + s for s in shifts], axis=0)
        ids = np.concatenate([np.arange(len(self.points), dtype=int)
                              for _ in range(len(shifts))])
        image_shift = np.concatenate([np.repeat(s[None, :], len(self.points), axis=0)
                                      for s in shifts], axis=0)
        self.tiled = tiled
        self.ids = ids
        self.image_shift = image_shift
        self.tri = Delaunay(tiled, qhull_options="Qbb Qc Qz Q12")
        self._centers: Dict[int, Array] = {}
        self._radii: Dict[int, float] = {}
        self._stable: Dict[int, bool] = {}
        self._next: Dict[int, Optional[int]] = {}
        self._keys: Dict[int, Tuple] = {}
        self._prepare_simplex_geometry()

    def _prepare_simplex_geometry(self) -> None:
        for i, simplex in enumerate(self.tri.simplices):
            verts = self.tiled[simplex]
            try:
                cc, rr = circumcenter(verts)
            except ValueError:
                continue
            self._centers[i] = cc
            self._radii[i] = rr
            bc = barycentric(cc, verts)
            self._stable[i] = bool(np.all(bc >= -self.tol))
            cm = cc % self.L
            key_ids = tuple(sorted(int(x) for x in self.ids[simplex]))
            self._keys[i] = (key_ids, tuple(np.round(cm, 11)))

    def _locate(self, x: Array) -> Optional[int]:
        y = np.asarray(x, dtype=float) % self.L
        idx = int(self.tri.find_simplex(y))
        if idx < 0:
            for eps in (1.0e-11, -1.0e-11, 3.0e-10, -3.0e-10):
                idx = int(self.tri.find_simplex((y + eps * np.array([1.0, 0.371])) % self.L))
                if idx >= 0:
                    break
        return idx if idx >= 0 and idx in self._centers else None

    def next_simplex(self, i: int) -> Optional[int]:
        if i in self._next:
            return self._next[i]
        if self._stable.get(i, False):
            self._next[i] = i
            return i
        j = self._locate(self._centers[i])
        if j is None or j == i:
            c = self._centers[i] % self.L
            for ang in np.linspace(0, 2 * np.pi, 24, endpoint=False):
                j = self._locate(c + 1.0e-9 * np.array([np.cos(ang), np.sin(ang)]))
                if j is not None and j != i:
                    break
        self._next[i] = j
        return j

    def flow_from_simplex(self, i: int, max_steps: int = 10000) -> Tuple[Optional[Tuple], int, float, List[float]]:
        """Follow the simplex graph with a known initial simplex.

        This avoids querying a circumcenter, which lies on a Voronoi vertex and
        is therefore on a measure-zero Delaunay boundary.
        """
        if i not in self._centers:
            return None, 0, np.nan, []
        seen = set()
        radii: List[float] = []
        for step in range(max_steps):
            if i in seen:
                return None, step, np.nan, radii
            seen.add(i)
            radii.append(self._radii[i])
            if self._stable.get(i, False):
                return self._keys[i], step, self._radii[i], radii
            j = self.next_simplex(i)
            if j is None:
                return None, step + 1, np.nan, radii
            i = j
        return None, max_steps, np.nan, radii

    def flow(self, start: Array, max_steps: int = 10000) -> Tuple[Optional[Tuple], int, float, List[float]]:
        i = self._locate(start)
        return self.flow_from_simplex(i, max_steps) if i is not None else (None, 0, np.nan, [])

    def _clipped_triangles(self) -> Iterable[Tuple[int, float]]:
        fundamental = box(0.0, 0.0, self.L, self.L)
        for i, simplex in enumerate(self.tri.simplices):
            if i not in self._centers:
                continue
            poly = Polygon(self.tiled[simplex])
            if not poly.is_valid or poly.area <= 0.0:
                continue
            inter = poly.intersection(fundamental)
            area = float(inter.area)
            if area > 1.0e-14:
                yield i, area

    def basin_records(self) -> Dict[Tuple, BasinRecord]:
        data: Dict[Tuple, BasinRecord] = {}
        for i, area in self._clipped_triangles():
            key, depth, radius, path_r = self.flow_from_simplex(i)
            if key is None:
                continue
            rec = data.get(key)
            if rec is None:
                cm = np.asarray(key[1], dtype=float)
                rec = BasinRecord(key=key, center=cm, radius=float(radius), area=0.0,
                                  n_simplex=0, simplex_areas=[], simplex_shapes=[], simplex_radii=[], depth_values=[],
                                  bottleneck_values=[])
                data[key] = rec
            rec.area += area
            rec.n_simplex += 1
            tri_area = abs(signed_area(self.tiled[self.tri.simplices[i]]))
            tri_radius = self._radii[i]
            tri_shape = tri_area / (3.0 * np.sqrt(3.0) * tri_radius * tri_radius / 4.0)
            rec.simplex_areas.append(area)
            rec.simplex_shapes.append(float(tri_shape))
            rec.simplex_radii.append(float(tri_radius))
            rec.depth_values.append(depth)
            rec.bottleneck_values.append(float(np.min(path_r)) if path_r else np.nan)
        return data

    def area_sum(self, records: Optional[Dict[Tuple, BasinRecord]] = None) -> float:
        records = records if records is not None else self.basin_records()
        return float(sum(r.area for r in records.values()))

    def sample_flows(self, n: int, seed: int = 0) -> Dict[Tuple, int]:
        rng = np.random.default_rng(seed)
        out: Dict[Tuple, int] = {}
        for x in rng.random((int(n), 2)) * self.L:
            key, _, _, _ = self.flow(x)
            if key is not None:
                out[key] = out.get(key, 0) + 1
        return out

    def stable_simplex_records(self) -> List[Tuple[Tuple, float, float, float]]:
        # Aggregate clipped pieces belonging to the same physical periodic
        # stable triangle.  This is the root area used in descendant fractions.
        out = {}
        for i, area_piece in self._clipped_triangles():
            if not self._stable.get(i, False):
                continue
            key = self._keys[i]
            tri = self.tiled[self.tri.simplices[i]]
            area_full = abs(signed_area(tri))
            r = self._radii[i]
            shape = area_full / (3.0 * np.sqrt(3.0) * r * r / 4.0)
            if key not in out:
                out[key] = [key, r, 0.0, shape]
            out[key][2] += area_piece
        return [(k, float(r), float(a), float(sh)) for k,r,a,sh in out.values()]


def poisson_points(M: int, L: float, seed: int) -> Array:
    rng = np.random.default_rng(seed)
    return rng.random((int(M), 2)) * float(L)


def reduced_phi(radius: Array | float, rho: float = 1.0) -> Array | float:
    return 0.5 * np.pi * rho * np.asarray(radius) ** 2


__all__ = ["PeriodicRLG", "BasinRecord", "circumcenter", "poisson_points", "reduced_phi"]

