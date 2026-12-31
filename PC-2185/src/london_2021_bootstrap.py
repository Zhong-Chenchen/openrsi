"""Paired spatial-block sensitivity for the 2011–2021 common-MSOA comparison."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from dual_fit import conditional_pair, count_projection
from london_2021_recheck import mean_distance_gamma


ROOT = Path("work/d_comparison/london2021")


def digest(path):
    value = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def inputs():
    sources = [ROOT / "review/inputs/analysis.json", ROOT / "common_msoa/results/flows.json",
               Path("results/london_2021_recheck.json"), Path("src/dual_fit.py"),
               Path("src/london_2021_recheck.py"),
               Path(__file__).resolve().relative_to(Path.cwd().resolve())]
    analysis = json.loads(sources[0].read_text())
    flow_data = json.loads(sources[1].read_text())
    point = json.loads(sources[2].read_text())["scenarios"]["common_stable"]["point"]
    residence = analysis["residence_names"]
    workplace = analysis["workplace_names"]
    area_index = {part: index for index, name in enumerate(residence) for part in name.split(",")}
    transform = np.zeros((33, 32), dtype=np.int64)
    for index, name in enumerate(workplace):
        transform[index, area_index[name]] = 1
    split = np.stack([np.asarray(flow_data["years"][year]["scenarios"]["common_stable"]
                                 ["selected_32_by_33"], dtype=np.int64)
                      for year in ("2011", "2021")])
    merged = split @ transform
    assert split.shape == (2, 32, 33) and not np.diagonal(merged, axis1=1, axis2=2).any()
    distance = np.asarray(analysis["distances_fixed_km"])
    band = (distance >= 2) & (distance <= 50)
    log_distance = np.log(np.where(band, distance, 1))
    populations = np.stack([analysis["population_all_ages"][year]
                            for year in ("2011", "2021")]).astype(np.int64)
    labels = np.empty(32, dtype=int)
    for label, block in enumerate(analysis["residence_blocks_indices_zero_based"]):
        labels[block] = label
    assert np.bincount(labels).tolist() == [4] * 8
    first, second = np.where(np.triu(band, 1))
    assert len(first) == 496
    quantities = []
    for matrix in (split, merged):
        outcomes, exposures = [], []
        for year in range(2):
            workers = matrix[year].sum(axis=1)
            outcomes.append((matrix[year, first] * matrix[year, second]).sum(axis=1))
            exposures.append((populations[year, first] * populations[year, second],
                              workers[first] * workers[second]))
        quantities.append((np.asarray(outcomes), np.asarray(exposures)))
    return merged, band, log_distance, labels, first, second, quantities, point, sources


def estimate(draw, data):
    merged, band, x, labels, first, second, quantities = data[:7]
    multiplicity = np.bincount(draw, minlength=8)
    node_weights = multiplicity[labels]
    cell_weights = node_weights[:, None] * node_weights[None, :]
    mask = band & (cell_weights > 0)
    weighted = merged * cell_weights
    separate = [count_projection(weighted[year], x, mask)[0] for year in range(2)]
    paired = conditional_pair(weighted, x, mask)[0]
    values = [separate[1]["coef"][0] - separate[0]["coef"][0], paired["coef"][0]]
    pair_weights = node_weights[first] * node_weights[second]
    for outcomes, exposures in quantities:
        gamma = np.empty((2, 2))
        for year in range(2):
            for denominator in range(2):
                gamma[year, denominator] = mean_distance_gamma(
                    x[first, second], exposures[year, denominator] * pair_weights,
                    outcomes[year] * pair_weights)
        values.extend((gamma[1] - gamma[0]).tolist())
    return {"values": [float(value) for value in values],
            "max_score": max(fit["score"] for fit in (*separate, paired)),
            "max_margin_error": max(fit["margin_error"] for fit in (*separate, paired)),
            "retained_cells": int(mask.sum())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draws", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--reps", type=int, default=500)
    parser.add_argument("--seed", type=int, default=218502)
    args = parser.parse_args()
    assert 1 <= args.reps <= 1000
    data = inputs()
    point, sources = data[7:]
    header = {"type": "metadata", "reps": args.reps, "seed": args.seed,
              "support": "common_stable", "block_count": 8, "draws_per_replicate": 8,
              "sources_sha256": {str(path): digest(path) for path in sources}}
    samples = np.random.default_rng(args.seed).integers(0, 8, size=(args.reps, 8))
    if args.draws.exists():
        with args.draws.open() as stream:
            lines = stream.readlines()
        if any(not line.endswith("\n") for line in lines):
            raise ValueError("Journal has an incomplete line; preserve it and resume from a verified copy.")
        records = [json.loads(line) for line in lines]
        if records[0] != header:
            raise ValueError("Existing journal metadata differs from this run")
        completed = records[1:]
        for index, row in enumerate(completed):
            assert row["index"] == index and row["draw"] == samples[index].tolist()
    else:
        with args.draws.open("x") as stream:
            stream.write(json.dumps(header, allow_nan=False) + "\n")
        completed = []
    with args.draws.open("a") as stream:
        for index in range(len(completed), args.reps):
            draw = samples[index]
            record = {"index": index, "draw": draw.tolist()}
            try:
                record["result"] = estimate(draw, data)
                record["status"] = "ok"
            except (ArithmeticError, ValueError, np.linalg.LinAlgError) as error:
                record["status"] = "failed"
                record["error"] = {"type": type(error).__name__, "message": str(error)}
            stream.write(json.dumps(record, allow_nan=False) + "\n")
            stream.flush()
            completed.append(record)
    good = [row["result"]["values"] for row in completed if row["status"] == "ok"]
    values = np.asarray(good)
    result = {"complete": len(completed) == args.reps, "metadata": header,
              "point": point, "valid": len(good), "failures": [row for row in completed if row["status"] != "ok"],
              "draws_sha256": digest(args.draws)}
    if good:
        result["quantiles_025_50_975"] = np.percentile(values, (2.5, 50, 97.5), axis=0).tolist()
        result["positive"] = (values > 0).sum(axis=0).tolist()
        result["negative"] = (values < 0).sum(axis=0).tolist()
        result["max_score"] = max(row["result"]["max_score"] for row in completed if row["status"] == "ok")
    with args.summary.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("completed", len(completed), "valid", len(good), "failed", len(result["failures"]))


if __name__ == "__main__":
    main()
