#!/usr/bin/env python3
"""Linearize selected-adult estimates with survey-estimated calibration targets."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
import pathlib
import zipfile

import numpy as np

from estimate import EXPECTED_SHA256, design_covariance, interval, read_capitals


def age_class(age):
    if age < 25:
        return "1"
    if age < 40:
        return "2"
    if age < 60:
        return "3"
    return "4"


def new_cell():
    return {"weight": 0.0, "weighted_y": 0.0, "target": set(), "geography": ""}


def add_pair(mapping, key, first, second):
    values = mapping[key]
    values[0] += first
    values[1] += second


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pns", required=True, type=pathlib.Path)
    parser.add_argument("--aggregates", required=True, type=pathlib.Path)
    parser.add_argument("--previous", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    if hashlib.sha256(args.pns.read_bytes()).hexdigest() != EXPECTED_SHA256:
        raise ValueError("Unexpected PNS archive hash")
    rows = read_capitals(args.aggregates)
    states = [row["state"] for row in rows]
    index = {state: i for i, state in enumerate(states)}
    with args.previous.open(encoding="utf-8") as handle:
        previous = json.load(handle)

    household_records = []
    selected_records = []
    geography_total = defaultdict(float)
    geography_preweight = defaultdict(float)
    geography_target = defaultdict(set)
    geography_domains = defaultdict(set)
    group_household_total = defaultdict(float)
    groups = defaultdict(new_cell)
    respondent_psus = set()
    selected_psus = set()
    all_psus = set()
    domain_psus = defaultdict(set)
    domain_strata = defaultdict(set)
    psu_geo_weight = defaultdict(float)
    psu_group_house = defaultdict(float)
    psu_group_selected = defaultdict(lambda: [0.0, 0.0])

    with zipfile.ZipFile(args.pns) as archive, archive.open("PNS_2013.txt") as data:
        for line in data:
            state = line[0:2].decode("ascii")
            key = (state, line[2:9].decode("ascii"), line[9:16].decode("ascii"))
            all_psus.add(key)
            if line[29:31] != b"01":
                continue
            try:
                house_weight = float(line[1390:1404].strip())
                house_preweight = float(line[1362:1376].strip())
                house_target = float(line[1418:1427].strip())
                age = int(line[114:117].strip())
            except ValueError as error:
                raise ValueError("Invalid household respondent weight or age") from error
            sex = line[105:106].decode("ascii")
            geo = line[1444:1447].decode("ascii")
            if min(house_weight, house_preweight, house_target) <= 0 or sex not in ("1", "2") or not geo.strip():
                raise ValueError("Invalid household calibration data")
            capital = line[38:39] == b"1"
            respondent_psus.add(key)
            geography_total[geo] += house_weight
            geography_preweight[geo] += house_preweight
            geography_target[geo].add(house_target)
            geography_domains[geo].add((state, capital))
            group = geo + sex + age_class(age) if age >= 18 else None
            if group:
                group_household_total[group] += house_weight
            if capital:
                i = index[state]
                domain_psus[i].add(key)
                domain_strata[i].add(key[:2])
                household_records.append((key, i, geo, group, house_weight))
                psu_geo_weight[(key, geo)] += house_weight
                if group:
                    psu_group_house[(key, group)] += house_weight

            if line[39:40] != b"1" or line[520:521] != b"1":
                continue
            selected_psus.add(key)
            selected_group = line[1447:1452].decode("ascii")
            if selected_group != group:
                raise ValueError("Selected-person calibration group does not match geography, sex and age")
            try:
                selected_weight = float(line[1404:1418].strip())
                selected_target = float(line[1427:1444].strip())
            except ValueError as error:
                raise ValueError("Invalid selected-person calibration data") from error
            if min(selected_weight, selected_target) <= 0:
                raise ValueError("Nonpositive selected-person calibration data")
            cell = groups[group]
            cell["weight"] += selected_weight
            cell["target"].add(selected_target)
            cell["geography"] = geo
            if capital:
                family = line[543:545].strip()
                friends = line[545:547].strip()
                if not family.isdigit() or not friends.isdigit() or max(int(family), int(friends)) > 98:
                    raise ValueError("Missing or invalid capital outcome")
                outcome = int(family) + int(friends)
                cell["weighted_y"] += selected_weight * outcome
                selected_records.append((key, index[state], group, selected_weight, outcome))
                add_pair(psu_group_selected, (key, group), selected_weight, selected_weight * outcome)

    if len(household_records) == 0 or len(selected_records) != 27017:
        raise ValueError("Unexpected capital respondent counts")
    if set(groups) != set(group_household_total):
        raise ValueError("Household and selected-person calibration groups do not match")
    if any(len(v) != 1 for v in geography_domains.values()):
        raise ValueError("A household calibration geography crosses capital domains")
    if any(len(v) != 1 for v in geography_target.values()):
        raise ValueError("Multiple household population targets in a geography")
    if any(len(cell["target"]) != 1 for cell in groups.values()):
        raise ValueError("Multiple selected-person targets in a calibration group")
    target_error = max(abs(group_household_total[g] - next(iter(cell["target"]))) for g, cell in groups.items())
    house_target_error = max(abs(geography_total[g] - next(iter(values))) for g, values in geography_target.items())
    if max(target_error, house_target_error) > 1e-4:
        raise ValueError("Household or selected-person calibration totals do not reconstruct")

    denominators = np.zeros(len(rows))
    numerator = np.zeros(len(rows))
    for key, i, group, weight, outcome in selected_records:
        denominators[i] += weight
        numerator[i] += weight * outcome
    means = numerator / denominators
    group_mean = {g: cell["weighted_y"] / cell["weight"] for g, cell in groups.items()}
    geo_score = defaultdict(float)
    for key, i, geo, group, weight in household_records:
        if group:
            geo_score[(i, geo)] += weight * (group_mean[group] - means[i])
    for (i, geo), score in list(geo_score.items()):
        geo_score[(i, geo)] = score / geography_total[geo]

    influence = {key: np.zeros(len(rows)) for key in respondent_psus}
    for key, i, group, weight, outcome in selected_records:
        influence[key][i] += weight * (outcome - group_mean[group]) / denominators[i]
    for key, i, geo, group, weight in household_records:
        outcome = group_mean[group] - means[i] if group else 0.0
        influence[key][i] += weight * (outcome - geo_score[(i, geo)]) / denominators[i]
    covariance = design_covariance(influence, len(rows))

    groups_by_city = defaultdict(list)
    for group, cell in groups.items():
        state, capital = next(iter(geography_domains[cell["geography"]]))
        if capital:
            groups_by_city[index[state]].append(group)

    def perturbed_mean(i, psu, epsilon):
        weighted_y = 0.0
        total = 0.0
        for group in groups_by_city[i]:
            cell = groups[group]
            geo = cell["geography"]
            geo_factor = geography_total[geo] / (geography_total[geo] + epsilon * psu_geo_weight[(psu, geo)])
            revised_target = (group_household_total[group] + epsilon * psu_group_house[(psu, group)]) * geo_factor
            sw, swy = psu_group_selected[(psu, group)]
            revised_mean = (cell["weighted_y"] + epsilon * swy) / (cell["weight"] + epsilon * sw)
            weighted_y += revised_target * revised_mean
            total += revised_target
        return weighted_y / total

    finite_difference_errors = []
    for i in range(len(rows)):
        psu = max(domain_psus[i], key=lambda key: abs(influence[key][i]))
        epsilon = 1e-4
        derivative = (perturbed_mean(i, psu, epsilon) - perturbed_mean(i, psu, -epsilon)) / (2 * epsilon)
        finite_difference_errors.append(abs(derivative - influence[psu][i]))
    if max(finite_difference_errors) > 1e-8:
        raise AssertionError(f"Perturbation check failed: {max(finite_difference_errors)}")

    city_results = []
    for i, row in enumerate(rows):
        degrees = len(domain_psus[i]) - len(domain_strata[i])
        city_results.append({"state": row["state"], "code": row["code"], "city": row["city"],
                             "federal_district": row["state"] == "53", "sample_n": int(row["sample_n"]),
                             "household_respondent_psus": len(domain_psus[i]), "strata": len(domain_strata[i]),
                             "estimated_targets": interval(float(means[i]), float(covariance[i, i]), degrees)})
    composites = {}
    for label, subset in (("26_states", [i for i, state in enumerate(states) if state != "53"]),
                          ("27_including_federal_district", list(range(len(rows))))):
        averaging = np.zeros(len(rows))
        averaging[subset] = 1 / len(subset)
        psus = set().union(*(domain_psus[i] for i in subset))
        strata = set().union(*(domain_strata[i] for i in subset))
        composites[label] = {"city_count": len(subset), "household_psus": len(psus), "strata": len(strata),
                             "estimated_targets": interval(float(averaging @ means), float(averaging @ covariance @ averaging),
                                                           len(psus) - len(strata))}
    report = {
        "method": "Joint linearization of both the selected-adult poststrata and their survey-estimated household targets, including household geography calibration; no FPC",
        "checks": {
            "total_psus_with_any_record": len(all_psus), "psus_with_household_interview": len(respondent_psus),
            "psus_without_household_interview": len(all_psus - respondent_psus),
            "psus_with_household_but_no_adult_interview": len(respondent_psus - selected_psus),
            "capital_household_person_records": len(household_records), "capital_selected_adults": len(selected_records),
            "household_geographies": len(geography_total), "adult_calibration_cells": len(groups),
            "maximum_adult_target_reconstruction_difference": target_error,
            "maximum_household_target_reconstruction_difference": house_target_error,
            "maximum_perturbation_derivative_absolute_difference": max(finite_difference_errors),
            "maximum_mean_difference_from_previous": max(abs(means[i] - previous["city_estimates"][i]["fixed_weight"]["mean"]) for i in range(len(rows))),
            "maximum_absolute_cross_city_covariance": float(np.max(np.abs(covariance - np.diag(np.diag(covariance))))),
        },
        "city_estimates": city_results, "equal_city_means": composites,
    }
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "joint_results.json").open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    with (args.output / "joint_covariance.csv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["state"] + states)
        for state, values in zip(states, covariance):
            writer.writerow([state] + values.tolist())
    with (args.output / "joint_capital_estimates.csv").open("x", newline="", encoding="utf-8") as handle:
        columns = ["state", "code", "city", "federal_district", "sample_n", "household_respondent_psus", "strata", "mean", "df", "se", "ci_lower", "ci_upper"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in city_results:
            result = row["estimated_targets"]
            writer.writerow({**{key: row[key] for key in columns[:7]}, "mean": result["mean"],
                             "df": result["degrees_of_freedom"], "se": result["standard_error"],
                             "ci_lower": result["ci95_lower"], "ci_upper": result["ci95_upper"]})
    print(json.dumps({"checks": report["checks"], "equal_city_means": composites}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
