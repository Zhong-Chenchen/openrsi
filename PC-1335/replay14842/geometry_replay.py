#!/usr/bin/env python3
"""Recompute polygon/edge observables from the pinned coordinate archive."""
from collections import Counter
import json
import math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

archive = np.load(Path(__file__).resolve().parent.parent / '.cache/issue14842/submission/witnesses.npz', allow_pickle=False)


def geometry(label, edgekey):
    points = archive[label]
    edge = archive[edgekey]
    n = len(points)
    L = math.sqrt(n)
    diff = points[edge[:, 1]] - points[edge[:, 0]]
    diff -= L * np.rint(diff / L)
    lengths = np.linalg.norm(diff, axis=1)
    neighbors = [[] for _ in range(n)]
    for u, v in edge:
        neighbors[u].append(int(v))
        neighbors[v].append(int(u))
    assert all(len(v) == 3 for v in neighbors)
    angles = []
    for u, nb in enumerate(neighbors):
        delta = points[nb] - points[u]
        delta -= L * np.rint(delta / L)
        theta = np.sort(np.arctan2(delta[:, 1], delta[:, 0]))
        order = np.argsort(np.arctan2(delta[:, 1], delta[:, 0]))
        neighbors[u] = [nb[i] for i in order]
        angles.extend(np.diff(np.r_[theta, theta[0] + 2 * np.pi]))
    unvisited = {(int(u), int(v)) for u, v in edge} | {(int(v), int(u)) for u, v in edge}
    faces = []
    areas = []
    while unvisited:
        start = min(unvisited)
        walk = start
        ring = []
        while True:
            assert walk in unvisited, (label, walk)
            unvisited.remove(walk)
            u, v = walk
            ring.append(u)
            around = neighbors[v]
            walk = (v, around[(around.index(u) - 1) % 3])
            if walk == start:
                break
            assert len(ring) <= len(unvisited) + 3 * n
        poly = [points[ring[0]]]
        for v in ring[1:]:
            step = points[v] - poly[-1]
            step -= L * np.rint(step / L)
            poly.append(poly[-1] + step)
        poly = np.asarray(poly)
        area = 0.5 * np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - poly[:, 1] * np.roll(poly[:, 0], -1))
        areas.append(float(area))
        faces.append(len(ring))
    assert len(faces) == n // 2
    assert min(areas) > 0 and abs(sum(areas) - n) < 1e-7
    p = sum(k != 6 for k in faces) / len(faces)
    a = float(np.std(lengths) / np.mean(lengths))
    b = float(np.sqrt(np.mean((np.asarray(angles) - 2 * math.pi / 3) ** 2)))
    lhs = b * b / math.pi ** 2
    rhs = 43 * p / 13230 + p * p / 455625
    assert lhs + 1e-14 >= rhs
    disk_pairs = len(cKDTree(np.mod(points, L), boxsize=L).query_pairs(0.48 - 1e-12))
    return {'name': label, 'N': n, 'edges': len(edge), 'faces': len(faces),
            'area_sum': sum(areas), 'face_histogram': dict(sorted(Counter(faces).items())),
            'a_cv': a, 'b_deg': math.degrees(b), 'c': sum(x < 1 for x in areas) / len(areas),
            'p_non6': p, 'min_bond': min(lengths), 'disk_overlap_pairs': disk_pairs,
            'new_bound_slack': lhs-rhs}

specs = []
for seed in range(101, 107):
    for typ in ('unreg_src_024', 'unreg_src_cell', 'alm_bal_024', 'alm_bal_cell'):
        specs.append((f'N800_s{seed}_{typ}', f'N800_s{seed}_edges'))
for typ in ('unreg_src_024', 'unreg_src_cell', 'alm_bal_cell', 'alm_ang_cell'):
    specs.append((f'N2000_s201_{typ}', 'N2000_s201_edges'))
for typ in ('lowA_cell', 'lowB_cell', 'aboveMpt_036'):
    specs.append((f'N2400_mg_{typ}', 'N2400_mg_edges'))
rows = [geometry(*spec) for spec in specs]
print(json.dumps(rows, indent=2))
