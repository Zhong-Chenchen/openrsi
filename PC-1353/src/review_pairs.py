"""Rebuild branch statistics from endpoints and review the tabulated paired estimates.

--extract requires the simulation caches. The default review works from the CSVs.
No estimator or geometry routines are imported from the simulation.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean, stdev

import numpy as np
from scipy.stats import t

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "branch_study"
DATA = ROOT / "results"
BLOCKS = DATA / "paired-trajectory" / "branch_blocks.csv"
SEEDS = range(135320, 135335)
PLACEMENTS = ("offsite", "lattice")
MODES = ("open", "isolated", "charge", "frozen")
DIAMETER = 4.5 / 13.46
BOX = math.sqrt(1400)


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def close(x, y, tol=1e-8):
    if abs(float(x) - float(y)) > tol or not math.isfinite(float(x) - float(y)):
        raise ValueError((x, y, tol))


def extract():
    rows = []
    for seed in SEEDS:
        for placement in PLACEMENTS:
            name = f"{placement}-{seed}"
            source = ROOT / ".private/runs/series" / name / "T0"
            positions = np.load(source / "positions.npy", mmap_mode="r")
            first = np.load(source / "equilibrated.npy")
            digest = hashlib.sha256(memoryview(positions).cast("B")).hexdigest()
            for mode in MODES:
                for chunk in ("series", "series_remaining"):
                    directory = STUDY / chunk / name / mode
                    record = json.loads((directory / "complete.json").read_text())
                    assert record["source_sha256"] == digest
                    assert (record["start"], record["seed"], record["mode"]) == (placement, seed, mode)
                    for stem in ("endpoints", "events", "stats"):
                        file = directory / (stem + ".npy")
                        assert hashlib.sha256(file.read_bytes()).hexdigest() == record[stem + "_sha256"]
                    endpoints = np.load(directory / "endpoints.npy")
                    events = np.load(directory / "events.npy")
                    stats = np.load(directory / "stats.npy")
                    if mode == "charge":
                        np.testing.assert_array_equal(events[:, 2] != 0, events[:, 4] != 0)
                        np.testing.assert_array_equal(stats[:, 0], stats[:, 8])
                    for i, block in enumerate(record["blocks"]):
                        start = positions[144*block - 1] if block else first
                        end = endpoints[i]
                        np.testing.assert_array_equal(start[:7], end[:7])
                        if mode == "open":
                            np.testing.assert_array_equal(end, positions[144*(block+1) - 1])
                        delta = start[7:, None, :] - start[None, :7, :]
                        delta -= BOX * np.rint(delta / BOX)
                        r2 = np.min(np.sum(delta**2, axis=-1), axis=1)
                        z = np.sum((end[7:] - start[7:])**2, axis=1) * (2 / DIAMETER)**2
                        row = dict(seed=seed, placement=placement, mode=mode, block=block,
                                   accepted=int(stats[i, 5]), vetoes=int(stats[i, 4]),
                                   jump2=float(stats[i, 7]))
                        for band, mask in (("near", r2 < (8*DIAMETER)**2), ("far", r2 > (24*DIAMETER)**2)):
                            row[band + "_n"] = int(mask.sum())
                            row[band + "_sum"] = math.fsum(z[mask])
                            close(mask.sum(), record["measure"][band + "_block_counts"][i])
                            close(row[band + "_sum"], record["measure"][band + "_block_sums"][i])
                        rows.append(row)
    with BLOCKS.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def interval(v):
    assert len(v) == 15
    avg = mean(v)
    half = t.isf(.025, 14) * stdev(v) / math.sqrt(15)
    return dict(mean=avg, t_low=avg-half, t_high=avg+half, positive=sum(x > 0 for x in v))


def check_interval(result, row):
    for key, value in result.items():
        close(value, row[key])


def branches():
    table = read(BLOCKS)
    assert len(table) == 15*2*4*16
    values = {}
    masks = {}
    for r in table:
        key = (int(r["seed"]), r["placement"], int(r["block"]))
        count = (int(r["near_n"]), int(r["far_n"]))
        assert masks.setdefault(key, count) == count
        values.setdefault((key[0], key[1], r["mode"]), []).append(r)
    per_map = {}
    for key, group in values.items():
        assert sorted(int(row["block"]) for row in group) == list(range(16))
        def pooled(band):
            return math.fsum(float(r[band+"_sum"]) for r in group) / sum(int(r[band+"_n"]) for r in group)
        per_map[key] = pooled("near") - pooled("far")
    paired = {}
    for mode in MODES:
        paired[mode] = [per_map[s, "offsite", mode] - per_map[s, "lattice", mode] for s in SEEDS]
    for a, b in (("open", "isolated"), ("open", "charge"), ("open", "frozen"),
                 ("isolated", "charge"), ("isolated", "frozen"), ("charge", "frozen")):
        paired[a+"_minus_"+b] = [x-y for x, y in zip(paired[a], paired[b])]
    estimates = {k: interval(v) for k, v in paired.items()}
    reported = {r["condition"]: r for r in read(STUDY / "summary_full.csv")
                if r["metric"] == "excess" and r["placement"] == "paired"}
    for key, other in (("open", "open"), ("frozen", "frozen"), ("isolated", "isolated"),
                       ("open_minus_frozen", "frozen_reduction"), ("open_minus_isolated", "isolated_reduction"),
                       ("isolated_minus_frozen", "frozen_vs_isolated")):
        check_interval(estimates[key], reported[other])
    attempts = 1393 * 36 * 16
    kinetics = {}
    for mode in MODES:
        group = [r for r in table if r["mode"] == mode]
        kinetics[mode] = {name: math.fsum(float(r[name]) for r in group) / (attempts*len(group))
                          for name in ("accepted", "vetoes", "jump2")}
    return dict(blocks=len(table), trials_per_mode=attempts*16*30, paired=estimates, rates=kinetics)


def dense():
    primary = {(int(r["seed"]), int(r["stage"]), r["start"]): r
               for r in read(DATA / "series-summary/primary.csv")}
    assert len(primary) == 60
    report = {(int(r["stage"]), r["metric"]): r for r in read(DATA / "paired-trajectory/summary.csv")}
    ratios = {(int(r["stage"]), r["event"]): r for r in read(DATA / "event-series-check/proportions.csv")}
    rows = read(DATA / "paired-trajectory/maps.csv")
    results = {}
    for stage, temp in enumerate(("cold", "warm")):
        selected = [r for r in rows if int(r["stage"]) == stage]
        assert sorted(int(r["seed"]) for r in selected) == list(SEEDS)
        for r in selected:
            v = {k: float(x) for k, x in r.items()}
            for mode in PLACEMENTS:
                data = primary[int(r["seed"]), stage, mode]
                close(v[mode+"_with_"+mode], float(data["near"]) - float(data["far"]))
            close(v["total"], v["offsite_with_offsite"] - v["lattice_with_lattice"])
            close(v["trajectory"] + v["relabel"], v["total"])
            close(v["trajectory"] - v["relabel"], v["offsite_with_lattice"] - v["lattice_with_offsite"])
            close(v["common"], v["offsite_common"] - v["lattice_common"])
            close(v["common"], v["coherent"] + v["relative"] + v["cross"])
        estimates = {}
        for field in ("total", "trajectory", "relabel", "common", "coherent", "relative", "cross"):
            estimates[field] = interval([float(r[field]) for r in selected])
            check_interval(estimates[field], report[stage, field])
        rows_event = read(DATA / ("event-series-" + temp) / "footprints.csv")
        for event in ("split", "split_tau", "unbinding_or_birth"):
            parts = {}
            for r in rows_event:
                if r["event"] != event:
                    continue
                seed, mode = int(r["seed"]), r["start"]
                far = float(primary[seed, stage, mode]["far"])
                mark = float(r["raw_diff"]) - far * (float(r["fraction_near"]) - float(r["fraction_far"]))
                close(mark, r["centered_diff"])
                parts[seed, mode] = mark
            paired = [parts[s, "offsite"] - parts[s, "lattice"] for s in SEEDS]
            share = mean(paired) / estimates["total"]["mean"]
            close(share, ratios[stage, event]["ratio"])
            estimates[event] = dict(**interval(paired), share=share)
        results[temp] = estimates
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="Re-read raw branch endpoints")
    if parser.parse_args().extract:
        extract()
    result = dict(branches=branches(), dense=dense())
    print(json.dumps(result, indent=2, allow_nan=False))
