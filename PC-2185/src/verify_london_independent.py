"""Independently audit the pinned PC-2185 London census comparison.

The input paths must contain the three byte-for-byte verified source files.
This implementation uses openpyxl and Shapely for parsing and geometry, then
optimizes conditional likelihoods directly with analytic gradients/Hessians.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import root
from scipy.special import expit, logsumexp
from shapely.affinity import affine_transform
from shapely.geometry import shape


EXPECTED = {
    "2001.csv": "2e91abd3680ff84beac88d74c4a1d4a61ab65628de9652bb5212f9af6dd257f6",
    "2011.xlsx": "09c3ccf3ecfcb151261a6f232320589a61f5b5c0f9928912263b4da3d2c9f70e",
    "london.json": "860354d4f305dec3269913e6ff62c9d11fc76d23673d6fcf1bf8fca5b4aa873c",
}


def read_inputs(directory):
    for name, expected in EXPECTED.items():
        actual = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {name}: {actual}")

    with (directory / "2001.csv").open(encoding="latin1", newline="") as handle:
        rows = list(csv.reader(handle))
    old_names = rows[0][2:35]
    if old_names != [row[1] for row in rows[1:34]]:
        raise ValueError("2001 origin and destination names differ")
    old_counts = np.array([row[2:35] for row in rows[1:34]], dtype=np.int64)

    workbook = load_workbook(directory / "2011.xlsx", read_only=True, data_only=True)
    table = list(workbook["London boroughs plus regions"].values)
    workbook.close()
    names = list(table[1][3:35])
    if len(names) != 32 or names != [row[1] for row in table[3:35]]:
        raise ValueError("2011 origin and destination names differ")
    if names[-1] != "Westminster,City of London":
        raise ValueError("unexpected merged London core")
    counts_2011 = np.array([row[3:35] for row in table[3:35]], dtype=np.int64)
    groups = [name.split(",") for name in names]
    old_to_new = [next(i for i, group in enumerate(groups) if name in group) for name in old_names]
    if sorted(name for group in groups for name in group) != sorted(old_names):
        raise ValueError("borough names do not match")
    counts_2001 = np.zeros((32, 32), dtype=np.int64)
    for i, new_i in enumerate(old_to_new):
        for j, new_j in enumerate(old_to_new):
            counts_2001[new_i, new_j] += old_counts[i, j]
    if counts_2001.sum() != old_counts.sum():
        raise ValueError("lost counts during aggregation")

    geo = json.loads((directory / "london.json").read_text())
    lat = 51.5
    ky = 6371.0 * np.pi / 180.0
    kx = ky * np.cos(np.deg2rad(lat))
    polygons = {}
    for feature in geo["features"]:
        polygon = shape(feature["geometry"])
        polygons[feature["properties"]["name"]] = affine_transform(
            polygon, [kx, 0, 0, ky, 0, -lat * ky]
        )
    centroids = []
    for group in groups:
        parts = [polygons[name] for name in group]
        area = sum(part.area for part in parts)
        centroids.append([sum(part.area * part.centroid.x for part in parts) / area,
                          sum(part.area * part.centroid.y for part in parts) / area])
    centroids = np.asarray(centroids)
    distances = np.linalg.norm(centroids[:, None] - centroids[None, :], axis=2)
    return names, centroids, distances, np.stack((counts_2001, counts_2011))


def conditional_destination_fit(counts, log_distance, mask):
    """Profile origin effects as conditional multinomial normalizers."""
    n = counts.shape[0]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), n))
    present = destination < n - 1
    design[np.arange(len(origin))[present], destination[present]] = 1.0
    design[:, -1] = -log_distance[mask]
    observed = counts[mask].astype(float)
    total = observed.sum()
    locations = [np.flatnonzero(origin == i) for i in range(n)]

    def evaluate(theta):
        value = 0.0
        gradient = np.zeros(n)
        hessian = np.zeros((n, n))
        for indices in locations:
            z = design[indices]
            y = observed[indices]
            eta = z @ theta
            log_denominator = logsumexp(eta)
            probabilities = np.exp(eta - log_denominator)
            row_total = y.sum()
            mean_design = probabilities @ z
            value += row_total * log_denominator - y @ eta
            gradient += row_total * mean_design - y @ z
            hessian += row_total * ((z.T * probabilities) @ z - np.outer(mean_design, mean_design))
        return value / total, gradient / total, hessian / total

    result = root(lambda v: evaluate(v)[1], np.zeros(n),
                  jac=lambda v: evaluate(v)[2], method="hybr",
                  options={"xtol": 1e-11, "maxfev": 500})
    max_gradient = float(np.max(np.abs(evaluate(result.x)[1])))
    if max_gradient > 1e-9:
        raise RuntimeError(f"destination fit did not converge: {result.message}, {max_gradient}")
    return float(result.x[-1]), max_gradient, bool(result.success)


def conditional_pair_fit(counts, log_distance, mask):
    """Profile a separate fixed effect for each directed two-year pair."""
    n = counts.shape[1]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), 2 * n))
    design[np.arange(len(origin)), origin] = 1.0
    present = destination < n - 1
    design[np.arange(len(origin))[present], n + destination[present]] = 1.0
    design[:, -1] = -log_distance[mask]
    old = counts[0][mask].astype(float)
    new = counts[1][mask].astype(float)
    trials = old + new
    total = trials.sum()

    def evaluate(theta):
        eta = design @ theta
        probability = expit(eta)
        value = np.sum(trials * np.logaddexp(0, eta) - new * eta) / total
        gradient = design.T @ (trials * probability - new) / total
        hessian = (design.T * (trials * probability * (1 - probability))) @ design / total
        return value, gradient, hessian

    result = root(lambda v: evaluate(v)[1], np.zeros(2 * n),
                  jac=lambda v: evaluate(v)[2], method="hybr",
                  options={"xtol": 1e-11, "maxfev": 500})
    max_gradient = float(np.max(np.abs(evaluate(result.x)[1])))
    if max_gradient > 1e-9:
        raise RuntimeError(f"pair fit did not converge: {result.message}, {max_gradient}")
    return float(result.x[-1]), max_gradient, bool(result.success)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    names, centroids, distances, counts = read_inputs(args.input_dir)
    log_distance = np.log(np.where(distances > 0, distances, 1.0))
    blocks = [np.arange(len(names))]
    for dimension in (0, 1, 0):
        blocks = [part for block in blocks
                  for part in np.split(block[np.argsort(centroids[block, dimension])], 2)]

    output = {
        "expected_sha256": EXPECTED,
        "zones": names,
        "count_totals_including_diagonal": counts.sum(axis=(1, 2)).tolist(),
        "distance_min_km": float(distances[distances > 0].min()),
        "distance_max_km": float(distances.max()),
        "blocks": [[names[i] for i in block] for block in blocks],
        "bands": [],
    }

    for low, high in ((2, 50), (5, 35), (8, 30), (5, 20), (15, 45)):
        full_mask = (distances >= low) & (distances <= high)

        def estimate(indices):
            x = log_distance[np.ix_(indices, indices)]
            mask = full_mask[np.ix_(indices, indices)]
            y = counts[:, indices][:, :, indices]
            first, grad1, success1 = conditional_destination_fit(y[0], x, mask)
            second, grad2, success2 = conditional_destination_fit(y[1], x, mask)
            change, grad3, success3 = conditional_pair_fit(y, x, mask)
            return {
                "values": [first, second, second - first, change],
                "max_normalized_gradient": max(grad1, grad2, grad3),
                "optimizer_success": [success1, success2, success3],
            }

        all_indices = np.arange(len(names))
        full = estimate(all_indices)
        nodes = [estimate(np.delete(all_indices, i)) for i in all_indices]
        deleted_blocks = [estimate(np.setdiff1d(all_indices, block)) for block in blocks]
        node_values = np.array([row["values"] for row in nodes])
        block_values = np.array([row["values"] for row in deleted_blocks])
        result = {
            "band_km": [low, high],
            "directed_cells": int(full_mask.sum()),
            "positive_cells_by_year": [(counts[t][full_mask] > 0).sum().item() for t in range(2)],
            "counts_by_year": counts[:, full_mask].sum(axis=1).tolist(),
            "full": full,
            "node_deletions": nodes,
            "block_deletions": deleted_blocks,
            "node_jackknife_se": (node_values.std(axis=0) * np.sqrt(len(nodes) - 1)).tolist(),
            "block_jackknife_se": (block_values.std(axis=0) * np.sqrt(len(blocks) - 1)).tolist(),
        }
        output["bands"].append(result)
        args.output.write_text(json.dumps(output, indent=2) + "\n")
        print(json.dumps({key: result[key] for key in ("band_km", "directed_cells",
                                                       "counts_by_year", "full",
                                                       "node_jackknife_se", "block_jackknife_se")}),
              flush=True)


if __name__ == "__main__":
    main()
