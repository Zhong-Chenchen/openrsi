#!/usr/bin/env python3
"""Fit common-support London OD models using the existing fixed geography."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                 "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import brentq


ROOT = Path(__file__).resolve().parent
from fit_core import conditional_destination_fit, conditional_pair_fit


parser = argparse.ArgumentParser()
parser.add_argument("--analysis", type=Path, required=True,
                    help="external analysis.json containing fixed distances and populations")
parser.add_argument("--flows", type=Path, default=ROOT / "results/flows.json",
                    help="selected flow matrices, either packaged or rebuilt from sources")
parser.add_argument("--output", type=Path,
                    help="optional new file for the replayed results")
args = parser.parse_args()

ANALYSIS = args.analysis
REFERENCE = ROOT / "results/original_fits.json"
FLOWS = args.flows
VERIFY_SOURCE = ROOT / "fit_core.py"


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


data = json.loads(ANALYSIS.read_text())
reference = json.loads(REFERENCE.read_text())
flow_data = json.loads(FLOWS.read_text())
names = data["residence_names"]
work_names = data["workplace_names"]
if names != flow_data["residence_names"] or work_names != flow_data["workplace_names"]:
    raise ValueError("Analysis and common-support borough ordering differs")
home_index = {part: index for index, name in enumerate(names) for part in name.split(",")}
distance = np.asarray(data["distances_fixed_km"], dtype=float)
if distance.shape != (32, 32) or not np.allclose(distance, distance.T):
    raise ValueError("Unexpected fixed distance matrix")
distance_mask = (distance >= 2) & (distance <= 50)
if int(distance_mask.sum()) != 992 or np.any(np.diag(distance_mask)):
    raise ValueError("Unexpected 2–50 km distance support")
log_distance = np.log(np.where(distance > 0, distance, 1.0))
population = np.stack([np.asarray(data["population_all_ages"][year], dtype=np.int64)
                       for year in ("2011", "2021")])
blocks = [np.asarray(block, dtype=int) for block in data["residence_blocks_indices_zero_based"]]
if len(blocks) != 8 or sorted(np.concatenate(blocks).tolist()) != list(range(32)):
    raise ValueError("Unexpected eight geographic blocks")
labels = np.empty(32, dtype=int)
for block, members in enumerate(blocks):
    labels[members] = block
origin, other = np.where(np.triu(distance_mask, 1))
distance_x = log_distance[origin, other]
if len(origin) != 496:
    raise ValueError("Unexpected unordered residence-pair support")


def standard_errors(deletions, keys):
    errors = {}
    for key in keys:
        values = np.asarray([item[key] for item in deletions])
        errors[key] = float(np.sqrt(7 / 8 * ((values - values.mean()) ** 2).sum()))
    return errors


def flow_estimate(flows, indices):
    y = flows[:, indices][:, :, indices]
    x = log_distance[np.ix_(indices, indices)]
    mask = distance_mask[np.ix_(indices, indices)]
    if any(y[year][mask].sum() <= 0 for year in range(2)):
        raise ValueError("No counts in a flow fit")
    first = conditional_destination_fit(y[0], x, mask)
    second = conditional_destination_fit(y[1], x, mask)
    pair = conditional_pair_fit(y, x, mask)
    return {
        "gamma_2011": first[0], "gamma_2021": second[0],
        "delta_gamma_ppml": second[0] - first[0], "delta_gamma_pair": pair[0],
        "max_gradient": max(first[1], second[1], pair[1]),
        "optimizer_success": [first[2], second[2], pair[2]],
        "observed_counts": [int(y[year][mask].sum()) for year in range(2)],
        "directed_cells": int(mask.sum()),
        "positive_cells": [int((y[year][mask] > 0).sum()) for year in range(2)],
        "zero_in_both_years": int(((y[0][mask] + y[1][mask]) == 0).sum()),
    }


def flow_result(flows):
    indices = np.arange(32)
    full = flow_estimate(flows, indices)
    deletions = [flow_estimate(flows, np.setdiff1d(indices, block)) for block in blocks]
    return {"full": full, "residence_block_deletions": deletions,
            "jackknife_se": standard_errors(deletions, ("delta_gamma_ppml", "delta_gamma_pair"))}


def gamma(x, exposure, outcome):
    if np.any(exposure <= 0) or outcome.sum() <= 0:
        raise ValueError("Invalid opportunity-model exposure or outcome")
    target = float(outcome @ x / outcome.sum())

    def score(value):
        weights = exposure * np.exp(-value * x)
        return float(weights @ x / weights.sum()) - target

    value = brentq(score, -5, 5, xtol=1e-13)
    if abs(score(value)) >= 1e-11:
        raise ValueError("Opportunity fit failed to converge")
    return float(value)


def opportunity_estimate(flows, keep):
    i, j, x = origin[keep], other[keep], distance_x[keep]
    years = []
    for year in range(2):
        workers = flows[year].sum(axis=1)
        outcome = (flows[year, i] * flows[year, j]).sum(axis=1)
        years.append({"gamma_resident": gamma(x, population[year, i] * population[year, j], outcome),
                      "gamma_worker": gamma(x, workers[i] * workers[j], outcome),
                      "selected_workers": int(workers.sum()),
                      "same_work_area_pairs": int(outcome.sum()),
                      "positive_outcome_residence_pairs": int((outcome > 0).sum())})
    return {"years": years,
            "delta_resident": years[1]["gamma_resident"] - years[0]["gamma_resident"],
            "delta_worker": years[1]["gamma_worker"] - years[0]["gamma_worker"]}


def opportunity_result(flows):
    full = opportunity_estimate(flows, np.ones(len(origin), dtype=bool))
    deletions = [opportunity_estimate(flows, (labels[origin] != block) & (labels[other] != block))
                 for block in range(8)]
    return {"full": full, "residence_block_deletions": deletions,
            "jackknife_se": standard_errors(deletions, ("delta_resident", "delta_worker"))}


def get_matrices(scenario):
    if scenario == "full":
        arrays = [flow_data["years"][year]["full"]["selected_32_by_33"] for year in ("2011", "2021")]
    else:
        arrays = [flow_data["years"][year]["scenarios"][scenario]["selected_32_by_33"]
                  for year in ("2011", "2021")]
    flows33 = np.stack([np.asarray(array, dtype=np.int64) for array in arrays])
    if flows33.shape != (2, 32, 33):
        raise ValueError(f"Unexpected selected flow shape for {scenario}")
    flows32 = np.zeros((2, 32, 32), dtype=np.int64)
    for index, workplace in enumerate(work_names):
        flows32[:, :, home_index[workplace]] += flows33[:, :, index]
    if np.any(np.diagonal(flows32, axis1=1, axis2=2)):
        raise ValueError(f"Nonzero within-area flows for {scenario}")
    return flows33, flows32


def fit(scenario):
    flows33, flows32 = get_matrices(scenario)
    return {"commuting_16_plus": flow_result(flows32),
            "opportunity_split_33_workplaces_16_plus": opportunity_result(flows33),
            "opportunity_merged_32_workplaces_16_plus": opportunity_result(flows32)}


def compare_reference(actual, expected, location="reference"):
    if isinstance(expected, dict):
        for key, value in expected.items():
            compare_reference(actual[key], value, f"{location}.{key}")
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f"Reference list length mismatch at {location}")
        for index, value in enumerate(expected):
            compare_reference(actual[index], value, f"{location}[{index}]")
    elif isinstance(expected, bool):
        if actual != expected:
            raise ValueError(f"Reference boolean mismatch at {location}")
    elif isinstance(expected, (int, float)):
        if not np.isclose(actual, expected, atol=1e-9, rtol=1e-9):
            raise ValueError(f"Reference mismatch at {location}: {actual} versus {expected}")
    elif actual != expected:
        raise ValueError(f"Reference mismatch at {location}")


results = {}
results["full"] = fit("full")
for key in ("commuting_16_plus", "opportunity_split_33_workplaces_16_plus",
            "opportunity_merged_32_workplaces_16_plus"):
    compare_reference(results["full"][key], reference[key], key)
for scenario in ("common_stable", "iou_ge_0_90", "iou_ge_0_95"):
    results[scenario] = fit(scenario)
expected = json.loads((ROOT / "results/fits.json").read_text())
compare_reference(results, expected["scenarios"], "saved_common_support_fits")

payload = {
    "description": "2011–2021 London 16+ common-MSOA support sensitivity with fixed distances",
    "notes": ["Both residence and workplace MSOAs are restricted to each support.",
              "The IoU thresholds were selected after inspecting geometry and use different polygon representations.",
              "Resident opportunity exposure uses whole-borough all-age population, not common-MSOA population.",
              "Worker opportunity exposure uses the selected cross-residence-area workers.",
              "For opportunity-model block deletions, workplaces and worker totals remain fixed, as in the reference.",
              "2021 is a pandemic-period cross-section and the table includes ages 75+ in both years."],
    "source_sha256": {"analysis_json": sha256(ANALYSIS), "reference_fits": sha256(REFERENCE),
                      "flow_matrices": sha256(FLOWS), "reference_fit_source": sha256(VERIFY_SOURCE)},
    "checks": {"full_results_match_reference_including_all_block_deletions": True,
               "reference_comparison_tolerance": 1e-9,
               "distance_mask_directed_cells": int(distance_mask.sum()),
               "distance_mask_unordered_residence_pairs": len(origin)},
    "scenarios": results,
}
if args.output is not None:
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")
print(json.dumps({name: {key: {"full": result["full"], "jackknife_se": result["jackknife_se"]}
                         for key, result in value.items()}
                  for name, value in results.items()}, indent=2))
