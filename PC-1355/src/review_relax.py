"""Relax the five original bicrystal registrations at the target density."""
import csv
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

from analyze import SPACING, bonds, measure, orientational_order, periodic
from bicrystal import bicrystal

OFFSETS = (0., .2, .4, .6, .8)


def energy_gradient(flat, box):
    xy = flat.reshape(-1, 2) % box
    i, j = cKDTree(xy, boxsize=box).query_pairs(4., output_type="ndarray").T
    displacement = periodic(xy[i] - xy[j], box)
    factors = np.exp(-np.sum(displacement**2, axis=1))
    energy = np.sum(factors - np.exp(-16.))
    grad_i = -2 * factors[:, None] * displacement
    gradient = np.zeros_like(xy)
    np.add.at(gradient, i, grad_i)
    np.add.at(gradient, j, -grad_i)
    return energy, gradient.ravel()


def inspect(xy, box):
    u, v, degree = bonds(xy, box)
    field = orientational_order(xy, box, u, v, degree)
    distance = np.abs(periodic(xy[:, 0], box[0] / 2))
    bulk = distance > 3 * SPACING
    left = field[bulk & (xy[:, 0] < box[0]/2)].mean()
    right = field[bulk & (xy[:, 0] >= box[0]/2)].mean()
    angle = np.rad2deg(np.angle(right * left.conjugate()) / 6)
    obs = measure(xy, box)
    defects = degree != 6
    return dict(energy=energy_gradient(xy.ravel(), box)[0],
                angle_deg=angle, min_bulk_order=min(abs(left), abs(right)),
                defects=obs["defects"], pairs=obs["dislocation_pairs"],
                max_distance_a=np.max(distance[defects]) / SPACING,
                within_2a=np.count_nonzero(defects & (distance <= 2 * SPACING)),
                largest=obs["largest_defect_cluster"],
                adjacent_6=obs["cluster_ge6_defects"], linked_56=2*obs["gb_pairs"],
                linked_215=2*measure(xy, box, gap=2.15)["gb_pairs"])


def main():
    rows = []
    snapshots = {}
    print("Five existing registrations, density 0.628, zero-temperature fixed-cell relaxation")
    print("Free coordinates, periodic Gaussian-core cutoff 4, no pins, L-BFGS-B maxiter=4000")
    for k, offset in enumerate(OFFSETS):
        xy, box, _, _ = bicrystal(offset)
        scale = np.sqrt(len(xy) / (np.prod(box) * .628))
        box *= scale
        xy *= scale
        result = minimize(energy_gradient, xy.ravel(), args=(box,), jac=True,
                          method="L-BFGS-B", options=dict(maxiter=4000, ftol=1e-15,
                                                         gtol=1e-8, maxls=60))
        relaxed = result.x.reshape(-1, 2) % box
        snapshots[f"xy{k}"] = relaxed
        snapshots[f"box{k}"] = box
        gmax = np.max(np.abs(result.jac))
        print(f"offset={offset:.1f} N={len(xy)} steps={result.nit} success={result.success} "
              f"max_abs_gradient={gmax:.4e} {result.message}", flush=True)
        for name, coords in [("initial", xy), ("relaxed", relaxed)]:
            info = inspect(coords, box)
            print(name, " ".join(f"{key}={value:.9g}" for key, value in info.items()))
            rows.append(dict(offset=offset, n=len(xy), state=name, **info,
                             max_abs_gradient=np.max(np.abs(energy_gradient(coords.ravel(), box)[1]))))
        assert result.success and result.fun < rows[-2]["energy"]
    with Path("results/review_relax.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    np.savez_compressed("results/review_relax.npz", **snapshots)
    print("Completed all five registered starts. Verify force residuals separately.")


if __name__ == "__main__":
    main()
