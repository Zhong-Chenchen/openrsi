"""Exact date-block refits of the doubly constrained NYC distance projection."""
from __future__ import annotations

import argparse
from calendar import monthrange
from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import time

import numpy as np
from scipy.optimize import brentq

from od_gravity import distance_grid, zone_centroids
from selection_common_support import common_margin_support, write_output
from tlc_panel import GEOMETRY, SAMPLES, grid_path, read_panel
from validate_tlc_inputs import digest_file

PERIODS = tuple((y, m) for y in range(2019, 2026) for m in (1, 4))
PANEL = Path("results/tlc_panel.json")


def setup():
    ids, coordinates = zone_centroids(GEOMETRY)
    distances = distance_grid(coordinates)
    band = (distances >= 1) & (distances <= 10)
    panel = json.loads(PANEL.read_text())
    assert panel["complete"] and tuple(panel["samples"]) == SAMPLES
    hashes = {(r["year"], r["month"]): r["panel_sha256"] for r in panel["records"]}
    if set(hashes) != set(PERIODS):
        raise ValueError("Incomplete monthly panel")
    monthly = []
    for y, m in PERIODS:
        if digest_file(grid_path(y, m)) != hashes[y, m]:
            raise ValueError(f"Panel archive hash mismatch for {y}-{m}")
        grid = read_panel(y, m, ids).sum(axis=1, dtype=np.int64)
        grid[:, ~band] = 0
        monthly.append(grid)
    monthly = np.stack(monthly)
    _, mask, rounds = common_margin_support(monthly, band)
    info = dict(cells=int(mask.sum()), pruning_rounds=rounds,
                origins=ids[mask.any(1)].tolist(), destinations=ids[mask.any(0)].tolist(),
                always_zero=int((mask & (monthly[:, 0].sum(0) == 0)).sum()),
                positive_in_all_primary=int((mask & (monthly[:, 0].min(0) > 0)).sum()))
    log_d = np.zeros_like(distances)
    log_d[band] = np.log(distances[band])
    return ids, log_d, band, mask, info, monthly


def balance(kernel, row, col, initial=None):
    """Scale a nonnegative kernel, allowing exact zero target margins."""
    v = col.copy() if initial is None else initial.copy()
    v[col == 0] = 0
    row_scale = np.maximum(row, 1)
    u = np.zeros_like(row)
    den = kernel @ v
    for step in range(1, 1001):
        np.divide(row, den, out=u, where=den > 0)
        den_col = kernel.T @ u
        np.divide(col, den_col, out=v, where=den_col > 0)
        den = kernel @ v
        if step % 3 == 0:
            resid = float(np.max(np.abs(u * den - row) / row_scale))
            if resid < 1e-10:
                if np.any((den_col <= 0) & (col > 0)):
                    raise ValueError("A positive column is unsupported")
                return u, v, resid, step
    raise RuntimeError(f"No convergence after {step} scaling steps: {resid}")


def fit(row, col, target, x, mask, guess=1.5):
    """Profile score uses only observed margins and the observed log-distance sum."""
    start = None
    steps = 0
    max_error = 0.0
    total = row.sum()
    if total <= 0 or not np.isclose(total, col.sum(), rtol=1e-12):
        raise ValueError("Inconsistent OD margins")

    def score(gamma):
        nonlocal start, steps, max_error
        base = np.exp(-gamma * x)
        base *= mask
        u, start, resid, n = balance(base, row, col, start)
        max_error = max(resid, max_error)
        steps += n
        return float((u @ ((base * x) @ start) - target) / total)

    lo, hi = guess - 0.12, guess + 0.12
    a, b = score(lo), score(hi)
    if a * b > 0:
        lo, hi = -3.0, 8.0
    gamma = brentq(score, lo, hi, xtol=2e-10)
    error = abs(score(gamma))
    if error > 1e-9:
        raise ValueError(f"Excessive log-distance score {error}")
    return gamma, error, max_error, steps


def weights(year, month, reps, block, seed):
    weekday, days = monthrange(year, month)
    wd = (weekday + np.arange(days)) % 7
    equal = days / (7 * np.bincount(wd)[wd])
    streams = np.random.SeedSequence([seed, year, month, block])
    rng = np.random.default_rng(streams)
    nblocks = (days + block - 1) // block
    starts = rng.integers(days, size=(reps, nblocks))
    selected = (starts[:, :, None] + np.arange(block)) % days
    selected = selected.reshape(reps, -1)[:, :days]
    counts = np.zeros((reps, days), dtype=np.int16)
    np.add.at(counts, (np.arange(reps)[:, None], selected), 1)
    assert np.all(counts.sum(1) == days)
    return np.vstack([np.ones(days), equal, np.arange(days) < 28, counts])


def estimate_daily(daily, x, mask, draws, name, year, month):
    # Use the full chosen support in every draw. A zero bootstrap margin has
    # zero fitted values on all incident edges in the extended likelihood.
    daily = np.where(mask, daily, 0)
    by_day = daily.sum((1, 2), dtype=np.int64)
    if np.any(by_day <= 0):
        raise ValueError("Missing pickup day")
    row_active = mask.any(1)
    col_active = mask.any(0)
    rows = draws @ daily.sum(2, dtype=np.int64)[:, row_active]
    cols = draws @ daily.sum(1, dtype=np.int64)[:, col_active]
    target = draws @ np.einsum("dij,ij->d", daily, x)
    sub = np.ix_(row_active, col_active)
    log_d, support = x[sub], mask[sub]
    fits = []
    for k, (r, c, t) in enumerate(zip(rows, cols, target)):
        guess = fits[0][0] if k else 1.5
        fits.append(fit(r, c, t, log_d, support, guess))
    gamma, residual, margin, steps = np.array(fits).T
    zero_rows = np.sum(rows[3:] == 0, axis=1)
    zero_cols = np.sum(cols[3:] == 0, axis=1)
    return dict(year=year, month=month, sample=name, trips=int(by_day.sum()), by_day=by_day.tolist(),
                zero_cells=int((mask & (daily.sum(0) == 0)).sum()),
                gamma=gamma[0], weekday_standardized=gamma[1], first_28_days=gamma[2],
                samples=gamma[3:].tolist(), max_abs_normalized_score=float(residual.max()),
                max_relative_row_residual=float(margin.max()), max_total_ipf_steps=int(steps.max()),
                zero_row_range=[int(zero_rows.min()), int(zero_rows.max())],
                zero_column_range=[int(zero_cols.min()), int(zero_cols.max())])


def describe(ests):
    low, median, high = np.quantile(ests[3:], [.025, .5, .975])
    return dict(point=ests[0], weekday_standardized=ests[1], first_28_days=ests[2],
                percentiles=[low, median, high], sd=float(np.std(ests[3:], ddof=1)))


def summarize(records):
    gamma = {(r["month"], r["sample"], r["year"]):
             np.array([r["gamma"], r["weekday_standardized"], r["first_28_days"], *r["samples"]])
             for r in records}
    result = {}
    years = np.arange(2019, 2026)
    centered = years - years.mean()
    pairs = [(y, y + 1) for y in range(2019, 2025)] + [(2019, 2023), (2023, 2025), (2019, 2025)]
    for month in (1, 4):
        series = {s: np.array([gamma[month, s, y] for y in years]) for s in SAMPLES}
        for s in SAMPLES[1:]:
            series[s + "_minus_filtered"] = series[s] - series["filtered"]
        output = {}
        for label, arr in series.items():
            changes = {f"{a}_{b}": describe(arr[b - 2019] - arr[a - 2019]) for a, b in pairs}
            output[label] = {"years": {int(y): describe(row) for y, row in zip(years, arr)},
                             "changes": changes, "slope": describe(centered @ arr / (centered @ centered))}
        result[str(month)] = output
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--block", type=int, default=7)
    ap.add_argument("--seed", type=int, default=2185)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--pilot", action="store_true", help="Only estimate April 2020 and 2025")
    args = ap.parse_args()
    if not 1 <= args.block <= 28 or args.reps < 2:
        ap.error("Need block in 1..28 and at least two draws")
    ids, x, _, mask, info, monthly = setup()
    periods = ((2020, 4), (2025, 4)) if args.pilot else PERIODS
    metadata = {"panel_sha256": digest_file(PANEL), "script_sha256": digest_file(Path(__file__)),
                "seed": args.seed, "block": args.block, "reps": args.reps, "pilot": args.pilot,
                "sampling": "circular blocks within month, shared across samples, separate across periods",
                "support": info}
    output = {"metadata": metadata, "records": [], "complete": False}
    if args.out.exists():
        output = json.loads(args.out.read_text())
        if output["metadata"] != metadata:
            raise ValueError("Checkpoint inputs changed, use a new output path")
    expected = [(y, m, s) for y, m in periods for s in SAMPLES]
    done = [(r["year"], r["month"], r["sample"]) for r in output["records"]]
    if done != expected[:len(done)]:
        raise ValueError("Bad checkpoint order")
    print("cells", info["cells"], "origins", len(info["origins"]), "destinations",
          len(info["destinations"]), "resume", len(done), flush=True)
    for year, month in periods:
        if (year, month, SAMPLES[-1]) in done:
            continue
        draws = weights(year, month, args.reps, args.block, args.seed)
        daily = read_panel(year, month, ids)
        for index, sample in enumerate(SAMPLES):
            if (year, month, sample) in done:
                continue
            start = time.monotonic()
            r = estimate_daily(daily[index], x, mask, draws, sample, year, month)
            baseline = monthly[PERIODS.index((year, month)), index]
            assert r["trips"] == baseline[mask].sum()
            r["excluded"] = int(baseline.sum() - r["trips"])
            output["records"].append(r)
            write_output(args.out, output)
            print(datetime.now(timezone.utc).isoformat(), year, month, sample,
                  f"gamma={r['gamma']:.9f}", f"seconds={time.monotonic()-start:.3f}",
                  f"peak_kib={resource.getrusage(0).ru_maxrss}", flush=True)
        del daily
    if not args.pilot:
        output["summary"] = summarize(output["records"])
    output["complete"] = True
    write_output(args.out, output)


if __name__ == "__main__":
    main()
