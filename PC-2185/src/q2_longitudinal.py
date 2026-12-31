"""Quarterly and matched-month taxi fits with common support and paired day weights."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from margin_transport import comparison
from selection_common_support import common_margin_support, write_output
from temporal_bootstrap import PERIODS, describe, estimate_daily, fit, setup
from tlc_panel import SAMPLES, grid_path, read_panel
from validate_tlc_inputs import digest_file

YEARS = (2023, 2024, 2025)
MONTHS = (4, 5, 6)


def quarter_draws(year, reps, seed):
    """91 days = 13 weeks. Draw starts uniformly, with circular wraparound."""
    rng = np.random.default_rng([seed, year, 2, 91, 7])
    starts = rng.integers(91, size=(reps, 13))
    indices = (starts[:, :, None] + np.arange(7)) % 91
    counts = np.zeros((reps, 91), dtype=np.int16)
    np.add.at(counts, (np.arange(reps)[:, None], indices.reshape(reps, 91)), 1)
    assert np.all(counts.reshape(reps, 13, 7).sum(1) == 13)
    # Same layout as the monthly engine. In a 91-day quarter all weekdays
    # occur 13 times. The second deterministic contrast is April days 1–28.
    return np.vstack([np.ones((2, 91)), np.arange(91) < 28, counts])


def setup_quarter():
    ids, x, band, original, _, monthly = setup()
    extension = json.loads(Path("results/q2_panel.json").read_text())
    assert extension["complete"] and tuple(extension["samples"]) == SAMPLES
    cells = {period: y for period, y in zip(PERIODS, monthly)}
    for record in extension["records"]:
        period = record["year"], record["month"]
        assert digest_file(grid_path(*period)) == record["panel_sha256"]
        cube = read_panel(*period, ids).sum(1, dtype=np.int64)
        cube[:, ~band] = 0
        cells[period] = cube
    assert len(cells) == 20
    _, mask, rounds = common_margin_support(np.stack(list(cells.values())), band)
    assert not (mask & ~original).any()
    info = dict(origin_ids=ids[mask.any(1)].tolist(), destination_ids=ids[mask.any(0)].tolist(),
                cells=int(mask.sum()), extra_cells_removed=int((original & ~mask).sum()),
                pruning_rounds=rounds, periods=sorted(cells))
    return ids, x, mask, info, cells


def month_points(cells, mask, x):
    rows = []
    for y in YEARS:
        for m in MONTHS:
            for s, raw in zip(SAMPLES, cells[y, m]):
                grid = np.where(mask, raw, 0.).astype(float)
                gamma, err, margin, _ = fit(grid.sum(1), grid.sum(0), np.sum(grid*x), x, mask)
                rows.append(dict(year=y, month=m, sample=s, gamma=gamma, trips=int(grid.sum()),
                                 excluded=int(raw.sum()-grid.sum()), zeros=int((mask & (grid == 0)).sum()),
                                 score_error=err, margin_error=margin))
    return rows


def quarterly_summary(records, individual):
    gamma = {(r["year"], r["sample"]):
             np.r_[r["gamma"], r["weekday_standardized"], r["first_28_days"], r["samples"]]
             for r in records}
    points = {(r["year"], r["month"], r["sample"]):r["gamma"] for r in individual}
    result = {}
    for a, b in combinations(YEARS, 2):
        changes = {s: gamma[b, s] - gamma[a, s] for s in SAMPLES}
        months = {s: np.array([points[b, m, s] - points[a, m, s] for m in MONTHS])
                  for s in SAMPLES}
        for s in SAMPLES[1:]:
            changes[s+"_minus_filtered"] = changes[s] - changes["filtered"]
            months[s+"_minus_filtered"] = months[s] - months["filtered"]
        result[f"{a}_{b}"] = {s: {**describe(v), "month_changes":months[s].tolist(),
                                   "equal_month_change":float(months[s].mean())}
                              for s, v in changes.items()}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--seed", type=int, default=2185)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.reps < 2:
        ap.error("Need at least two replicates")
    ids, x, mask, support, cells = setup_quarter()
    scripts = ["q2_longitudinal", "tlc_panel", "temporal_bootstrap", "margin_transport", "pair_effects"]
    metadata = dict(support=support, reps=args.reps, seed=args.seed, block_days=7,
                    streams="[seed, year, 2, 91, 7]", sampling="13 circular blocks per quarter",
                    hashes={s:digest_file(Path(f"src/{s}.py")) for s in scripts},
                    inputs={s:digest_file(Path(f"results/{s}.json")) for s in ("q2_panel", "tlc_panel")})
    if args.out.exists():
        result = json.loads(args.out.read_text())
        if result["metadata"] != json.loads(json.dumps(metadata)):
            raise ValueError("Checkpoint differs from requested inputs")
    else:
        result = dict(metadata=metadata, months=month_points(cells, mask, x),
                      records=[], comparisons={}, complete=False)
    done = [(r["year"],r["sample"]) for r in result["records"]]
    assert done == [(y,s) for y in YEARS for s in SAMPLES][:len(done)]
    print("fixed cells",support["cells"],"extra loss",support["extra_cells_removed"],flush=True)
    for year in YEARS:
        if (year, SAMPLES[-1]) in done:
            continue
        daily = np.concatenate([read_panel(year, month, ids) for month in MONTHS], axis=1)
        assert daily.shape[1] == 91
        draws = quarter_draws(year, args.reps, args.seed)
        for s, cube in zip(SAMPLES, daily):
            if (year, s) in done:
                continue
            rec = estimate_daily(cube, x, mask, draws, s, year, None)
            assert abs(rec["gamma"] - rec["weekday_standardized"]) < 1e-8
            assert rec["trips"] == sum(r["trips"] for r in result["months"]
                                       if r["year"] == year and r["sample"] == s)
            result["records"].append(rec)
            write_output(args.out, result)
            print(datetime.now(timezone.utc).isoformat(), year, s, rec["trips"],rec["gamma"],flush=True)
        del cube, daily
    result["summary"] = quarterly_summary(result["records"], result["months"])
    for a, b in combinations(YEARS, 2):
        for period in (*MONTHS, "quarter"):
            label = f"{a}_{b}_{period}"
            if label in result["comparisons"]:
                continue
            selected = MONTHS if period == "quarter" else [period]
            cubes = np.stack([sum(cells[y, m] for m in selected) for y in (a,b)]).transpose(1,0,2,3)
            result["comparisons"][label] = comparison(cubes, SAMPLES, x, mask,None,False)["full"]
            write_output(args.out, result)
            print(datetime.now(timezone.utc).isoformat(), label,
                  result["comparisons"][label]["zero_or_separated_cells_lost"], flush=True)
    result["complete"] = True
    write_output(args.out, result)


if __name__ == "__main__":
    main()
