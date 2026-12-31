"""Evaluate the ordered conditional likelihood under fixed row permutations."""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_americas import brazil  # noqa: E402
from counts import Layer, SpatialCounts, ordered_neighbors  # noqa: E402
from spatial import sphere  # noqa: E402

OUT = ROOT / "audit_counts"


def permuted_model(x, y, coords, perm):
    """Construct the same class fields after an arbitrary fixed permutation."""
    obj = object.__new__(SpatialCounts)
    obj.x = np.asarray(x, float)[perm]
    obj.y = np.asarray(y, float)[perm]
    obj.xyz = sphere(np.asarray(coords, float)[perm])
    obj.center = np.log(x).mean()
    obj.t = np.log(obj.x) - obj.center
    obj.n = len(obj.x)
    obj.pos = obj.y > 0
    obj.status = Layer(*ordered_neighbors(obj.xyz, 8))
    obj.amount = Layer(*ordered_neighbors(obj.xyz[obj.pos], 8))
    obj.bounds = [(-10., 10.), (.1, 2.2), (-4., 7.), (-1.5, 1.5),
                  (0., 24.), (0., 24.), (np.log(1.), np.log(2500.))]
    return obj


def main():
    data, _ = brazil()
    fits = list(csv.DictReader((OUT / "fits.csv").open()))
    params = {r["variant"]: np.array(json.loads(r["p"]))
              for r in fits if r["model"] == "spatial"}
    variants = [
        ("aids_full_join_zero", "aids", np.ones(len(data["pop"]), dtype=bool)),
        ("aids_recorded_rows", "aids", data["in_file"]),
        ("external_full_join", "ext", np.ones(len(data["pop"]), dtype=bool)),
    ]
    rows = []
    for name, field, take in variants:
        x, y, coords = data["pop"][take], data[field][take], data["coordinates"][take]
        identity = np.arange(len(x))
        permutations = [("ascending_x", np.argsort(x, kind="stable")),
                        ("descending_x", np.argsort(-x, kind="stable"))]
        rng = np.random.default_rng(6727700)
        for j in range(10):
            permutations.append((f"random_{j:02d}", rng.permutation(len(x))))
        baseline = None
        for label, perm in permutations:
            model = permuted_model(x, y, coords, perm)
            total = float(sum(model.likelihood(params[name])))
            if label == "ascending_x":
                baseline = total
            rows.append({
                "variant": name,
                "order": label,
                "seed": 6727700 if label.startswith("random_") else "",
                "loglik_total": total,
                "delta_vs_ascending": "" if baseline is None else total - baseline,
            })
    with (OUT / "order_sensitivity.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (OUT / "log.md").open("a") as handle:
        handle.write("2026-12-30T04:20:00Z UTC | GPT-6.1 Terra ultra | arbitrary order sensitivity\n")
        handle.write("Evaluated ascending, descending and ten fixed random row permutations at the saved parameters without refitting; see order_sensitivity.csv.\n")


if __name__ == "__main__":
    main()
