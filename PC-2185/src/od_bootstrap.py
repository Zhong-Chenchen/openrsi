#!/usr/bin/env python3
"""Calendar-day bootstrap for the OD fixed-effect gravity estimator."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from od_gravity import distance_grid, fit_gamma, load_day_counts, zone_centroids


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", type=Path, default=Path(".cache"))
    ap.add_argument("--zones", type=Path, default=Path("data/geo/taxi_zones/taxi_zones.shp"))
    ap.add_argument("--out", type=Path, default=Path("results/od_gamma_bootstrap.json"))
    ap.add_argument("--reps", type=int, default=99)
    ap.add_argument("--seed", type=int, default=2185)
    ap.add_argument("--months", nargs="+", type=int, default=[1])
    ap.add_argument("--years", nargs="+", type=int, default=list(range(2019, 2026)))
    args = ap.parse_args()
    if len(args.months) != 1:
        ap.error("choose exactly one month for the year-trend bootstrap")
    month = args.months[0]
    ids, coords = zone_centroids(args.zones)
    dist = distance_grid(coords)
    records = []
    for year in sorted(set(args.years)):
        path = args.raw_dir / f"yellow_tripdata_{year}-{month:02d}.parquet"
        day_counts, days = load_day_counts(path, ids, dist, year, month)
        rng = np.random.default_rng(args.seed + year)
        samples = np.empty(args.reps, dtype=float)
        for b in range(args.reps):
            idx = rng.integers(0, len(days), size=len(days))
            samples[b] = fit_gamma(day_counts[idx].sum(axis=0), dist)[0]
        rec = {"year": year, "month": month, "days": int(len(days)), "reps": args.reps,
               "gamma_day_bootstrap_median": float(np.median(samples)),
               "gamma_day_bootstrap_ci95": [float(np.quantile(samples, .025)), float(np.quantile(samples, .975))],
               "samples": [float(v) for v in samples]}
        records.append(rec)
        print(json.dumps(rec, sort_keys=True), flush=True)
    summary = {}
    if len(records) > 1:
        years = np.array([r["year"] for r in records], dtype=float)
        samp = np.array([r["samples"] for r in records], dtype=float)
        x = years - years.mean()
        slopes = samp.T @ x / np.sum(x * x)
        endpoint = samp[-1] - samp[0]
        summary = {"trend_slope_gamma_per_year_median_ci95": [float(np.median(slopes)), float(np.quantile(slopes,.025)), float(np.quantile(slopes,.975))],
                   "endpoint_delta_last_minus_first_median_ci95": [float(np.median(endpoint)), float(np.quantile(endpoint,.025)), float(np.quantile(endpoint,.975))]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"records": records, "summary": summary, "seed": args.seed}, indent=2) + "\n")


if __name__ == "__main__":
    main()
