"""Audit the shared support, bootstrap draws and earlier point estimates with a different solver."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from independent_audit import fit_conditional, make_distance_grid
from tlc_panel import GEOMETRY, SAMPLES, read_panel


def verify_summary(saved, vectors):
    # Compare all reported interval endpoints, dates and OLS trends to direct calculations.
    errors = []
    for month in (1, 4):
        for sample, items in saved[str(month)].items():
            key = sample.removesuffix("_minus_filtered")
            arr = np.stack([vectors[year, month, key] for year in range(2019, 2026)])
            if sample != key:
                arr -= np.stack([vectors[year, month, "filtered"] for year in range(2019, 2026)])
            tests = [(v, arr[int(k)-2019]) for k, v in items["years"].items()]
            for label, value in items["changes"].items():
                a, b = map(int, label.split("_"))
                tests.append((value, arr[b-2019] - arr[a-2019]))
            X = np.column_stack((np.ones(len(arr)), np.arange(len(arr), dtype=float)))
            coef = np.linalg.lstsq(X, arr, rcond=None)[0]
            tests.append((items["slope"], coef[1]))
            for report, values in tests:
                expected = np.r_[values[:3], np.percentile(values[3:], [2.5, 50., 97.5]),
                                 np.std(values[3:], ddof=1)]
                found = np.r_[report["point"], report["weekday_standardized"], report["first_28_days"],
                              report["percentiles"], report["sd"]]
                errors.append(float(np.max(np.abs(found - expected))))
    assert len(errors) == 170 and max(errors) < 1e-12
    return len(errors), max(errors)


def check_fit(matrix, x, grid, gamma):
    result = fit_conditional(matrix, x, grid)
    diff = float(result["gamma"] - gamma)
    if not result["converged"] or abs(diff) > 2e-7:
        raise ValueError(f"independent comparison failed: {diff}, {result}")
    return diff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=Path("results/temporal_7d.json"))
    ap.add_argument("--out", type=Path, default=Path("results/temporal_7d_check.json"))
    args = ap.parse_args()
    report = json.loads(args.source.read_text())
    cfg = report["metadata"]
    assert report["complete"] and len(report["records"]) == 42
    ids, x, band = make_distance_grid(GEOMETRY)
    matrices = {}
    periods = [(y, m) for m in (1, 4) for y in range(2019, 2026)]
    for y, m in periods:
        months = read_panel(y, m, ids).sum(1, dtype=np.int64)
        for label, mat in zip(SAMPLES, months):
            matrices[y, m, label] = np.where(band, mat, 0)
    # Work from strict samples alone. Nesting implies the same fixed point as 42 grids.
    mask = band.copy()
    for _ in range(len(ids) * 2):
        previous = mask.copy()
        for y, m in periods:
            z = matrices[y, m, "filtered"] * mask
            mask &= (z.sum(1) > 0)[:, None] & (z.sum(0) > 0)[None, :]
        if np.array_equal(previous, mask):
            break
    assert int(mask.sum()) == cfg["support"]["cells"]
    assert ids[mask.any(1)].tolist() == cfg["support"]["origins"]
    assert ids[mask.any(0)].tolist() == cfg["support"]["destinations"]
    vectors = {(r["year"], r["month"], r["sample"]):
               np.r_[r["gamma"], r["weekday_standardized"], r["first_28_days"], r["samples"]]
               for r in report["records"]}
    assert len(vectors) == 42
    for a in vectors.values():
        assert len(a) == cfg["reps"] + 3 and np.all(np.isfinite(a))
    n_summaries, summary_error = verify_summary(report["summary"], vectors)
    checks = []
    for y, m in periods:
        daily = read_panel(y, m, ids)
        length = daily.shape[1]
        rng = np.random.default_rng([cfg["seed"], y, m, cfg["block"]])
        width = cfg["block"]
        starts = rng.integers(0, length, (cfg["reps"], (length-1)//width+1))
        for index, label in enumerate(SAMPLES):
            saved = vectors[y, m, label]
            base = check_fit(matrices[y, m, label], x, mask, saved[0])
            draws = []
            for rep in (0, cfg["reps"] - 1):
                dates = [(s + t) % length for s in starts[rep] for t in range(width)][:length]
                grid = daily[index, dates].sum(0, dtype=np.int64)
                draws.append(check_fit(grid, x, mask, saved[rep + 3]))
            checks.append(dict(year=y, month=m, sample=label, point_diff=base, replicate_diffs=draws))
        print(y, m, "checked 3 point fits and 6 replicate fits", flush=True)
    april = json.loads(Path("results/selection_common_support.json").read_text())
    support = (band & np.isin(ids, april["common_support"]["origin_location_ids"])[:, None]
               & np.isin(ids, april["common_support"]["destination_location_ids"])[None, :])
    prior = []
    for r in april["records"]:
        key = r["year"], 4, r["sample"]
        # Refit on the inherited nine-way support with a separate profile-score calculation.
        from temporal_bootstrap import fit
        z = np.where(support, matrices[key], 0.).astype(float)
        # The archived estimates are in (1.30, 1.54). Avoid an unnecessary
        # evaluation at gamma=8 where scaling this sparse grid is ill-conditioned.
        g = fit(z.sum(1), z.sum(0), np.sum(z*x), x, support, guess=1.42)[0]
        prior.append(float(g - r["common_support"]["gamma"]))
    assert max(map(abs, prior)) < 2e-7
    output = dict(complete=True, support_cells=int(mask.sum()), summary_count=n_summaries,
                  max_summary_error=summary_error, prior_april_errors=prior,
                  point_fits=len(checks), bootstrap_indices=[0, cfg["reps"] - 1],
                  max_abs_point_difference=max(abs(r["point_diff"]) for r in checks),
                  max_abs_replicate_difference=max(abs(d) for r in checks for d in r["replicate_diffs"]),
                  checks=checks)
    args.out.write_text(json.dumps(output, indent=2) + "\n")
    print({k: v for k, v in output.items() if k != "checks"}, flush=True)


if __name__ == "__main__":
    main()
