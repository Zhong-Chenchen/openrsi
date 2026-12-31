"""Independent full-tile order and radial correlations for saved histories.

Uses a fresh nine-tile triangulation and weighted tree pair counts.  The
classifier's padded triangulation and its orientation code are not imported.
"""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.spatial import Delaunay, cKDTree


A = np.sqrt(2.0 / (np.sqrt(3.0) * 0.628))
RADII = np.array([2.0, 4.0, 8.0, 10.0, 16.0, 18.0]) * A
ANNULI = ((0, 1, "2_4"), (2, 3, "8_10"), (4, 5, "16_18"))


def full_tile_field(xy, box):
    n = len(xy)
    shifts = list(itertools.product((-1, 0, 1), repeat=2))
    central = shifts.index((0, 0))
    points = np.concatenate([xy % box + box * shift for shift in shifts])
    triangles = Delaunay(points).simplices
    edges = np.concatenate((triangles[:, [0, 1]], triangles[:, [1, 2]],
                            triangles[:, [2, 0]]))
    edges = np.concatenate((edges, edges[:, ::-1]))
    edges = edges[edges[:, 0] // n == central] % n
    edges = np.unique(edges, axis=0)
    if len(edges) != 6*n or np.any(edges[:, 0] == edges[:, 1]):
        raise ValueError("invalid full-tile torus graph")
    i, j = edges.T
    degree = np.bincount(i, minlength=n)
    d = xy[j] - xy[i]
    d -= np.rint(d / box) * box
    z = np.exp(6j * np.arctan2(d[:, 1], d[:, 0]))
    field = (np.bincount(i, weights=z.real, minlength=n) +
             1j*np.bincount(i, weights=z.imag, minlength=n)) / degree
    return degree, field


def tree_correlations(xy, box, field):
    """Unconnected real orientational correlation, weighted by unordered pairs."""
    tree = cKDTree(xy % box, boxsize=box)
    counts = tree.count_neighbors(tree, RADII)
    real = tree.count_neighbors(tree, RADII, weights=(field.real, field.real))
    imag = tree.count_neighbors(tree, RADII, weights=(field.imag, field.imag))
    result = {}
    for lo, hi, name in ANNULI:
        count = int(counts[hi] - counts[lo])
        total = float(real[hi] - real[lo] + imag[hi] - imag[lo])
        if not count or count % 2:
            raise ValueError("unexpected pair count")
        result["pairs_" + name] = count // 2
        result["g6_" + name] = total / count
    return result


def brute_correlations(xy, box, field):
    """All-pairs implementation for one frame; no tree distance search."""
    sums = np.zeros(3)
    counts = np.zeros(3, dtype=np.int64)
    for i in range(len(xy)-1):
        delta = xy[i+1:] - xy[i]
        delta -= np.rint(delta / box) * box
        r2 = np.einsum("ij,ij->i", delta, delta)
        value = np.real(field[i] * np.conj(field[i+1:]))
        for k, (lo, hi, _) in enumerate(ANNULI):
            mask = (r2 > RADII[lo]**2) & (r2 <= RADII[hi]**2)
            counts[k] += np.count_nonzero(mask)
            sums[k] += value[mask].sum()
    return counts, sums / counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--reference", type=Path, default=Path("results/study-56.csv"))
    args = p.parse_args()
    with args.reference.open(newline="") as f:
        reference = {(r["run"], r["stage"], int(r["frame"])): r
                     for r in csv.DictReader(f)}
    rows = []
    brute_done = False
    maximum_difference = 0.0
    for run in args.runs:
        for stage in ("high", "age"):
            with np.load(run / (stage + ".npz")) as data:
                points, box = data["positions"], data["box"]
                if RADII[-1] >= min(box)/2:
                    raise ValueError("annulus reaches beyond minimum-image radius")
                # Keep all 8 short-stage frames, and the first/last five of 20
                # aging frames.  Temporal samples are descriptive, not replicas.
                selected = (range(len(points)) if stage == "high" else
                            list(range(5)) + list(range(len(points)-5, len(points))))
                for frame in selected:
                    xy = points[frame]
                    degree, field = full_tile_field(xy, box)
                    obs = tree_correlations(xy, box, field)
                    psi6 = float(abs(field.mean()))
                    psi_t = float(abs(np.exp(1j * (4*np.pi/(np.sqrt(3)*A)) * xy[:, 1]).mean()))
                    saved = reference.get((run.name, stage, frame))
                    if saved is not None:
                        if int(saved["defects"]) != int(np.count_nonzero(degree != 6)):
                            raise AssertionError((run, stage, frame, "defect mismatch"))
                        difference = max(abs(float(saved["psi6"]) - psi6),
                                         abs(float(saved["psiT"]) - psi_t))
                        maximum_difference = max(maximum_difference, difference)
                        if difference > 1e-12:
                            raise AssertionError((run, stage, frame, difference))
                    if not brute_done:
                        counts, values = brute_correlations(xy, box, field)
                        for k, (_, _, name) in enumerate(ANNULI):
                            if counts[k] != obs["pairs_"+name]:
                                raise AssertionError((name, "tree/all-pairs count"))
                            if abs(values[k] - obs["g6_"+name]) > 1e-11:
                                raise AssertionError((name, "tree/all-pairs correlation"))
                        print("Independent direct all-pairs correlation passed", flush=True)
                        brute_done = True
                    row = dict(run=run.name, stage=stage, frame=frame,
                               defects=int(np.count_nonzero(degree != 6)),
                               psi6=psi6, psiT=psi_t, **obs)
                    rows.append(row)
                    print(json.dumps(row), flush=True)
    with args.out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("frames", len(rows), "max_order_difference", maximum_difference, flush=True)


if __name__ == "__main__":
    main()
