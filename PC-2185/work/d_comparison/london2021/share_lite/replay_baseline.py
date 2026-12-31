#!/usr/bin/env python3
"""Replay the 2011–2021 London fits from the packaged aggregate inputs."""

import argparse
import json
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                 "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import brentq, root
from scipy.special import expit, logsumexp


ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--analysis", type=Path, required=True,
                    help="external analysis.json containing fixed distances and populations")
parser.add_argument("--output-dir", type=Path,
                    help="optional directory for replayed summaries and coefficient vectors")
args = parser.parse_args()
data = json.loads(args.analysis.read_text())
expected = json.loads((ROOT / "results/original_fits.json").read_text())
names = data["residence_names"]
work_names = data["workplace_names"]
home_index = {part: index for index, name in enumerate(names) for part in name.split(",")}
flows33 = np.stack([np.asarray(data["selected_cross_area_32_by_33"][year], dtype=np.int64)
                    for year in ("2011", "2021")])
flows32 = np.zeros((2, 32, 32), dtype=np.int64)
for index, workplace in enumerate(work_names):
    flows32[:, :, home_index[workplace]] += flows33[:, :, index]
distance = np.asarray(data["distances_fixed_km"], dtype=float)
mask_all = (distance >= 2) & (distance <= 50)
log_distance = np.log(np.where(distance > 0, distance, 1.0))
population = np.stack([np.asarray(data["population_all_ages"][year], dtype=np.int64)
                       for year in ("2011", "2021")])
blocks = [np.asarray(block, dtype=int) for block in data["residence_blocks_indices_zero_based"]]


def destination_fit(counts, x, mask):
    n = counts.shape[0]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), n))
    present = destination < n - 1
    design[np.arange(len(origin))[present], destination[present]] = 1.0
    design[:, -1] = -x[mask]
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

    result = root(lambda value: evaluate(value)[1], np.zeros(n),
                  jac=lambda value: evaluate(value)[2], method="hybr",
                  options={"xtol": 1e-11, "maxfev": 500})
    gradient = float(np.max(np.abs(evaluate(result.x)[1])))
    if gradient > 1e-9:
        raise ValueError(f"Destination fit failed to converge: {gradient}")
    destination_effects = np.append(result.x[:-1], 0.0)
    origin_effects = []
    for i in range(n):
        eligible = np.flatnonzero(mask[i])
        denominator = logsumexp(destination_effects[eligible] - result.x[-1] * x[i, eligible])
        origin_effects.append(float(np.log(counts[i, eligible].sum()) - denominator))
    return {"gamma": float(result.x[-1]), "origin_effects": origin_effects,
            "destination_effects": destination_effects.tolist(),
            "max_gradient": gradient, "optimizer_success": bool(result.success)}


def pair_fit(counts, x, mask):
    n = counts.shape[1]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), 2 * n))
    design[np.arange(len(origin)), origin] = 1.0
    present = destination < n - 1
    design[np.arange(len(origin))[present], n + destination[present]] = 1.0
    design[:, -1] = -x[mask]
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

    result = root(lambda value: evaluate(value)[1], np.zeros(2 * n),
                  jac=lambda value: evaluate(value)[2], method="hybr",
                  options={"xtol": 1e-11, "maxfev": 500})
    gradient = float(np.max(np.abs(evaluate(result.x)[1])))
    if gradient > 1e-9:
        raise ValueError(f"Pair fit failed to converge: {gradient}")
    return {"delta_gamma": float(result.x[-1]),
            "origin_year_change_effects": result.x[:n].tolist(),
            "destination_year_change_effects": np.append(result.x[n:-1], 0.0).tolist(),
            "max_gradient": gradient, "optimizer_success": bool(result.success)}


def flow_estimate(indices):
    y = flows32[:, indices][:, :, indices]
    x = log_distance[np.ix_(indices, indices)]
    mask = mask_all[np.ix_(indices, indices)]
    first = destination_fit(y[0], x, mask)
    second = destination_fit(y[1], x, mask)
    pair = pair_fit(y, x, mask)
    return {"summary": {"gamma_2011": first["gamma"], "gamma_2021": second["gamma"],
                        "delta_gamma_ppml": second["gamma"] - first["gamma"],
                        "delta_gamma_pair": pair["delta_gamma"],
                        "observed_counts": [int(y[t][mask].sum()) for t in range(2)]},
            "coefficients": {"zone_order": [names[index] for index in indices],
                             "reference_destination": names[indices[-1]],
                             "2011": first, "2021": second, "directed_pair_change": pair},
            "support": {"directed_cells": int(mask.sum()),
                        "positive_cells": [int((y[t][mask] > 0).sum()) for t in range(2)],
                        "zero_in_both_years": int(((y[0][mask] + y[1][mask]) == 0).sum())}}


def jackknife(deletions, keys):
    result = {}
    for key in keys:
        values = np.array([item[key] for item in deletions])
        result[key] = float(np.sqrt(7 / 8 * ((values - values.mean()) ** 2).sum()))
    return result


all_indices = np.arange(32)
full_flow = flow_estimate(all_indices)
deleted_flow = [flow_estimate(np.setdiff1d(all_indices, block)) for block in blocks]
flow_summaries = [item["summary"] for item in deleted_flow]
flow_result = {"full": full_flow["summary"], "residence_block_deletions": flow_summaries,
               "jackknife_se": jackknife(flow_summaries, ("delta_gamma_ppml", "delta_gamma_pair"))}
origin, other = np.where(np.triu(mask_all, 1))
distance_x = log_distance[origin, other]
labels = np.empty(32, dtype=int)
for block, members in enumerate(blocks):
    labels[members] = block


def gamma(x, exposure, outcome):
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
                      "same_work_area_pairs": int(outcome.sum())})
    return {"years": years,
            "delta_resident": years[1]["gamma_resident"] - years[0]["gamma_resident"],
            "delta_worker": years[1]["gamma_worker"] - years[0]["gamma_worker"]}


def opportunity_result(flows):
    full = opportunity_estimate(flows, np.ones(len(origin), dtype=bool))
    deletions = [opportunity_estimate(flows, (labels[origin] != block) & (labels[other] != block))
                 for block in range(8)]
    return {"full": full, "residence_block_deletions": deletions,
            "jackknife_se": jackknife(deletions, ("delta_resident", "delta_worker"))}


result = {"commuting_16_plus": flow_result,
          "opportunity_split_33_workplaces_16_plus": opportunity_result(flows33),
          "opportunity_merged_32_workplaces_16_plus": opportunity_result(flows32)}


def compare(actual, reference, location="root"):
    if isinstance(actual, dict):
        for key, value in actual.items():
            compare(value, reference[key], f"{location}.{key}")
    elif isinstance(actual, list):
        if len(actual) != len(reference):
            raise ValueError(f"Length mismatch at {location}")
        for index, value in enumerate(actual):
            compare(value, reference[index], f"{location}[{index}]")
    elif isinstance(actual, int):
        if actual != reference:
            raise ValueError(f"Integer mismatch at {location}: {actual} versus {reference}")
    elif isinstance(actual, float):
        if not np.isclose(actual, reference, rtol=1e-10, atol=1e-10):
            raise ValueError(f"Value mismatch at {location}: {actual} versus {reference}")
    elif actual != reference:
        raise ValueError(f"Value mismatch at {location}")


compare(result, expected)
coefficients = {"description": "Destination reference effects equal zero. Origin effects are "
                               "the profiled PPML intercepts. Pair effects are year changes.",
                "full": full_flow["coefficients"],
                "residence_block_deletions": [item["coefficients"] for item in deleted_flow]}


def opportunity_support(flows):
    support_by_year = []
    for year in range(2):
        workers = flows[year].sum(axis=1)
        outcomes = (flows[year, origin] * flows[year, other]).sum(axis=1)
        support_by_year.append({
            "positive_outcomes": int((outcomes > 0).sum()),
            "positive_resident_exposures": int((population[year, origin] * population[year, other] > 0).sum()),
            "positive_worker_exposures": int((workers[origin] * workers[other] > 0).sum()),
        })
    return support_by_year


def coefficient_margin_checks():
    checks = {}
    model = full_flow["coefficients"]
    for year, key in enumerate(("2011", "2021")):
        fitted = model[key]
        origin_effects = np.asarray(fitted["origin_effects"])
        destination_effects = np.asarray(fitted["destination_effects"])
        linear = (origin_effects[:, None] + destination_effects[None, :]
                  - fitted["gamma"] * log_distance)
        means = np.where(mask_all, np.exp(linear), 0.0)
        observed = np.where(mask_all, flows32[year], 0)
        row_error = float(np.max(np.abs(means.sum(axis=1) - observed.sum(axis=1))))
        column_error = float(np.max(np.abs(means.sum(axis=0) - observed.sum(axis=0))))
        if not (np.allclose(means.sum(axis=1), observed.sum(axis=1), rtol=1e-9, atol=1e-6)
                and np.allclose(means.sum(axis=0), observed.sum(axis=0), rtol=1e-9, atol=1e-6)):
            raise ValueError(f"PPML coefficient margins differ for {key}")
        checks[key] = {"max_origin_margin_error": row_error,
                       "max_destination_margin_error": column_error}
    paired = model["directed_pair_change"]
    pair_linear = (np.asarray(paired["origin_year_change_effects"])[:, None]
                   + np.asarray(paired["destination_year_change_effects"])[None, :]
                   - paired["delta_gamma"] * log_distance)
    trials = flows32[0] + flows32[1]
    predicted = np.where(mask_all, trials * expit(pair_linear), 0.0)
    observed_new = np.where(mask_all, flows32[1], 0)
    pair_row_error = float(np.max(np.abs(predicted.sum(axis=1) - observed_new.sum(axis=1))))
    pair_column_error = float(np.max(np.abs(predicted.sum(axis=0) - observed_new.sum(axis=0))))
    if not (np.allclose(predicted.sum(axis=1), observed_new.sum(axis=1), rtol=1e-9, atol=1e-6)
            and np.allclose(predicted.sum(axis=0), observed_new.sum(axis=0), rtol=1e-9, atol=1e-6)):
        raise ValueError("Conditional pair coefficient margins differ")
    checks["directed_pair_change"] = {"max_origin_margin_error": pair_row_error,
                                      "max_destination_margin_error": pair_column_error}
    return checks


support = {"distance_band_km": [2, 50], "residence_zones": 32, "workplace_zones": [32, 33],
           "undirected_residence_pairs": len(origin), "full_flow": full_flow["support"],
           "residence_block_deletions": [item["support"] for item in deleted_flow],
           "opportunity_split_33_by_year": opportunity_support(flows33),
           "opportunity_merged_32_by_year": opportunity_support(flows32),
           "coefficient_margin_checks": coefficient_margin_checks()}
if args.output_dir is not None:
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, payload in (("replayed_fits.json", result), ("coefficients.json", coefficients),
                          ("support.json", support)):
        (args.output_dir / name).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"replay_matches_original": True, "full_flow": full_flow["summary"],
                  "flow_standard_errors": flow_result["jackknife_se"],
                  "full_support": support["full_flow"]}, indent=2))
