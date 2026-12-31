#!/usr/bin/env python3
"""Compare 2001 and 2011 London flows after harmonizing employment ages."""

import csv
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import brentq


WORK = Path(__file__).resolve().parent
PROJECT = WORK.parents[2]
sys.path.insert(0, str(PROJECT / "src"))
from verify_london_independent import (conditional_destination_fit, conditional_pair_fit,
                                       read_inputs)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


source_2011 = WORK / "age_matrices_2011.json"
data = json.loads(source_2011.read_text())
selected = data["selected_32_by_33_cross_residence_area"]
names, coords, distances, original = read_inputs(PROJECT / ".cache/london_14159")
assert names == selected["residence_names"]
work_names = selected["workplace_names"]
work_index = {name: i for i, name in enumerate(work_names)}
residence_index = {part: i for i, name in enumerate(names) for part in name.split(",")}

with (PROJECT / ".cache/london_14159/2001.csv").open(encoding="latin1", newline="") as handle:
    rows = list(csv.reader(handle))
names_2001 = rows[0][2:35]
assert set(names_2001) == set(work_names)
old_33 = np.array([row[2:35] for row in rows[1:34]], dtype=np.int64)
old_selected = np.zeros((32, 33), dtype=np.int64)
for i, residence in enumerate(names_2001):
    for j, workplace in enumerate(names_2001):
        if residence_index[residence] != residence_index[workplace]:
            old_selected[residence_index[residence], work_index[workplace]] += old_33[i, j]

old_32 = np.zeros((32, 32), dtype=np.int64)
for j, workplace in enumerate(work_names):
    old_32[:, residence_index[workplace]] += old_selected[:, j]
assert np.array_equal(old_32, np.where(np.eye(32, dtype=bool), 0, original[0]))
age_33 = np.array(selected["matrices"]["age_16_74"], dtype=np.int64)
all_33 = np.array(selected["matrices"]["all_16_plus"], dtype=np.int64)
age_32 = np.zeros((32, 32), dtype=np.int64)
all_32 = np.zeros((32, 32), dtype=np.int64)
for j, workplace in enumerate(work_names):
    age_32[:, residence_index[workplace]] += age_33[:, j]
    all_32[:, residence_index[workplace]] += all_33[:, j]
assert np.array_equal(all_32, np.where(np.eye(32, dtype=bool), 0, original[1]))

distance_mask = (distances >= 2) & (distances <= 50)
log_distance = np.log(np.where(distances > 0, distances, 1.0))
parts = [np.arange(32)]
for axis in (0, 1, 0):
    parts = [piece for group in parts
             for piece in np.array_split(group[np.argsort(coords[group, axis], kind="stable")], 2)]
labels = np.empty(32, dtype=int)
for block, members in enumerate(parts):
    labels[members] = block


def flow_estimate(new_matrix, indices):
    y = np.stack((old_32, new_matrix))[:, indices][:, :, indices]
    x = log_distance[np.ix_(indices, indices)]
    mask = distance_mask[np.ix_(indices, indices)]
    first = conditional_destination_fit(y[0], x, mask)
    second = conditional_destination_fit(y[1], x, mask)
    pair = conditional_pair_fit(y, x, mask)
    return {"gamma_2001": first[0], "gamma_2011": second[0],
            "delta_gamma_ppml": second[0] - first[0], "delta_gamma_pair": pair[0],
            "max_gradient": max(first[1], second[1], pair[1]),
            "observed_counts": [int(y[t][mask].sum()) for t in range(2)]}


def flow_result(new_matrix):
    indices = np.arange(32)
    full = flow_estimate(new_matrix, indices)
    deletions = [flow_estimate(new_matrix, np.setdiff1d(indices, block)) for block in parts]
    standard_errors = {}
    for key in ("delta_gamma_ppml", "delta_gamma_pair"):
        values = np.array([item[key] for item in deletions])
        standard_errors[key] = float(np.sqrt(7 / 8 * ((values - values.mean()) ** 2).sum()))
    return {"full": full, "residence_block_deletions": deletions, "jackknife_se": standard_errors}


book = load_workbook(PROJECT / ".cache/london_14159/historical-census-tables-2011.xlsx",
                     read_only=True, data_only=True)
table = list(book["Table 1"].values)
book.close()
pop33 = {row[0]: np.rint(row[21:23]).astype(np.int64) for row in table[3:36]}
population = np.stack([sum(pop33[part] for part in name.split(",")) for name in names], axis=1)
origin, other = np.where(np.triu(distance_mask, 1))
assert len(origin) == 496
distance_x = log_distance[origin, other]


def gamma(x, exposure, outcome):
    target = float(outcome @ x / outcome.sum())

    def score(value):
        weights = exposure * np.exp(-value * x)
        return float(weights @ x / weights.sum()) - target

    value = brentq(score, -5, 5, xtol=1e-13)
    assert abs(score(value)) < 1e-11
    return float(value)


def opportunity_estimate(flows, keep):
    i, j, x = origin[keep], other[keep], distance_x[keep]
    years = []
    for t in range(2):
        workers = flows[t].sum(axis=1)
        resident_exposure = population[t, i] * population[t, j]
        worker_exposure = workers[i] * workers[j]
        outcome = (flows[t, i] * flows[t, j]).sum(axis=1)
        years.append({"gamma_resident": gamma(x, resident_exposure, outcome),
                      "gamma_worker": gamma(x, worker_exposure, outcome),
                      "selected_workers": int(workers.sum()),
                      "same_work_area_pairs": int(outcome.sum())})
    return {"years": years,
            "delta_resident": years[1]["gamma_resident"] - years[0]["gamma_resident"],
            "delta_worker": years[1]["gamma_worker"] - years[0]["gamma_worker"]}


def opportunity_result(flows):
    full = opportunity_estimate(flows, np.ones(len(origin), dtype=bool))
    deletions = []
    for block in range(8):
        keep = (labels[origin] != block) & (labels[other] != block)
        deletions.append(opportunity_estimate(flows, keep))
    errors = {}
    for key in ("delta_resident", "delta_worker"):
        values = np.array([item[key] for item in deletions])
        errors[key] = float(np.sqrt(7 / 8 * ((values - values.mean()) ** 2).sum()))
    return {"full": full, "residence_block_deletions": deletions, "jackknife_se": errors}


def combine_workplaces(flows):
    combined = np.zeros((2, 32, 32), dtype=np.int64)
    for j, workplace in enumerate(work_names):
        combined[:, :, residence_index[workplace]] += flows[:, :, j]
    return combined


matched = np.stack((old_selected, age_33))
unmatched = np.stack((old_selected, all_33))
result = {
    "description": "2001 versus 2011, fixed London geography, 2–50 km, 2011 ages 16–74",
    "source_sha256": {"age_matrices_2011.json": sha256(source_2011),
                      "2001.csv": sha256(PROJECT / ".cache/london_14159/2001.csv"),
                      "2011.xlsx": sha256(PROJECT / ".cache/london_14159/2011.xlsx"),
                      "london.json": sha256(PROJECT / ".cache/london_14159/london.json"),
                      "population_workbook": sha256(PROJECT / ".cache/london_14159/historical-census-tables-2011.xlsx")},
    "population_denominator": "all usual residents, all ages",
    "worker_denominator": "workers aged 16–74 in the selected cross-residence-area London flows",
    "commuting_16_74": flow_result(age_32),
    "commuting_2011_all_16_plus": flow_result(all_32),
    "opportunity_split_33_workplaces_16_74": opportunity_result(matched),
    "opportunity_merged_32_workplaces_16_74": opportunity_result(combine_workplaces(matched)),
    "opportunity_split_33_workplaces_2011_all_16_plus": opportunity_result(unmatched),
    "opportunity_merged_32_workplaces_2011_all_16_plus": opportunity_result(combine_workplaces(unmatched)),
}
target = WORK / "age_matched_fits.json"
temporary = WORK / "age_matched_fits.json.tmp"
temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
os.replace(temporary, target)
print(json.dumps({key: {"full": value["full"], "jackknife_se": value["jackknife_se"]}
                  for key, value in result.items() if isinstance(value, dict) and "full" in value}, indent=2))
print("output_sha256", sha256(target))
