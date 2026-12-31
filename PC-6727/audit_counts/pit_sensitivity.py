"""Seed sensitivity of the randomized discrete PIT diagnostics.

This reads the already saved best parameters and never refits.  The random
uniform is the standard randomized PIT device for a discrete observation.  The
scan checks numerical sensitivity of descriptive Moran statistics, not an
empirical simulation test.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_americas import brazil  # noqa: E402
from counts import SpatialCounts  # noqa: E402

OUT = ROOT / "audit_counts"


def moran(value, xyz, k):
    idx = cKDTree(xyz).query(xyz, k=k + 1, workers=1)[1][:, 1:]
    z = value - value.mean()
    return float((z * z[idx].mean(axis=1)).sum() / (z @ z))


def main():
    data, _ = brazil()
    rows = list(csv.DictReader((OUT / "fits.csv").open()))
    params = {
        r["variant"]: np.array(json.loads(r["p"]))
        for r in rows if r["model"] == "spatial"
    }
    variants = [
        ("aids_full_join_zero", "aids", np.ones(len(data["pop"]), dtype=bool)),
        ("aids_recorded_rows", "aids", data["in_file"]),
        ("aids_positive_only", "aids", data["aids"] > 0),
        ("external_full_join", "ext", np.ones(len(data["pop"]), dtype=bool)),
        ("external_positive_only", "ext", data["ext"] > 0),
    ]
    output = []
    summaries = []
    for name, field, take in variants:
        model = SpatialCounts(data["pop"][take], data[field][take], data["coordinates"][take])
        left, delta, _ = model.likelihood(params[name], scores=True)
        values = []
        for seed in range(6727600, 6727620):
            u = left + np.random.default_rng(seed).random(model.n) * delta
            eps = stats.norm.ppf(np.clip(u, 1e-12, 1. - 1e-12))
            row = {"variant": name, "mode": "randomized", "seed": seed,
                   "pit_mean": float(u.mean()), "eps_mean": float(eps.mean()),
                   "eps_sd": float(eps.std())}
            for k in (1, 4, 8, 16):
                row[f"I{k}"] = moran(eps, model.xyz, k)
                row[f"I{k}_squared"] = moran(eps ** 2, model.xyz, k)
            output.append(row)
            values.append(row)
        mid = left + .5 * delta
        meps = stats.norm.ppf(np.clip(mid, 1e-12, 1. - 1e-12))
        midrow = {"variant": name, "mode": "midpoint", "seed": "",
                  "pit_mean": float(mid.mean()), "eps_mean": float(meps.mean()),
                  "eps_sd": float(meps.std())}
        for k in (1, 4, 8, 16):
            midrow[f"I{k}"] = moran(meps, model.xyz, k)
            midrow[f"I{k}_squared"] = moran(meps ** 2, model.xyz, k)
        output.append(midrow)
        summaries.append({
            "variant": name,
            "randomized_seeds": 20,
            "I16_min": min(row["I16"] for row in values),
            "I16_max": max(row["I16"] for row in values),
            "I16_squared_min": min(row["I16_squared"] for row in values),
            "I16_squared_max": max(row["I16_squared"] for row in values),
            "pit_mean_min": min(row["pit_mean"] for row in values),
            "pit_mean_max": max(row["pit_mean"] for row in values),
        })
    fields = list(output[0])
    with (OUT / "pit_seed_sensitivity.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    (OUT / "pit_seed_summary.json").write_text(json.dumps(summaries, indent=2) + "\n")
    with (OUT / "log.md").open("a") as handle:
        handle.write("2026-12-30T04:12:00Z UTC | GPT-6.1 Terra ultra | PIT seed sensitivity\n")
        handle.write("Scanned 20 randomized-PIT seeds per fitted variant and added midpoint PIT rows. This checks randomization sensitivity only and does not add simulated empirical evidence.\n")


if __name__ == "__main__":
    main()
