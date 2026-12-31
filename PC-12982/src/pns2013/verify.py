#!/usr/bin/env python3
"""Independently check all capital variances using Decimal perturbations."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, getcontext
import hashlib
import json
import math
import pathlib
import zipfile


getcontext().prec = 35
D = Decimal
ZERO = D(0)


def age_class(age):
    return "1" if age < 25 else "2" if age < 40 else "3" if age < 60 else "4"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pns", required=True, type=pathlib.Path)
    parser.add_argument("--joint", required=True, type=pathlib.Path)
    parser.add_argument("--previous", required=True, type=pathlib.Path)
    parser.add_argument("--aggregates", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    expected_hash = "623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913"
    if hashlib.sha256(args.pns.read_bytes()).hexdigest() != expected_hash:
        raise ValueError("Unexpected PNS archive hash")
    with args.joint.open(encoding="utf-8") as handle:
        joint = json.load(handle)
    with args.previous.open(encoding="utf-8") as handle:
        previous = json.load(handle)
    with args.aggregates.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    strata_house = defaultdict(set)
    strata_adult = defaultdict(set)
    capital_strata_house = defaultdict(set)
    capital_strata_adult = defaultdict(set)
    geo_weight = defaultdict(Decimal)
    group_house = defaultdict(Decimal)
    selected_w = defaultdict(Decimal)
    selected_y = defaultdict(Decimal)
    psu_geo = defaultdict(Decimal)
    psu_group_house = defaultdict(Decimal)
    psu_group_w = defaultdict(Decimal)
    psu_group_y = defaultdict(Decimal)
    groups_by_state = defaultdict(set)
    with zipfile.ZipFile(args.pns) as archive, archive.open("PNS_2013.txt") as data:
        for line in data:
            if line[29:31] != b"01":
                continue
            state = line[0:2].decode("ascii")
            key = (state, line[2:9].decode("ascii"), line[9:16].decode("ascii"))
            stratum = key[:2]
            strata_house[stratum].add(key)
            completed = line[39:40] == b"1" and line[520:521] == b"1"
            if completed:
                strata_adult[stratum].add(key)
            if line[38:39] != b"1":
                continue
            capital_strata_house[state].add(stratum)
            geo = line[1444:1447].decode("ascii")
            weight = D(line[1390:1404].decode("ascii").strip())
            geo_weight[geo] += weight
            psu_geo[(key, geo)] += weight
            age = int(line[114:117])
            if age < 18:
                continue
            group = geo + line[105:106].decode("ascii") + age_class(age)
            group_house[group] += weight
            psu_group_house[(key, group)] += weight
            groups_by_state[state].add(group)
            if completed:
                capital_strata_adult[state].add(stratum)
                adult_weight = D(line[1404:1418].decode("ascii").strip())
                outcome = int(line[543:545]) + int(line[545:547])
                selected_w[group] += adult_weight
                selected_y[group] += adult_weight * outcome
                psu_group_w[(key, group)] += adult_weight
                psu_group_y[(key, group)] += adult_weight * outcome

    def perturbed(state, key, epsilon):
        total, weighted_outcome = ZERO, ZERO
        for group in groups_by_state[state]:
            geo = group[:3]
            factor = geo_weight[geo] / (geo_weight[geo] + epsilon * psu_geo[(key, geo)])
            target = (group_house[group] + epsilon * psu_group_house[(key, group)]) * factor
            cell_mean = (selected_y[group] + epsilon * psu_group_y[(key, group)]) / (
                selected_w[group] + epsilon * psu_group_w[(key, group)]
            )
            total += target
            weighted_outcome += target * cell_mean
        return weighted_outcome / total

    def variance(strata, psus_by_stratum, scores):
        result = ZERO
        for stratum in strata:
            psus = psus_by_stratum[stratum]
            count = len(psus)
            if count < 2:
                raise ValueError("Singleton stratum")
            center = sum((scores.get(key, ZERO) for key in psus), ZERO) / count
            result += D(count) / (count - 1) * sum(
                ((scores.get(key, ZERO) - center) ** 2 for key in psus), ZERO
            )
        return result

    joint_errors, fixed_errors, post_errors, mean_errors = [], [], [], []
    epsilon = D("0.00001")
    for city in joint["city_estimates"]:
        state = city["state"]
        groups = groups_by_state[state]
        total = sum((selected_w[group] for group in groups), ZERO)
        mu = sum((selected_y[group] for group in groups), ZERO) / total
        psus_house = set().union(*(strata_house[s] for s in capital_strata_house[state]))
        psus_adult = set().union(*(strata_adult[s] for s in capital_strata_adult[state]))
        joint_scores = {key: (perturbed(state, key, epsilon) - perturbed(state, key, -epsilon)) / (2 * epsilon)
                        for key in psus_house}
        fixed_scores = {}
        post_scores = {}
        for key in psus_adult:
            fixed_scores[key] = sum((psu_group_y[(key, group)] - mu * psu_group_w[(key, group)]
                                     for group in groups), ZERO) / total
            post_scores[key] = sum((psu_group_y[(key, group)] - selected_y[group] / selected_w[group] * psu_group_w[(key, group)]
                                    for group in groups), ZERO) / total
        joint_se = float(variance(capital_strata_house[state], strata_house, joint_scores).sqrt())
        fixed_se = float(variance(capital_strata_adult[state], strata_adult, fixed_scores).sqrt())
        post_se = float(variance(capital_strata_adult[state], strata_adult, post_scores).sqrt())
        old = next(row for row in previous["city_estimates"] if row["state"] == state)
        joint_errors.append(abs(joint_se - city["estimated_targets"]["standard_error"]))
        fixed_errors.append(abs(fixed_se - old["fixed_weight"]["standard_error"]))
        post_errors.append(abs(post_se - old["poststratified_fixed_targets"]["standard_error"]))
        mean_errors.append(abs(float(mu) - city["estimated_targets"]["mean"]))

    regression_errors = {}
    for label, selected_rows in (("26_states", [row for row in rows if row["state"] != "53"]),
                                  ("27_including_federal_district", rows)):
        x = [math.log(float(row["population_2013"])) for row in selected_rows]
        y = [math.log(float(row["urban_area_km2_2019"])) for row in selected_rows]
        xbar, ybar = sum(x) / len(x), sum(y) / len(y)
        sxx = sum((value - xbar) ** 2 for value in x)
        slope = sum((a - xbar) * (b - ybar) for a, b in zip(x, y)) / sxx
        residuals = [b - ybar - slope * (a - xbar) for a, b in zip(x, y)]
        leverages = [1 / len(x) + (a - xbar) ** 2 / sxx for a in x]
        se = math.sqrt(sum(((a - xbar) * r / (1 - h)) ** 2
                           for a, r, h in zip(x, residuals, leverages))) / sxx
        saved = previous["area_regressions"][label]
        regression_errors[label] = {"beta_absolute_difference": abs(slope - saved["beta"]),
                                    "hc3_se_absolute_difference": abs(se - saved["hc3_standard_error"])}
    report = {
        "method": "35-digit Decimal and central finite-difference reweighting of both calibration stages for every responding PSU; independent scalar fixed-weight, poststratified and HC3 calculations",
        "checked_city_count": len(joint_errors),
        "max_joint_se_difference": max(joint_errors), "max_fixed_se_difference": max(fixed_errors),
        "max_fixed_target_se_difference": max(post_errors), "max_mean_difference": max(mean_errors),
        "regressions": regression_errors,
    }
    if max(joint_errors + fixed_errors + post_errors + mean_errors) > 1e-8:
        raise AssertionError(json.dumps(report))
    if max(error for values in regression_errors.values() for error in values.values()) > 1e-10:
        raise AssertionError(json.dumps(report))
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
