#!/usr/bin/env python3
"""Estimate capital-domain means and same-domain urban-area regressions."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
import pathlib
import zipfile

import numpy as np
from scipy import stats


EXPECTED_SHA256 = "623137c58238293f065a51dc96c490656ce8fcbcfaa777abacc5aa5b94cfb913"


def read_capitals(path):
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    rows.sort(key=lambda row: row["state"])
    if len(rows) != 27 or len({row["state"] for row in rows}) != 27:
        raise ValueError("Expected 27 distinct state-capital domains")
    return rows


def read_records(path, capital_index):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"Unexpected archive SHA-256: {digest}")
    records = []
    counts = Counter()
    poststrata = defaultdict(lambda: {"weight": 0.0, "preweight": 0.0, "targets": set(), "domains": set()})
    all_psus = set()
    with zipfile.ZipFile(path) as archive, archive.open("PNS_2013.txt") as data:
        for line in data:
            state = line[0:2].decode("ascii")
            stratum = line[2:9].decode("ascii")
            psu = line[9:16].decode("ascii")
            key = (state, stratum, psu)
            if not all(value.strip() for value in key):
                raise ValueError("Missing state, stratum, or PSU key")
            all_psus.add(key)
            if line[29:31] != b"01" or line[39:40] != b"1" or line[520:521] != b"1":
                continue
            try:
                weight = float(line[1404:1418].strip())
                preweight = float(line[1376:1390].strip())
                target = float(line[1427:1444].strip())
            except ValueError as error:
                raise ValueError("Invalid completed-person calibration field") from error
            group = line[1447:1452].decode("ascii").strip()
            if not group or min(weight, preweight, target) <= 0:
                raise ValueError("Invalid completed-person design value")
            capital = line[38:39] == b"1"
            outcome = None
            if capital:
                family = line[543:545].strip()
                friends = line[545:547].strip()
                if not family.isdigit() or not friends.isdigit():
                    raise ValueError("Missing family or friend outcome in a capital")
                family_n, friends_n = int(family), int(friends)
                if family_n > 98 or friends_n > 98:
                    raise ValueError("Capital outcome outside dictionary range")
                outcome = family_n + friends_n
                if state not in capital_index:
                    raise ValueError(f"Unexpected state {state}")
                counts[state] += 1
            cell = poststrata[group]
            cell["weight"] += weight
            cell["preweight"] += preweight
            cell["targets"].add(target)
            cell["domains"].add((state, capital))
            records.append((key, capital, weight, preweight, group, outcome))

    if len(records) != 60202:
        raise ValueError(f"Unexpected number of completed adult records: {len(records)}")
    for group, cell in poststrata.items():
        if len(cell["targets"]) != 1 or len(cell["domains"]) != 1:
            raise ValueError(f"Unexpected calibration cell structure: {group}")
    return records, all_psus, poststrata, counts


def design_covariance(contributions, n_domains):
    by_stratum = defaultdict(list)
    for (state, stratum, psu), vector in contributions.items():
        by_stratum[(state, stratum)].append(vector)
    covariance = np.zeros((n_domains, n_domains))
    for key, vectors in by_stratum.items():
        if len(vectors) < 2:
            raise ValueError(f"Respondent design has singleton stratum {key}")
        matrix = np.asarray(vectors)
        centered = matrix - matrix.mean(axis=0)
        covariance += len(vectors) / (len(vectors) - 1) * (centered.T @ centered)
    return covariance


def transform_interval(lower, upper):
    def transform(beta):
        return 1 / (1 - beta)

    if lower < 1 < upper:
        return [[None, transform(upper)], [transform(lower), None]]
    if lower == 1 and upper > 1:
        return [[None, transform(upper)]]
    if lower < 1 and upper == 1:
        return [[transform(lower), None]]
    if lower == upper == 1:
        return []
    return [[transform(lower), transform(upper)]]


def fit_area(rows):
    x = np.log(np.array([float(row["population_2013"]) for row in rows]))
    y = np.log(np.array([float(row["urban_area_km2_2019"]) for row in rows]))
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Nonfinite log population or area")
    matrix = np.column_stack([np.ones(len(rows)), x])
    xtx_inv = np.linalg.inv(matrix.T @ matrix)
    coefficients = np.linalg.lstsq(matrix, y, rcond=None)[0]
    residual = y - matrix @ coefficients
    leverage = np.einsum("ij,jk,ik->i", matrix, xtx_inv, matrix)
    meat = matrix.T @ ((residual / (1 - leverage))[:, None] ** 2 * matrix)
    robust = xtx_inv @ meat @ xtx_inv
    se = math.sqrt(float(robust[1, 1]))
    degrees = len(rows) - 2
    critical = float(stats.t.ppf(0.975, degrees))
    beta = float(coefficients[1])
    lower, upper = beta - critical * se, beta + critical * se
    centered_x = x - x.mean()
    scalar_se = math.sqrt(float(np.sum((centered_x * residual / (1 - leverage)) ** 2))) / float(centered_x @ centered_x)
    if abs(se - scalar_se) > 1e-10:
        raise AssertionError("Matrix and scalar HC3 estimates differ")
    return {
        "city_count": len(rows), "alpha": float(coefficients[0]), "beta": beta,
        "hc3_standard_error": se, "degrees_of_freedom": degrees,
        "ci95_beta": [lower, upper],
        "transformed_point": None if beta == 1 else 1 / (1 - beta),
        "transformed_ci95_components": transform_interval(lower, upper),
        "r_squared": 1 - float(residual @ residual) / float((y - y.mean()) @ (y - y.mean())),
        "maximum_leverage": float(leverage.max()),
        "scalar_hc3_absolute_difference": abs(se - scalar_se),
    }


def interval(estimate, variance, degrees):
    if degrees <= 0 or variance < -1e-18:
        raise ValueError("Invalid degrees of freedom or variance")
    standard_error = math.sqrt(max(variance, 0.0))
    critical = float(stats.t.ppf(0.975, degrees))
    return {
        "mean": estimate, "standard_error": standard_error,
        "ci95_lower": estimate - critical * standard_error,
        "ci95_upper": estimate + critical * standard_error, "degrees_of_freedom": degrees,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pns", required=True, type=pathlib.Path)
    parser.add_argument("--aggregates", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    rows = read_capitals(args.aggregates)
    states = [row["state"] for row in rows]
    index = {state: i for i, state in enumerate(states)}
    records, all_psus, poststrata, counts = read_records(args.pns, index)
    count = len(rows)
    weight_sums = np.zeros(count)
    weighted_y = np.zeros(count)
    domain_psus = defaultdict(set)
    domain_strata = defaultdict(set)
    respondent_psus = set()
    for key, capital, weight, preweight, group, outcome in records:
        respondent_psus.add(key)
        if capital:
            i = index[key[0]]
            weight_sums[i] += weight
            weighted_y[i] += weight * outcome
            domain_psus[i].add(key)
            domain_strata[i].add(key[:2])
    means = weighted_y / weight_sums
    differences = [abs(means[i] - float(row["weighted_total_mean"])) for i, row in enumerate(rows)]
    if max(differences) > 1e-10:
        raise AssertionError(f"Means differ from existing aggregates: {max(differences)}")
    for row in rows:
        if int(row["sample_n"]) != counts[row["state"]]:
            raise AssertionError(f"Sample count differs in {row['state']}")

    group_score = defaultdict(float)
    max_relative_weight_error = 0.0
    for key, capital, weight, preweight, group, outcome in records:
        cell = poststrata[group]
        implied_weight = preweight * next(iter(cell["targets"])) / cell["preweight"]
        max_relative_weight_error = max(max_relative_weight_error, abs(implied_weight / weight - 1))
        if capital:
            i = index[key[0]]
            group_score[group] += weight * (outcome - means[i]) / weight_sums[i]
    if max_relative_weight_error > 1e-7:
        raise AssertionError(f"Poststratified weights differ unexpectedly: {max_relative_weight_error}")
    fixed = {key: np.zeros(count) for key in respondent_psus}
    calibrated = {key: np.zeros(count) for key in respondent_psus}
    for key, capital, weight, preweight, group, outcome in records:
        if not capital:
            continue
        i = index[key[0]]
        score = (outcome - means[i]) / weight_sums[i]
        fixed[key][i] += weight * score
        calibrated[key][i] += weight * (score - group_score[group] / poststrata[group]["weight"])
    fixed_cov = design_covariance(fixed, count)
    calibrated_cov = design_covariance(calibrated, count)

    city_results = []
    for i, row in enumerate(rows):
        degrees = len(domain_psus[i]) - len(domain_strata[i])
        city_results.append({
            "state": row["state"], "code": row["code"], "city": row["city"],
            "federal_district": row["state"] == "53", "sample_n": counts[row["state"]],
            "psus": len(domain_psus[i]), "strata": len(domain_strata[i]),
            "population_2013": int(row["population_2013"]),
            "urban_area_km2_2019": float(row["urban_area_km2_2019"]),
            "fixed_weight": interval(float(means[i]), float(fixed_cov[i, i]), degrees),
            "poststratified_fixed_targets": interval(float(means[i]), float(calibrated_cov[i, i]), degrees),
        })

    composite_results = {}
    regressions = {}
    for label, subset in (("26_states", [i for i, row in enumerate(rows) if row["state"] != "53"]),
                          ("27_including_federal_district", list(range(count)))):
        weights = np.zeros(count)
        weights[subset] = 1 / len(subset)
        psus = set().union(*(domain_psus[i] for i in subset))
        strata = set().union(*(domain_strata[i] for i in subset))
        degrees = len(psus) - len(strata)
        composite_results[label] = {
            "city_count": len(subset), "psus": len(psus), "strata": len(strata),
            "fixed_weight": interval(float(weights @ means), float(weights @ fixed_cov @ weights), degrees),
            "poststratified_fixed_targets": interval(float(weights @ means), float(weights @ calibrated_cov @ weights), degrees),
        }
        regressions[label] = fit_area([rows[i] for i in subset])

    empty_psus = all_psus - respondent_psus
    report = {
        "methods": {
            "fixed_weight": "V00291 ratio linearization, stratified respondent PSU ultimate-cluster variance, no FPC",
            "poststratified_fixed_targets": "same linearization residualized within V00293, with V00292 treated as fixed",
            "confidence_intervals": "t distribution, domain respondent PSU count minus domain stratum count",
            "fpc": "not supplied; with-replacement first-stage approximation",
            "psu_without_completed_adult": "excluded from variance because their outcome contributions are unknown",
            "city_area": "OLS log 2019 urbanized area on log 2013 population, HC3 with t(n-2) intervals",
            "transformed_interval": "None endpoint indicates negative or positive infinity by its position",
        },
        "checks": {
            "national_adult_interviews": len(records), "respondent_psus": len(respondent_psus),
            "all_record_psus": len(all_psus), "psus_without_adult_response": len(empty_psus),
            "poststrata": len(poststrata), "maximum_relative_calibration_weight_error": max_relative_weight_error,
            "maximum_mean_difference_from_previous_aggregation": max(differences),
            "max_abs_cross_city_covariance_fixed": float(np.max(np.abs(fixed_cov - np.diag(np.diag(fixed_cov))))),
            "max_abs_cross_city_covariance_poststratified": float(np.max(np.abs(calibrated_cov - np.diag(np.diag(calibrated_cov))))),
        },
        "city_estimates": city_results, "equal_city_means": composite_results,
        "area_regressions": regressions,
    }
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "results.json").open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    for filename, covariance in (("fixed_weight_covariance.csv", fixed_cov),
                                 ("poststratified_covariance.csv", calibrated_cov)):
        with (args.output / filename).open("x", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["state"] + states)
            for state, values in zip(states, covariance):
                writer.writerow([state] + values.tolist())
    with (args.output / "capital_estimates.csv").open("x", newline="", encoding="utf-8") as handle:
        columns = ["state", "code", "city", "federal_district", "sample_n", "psus", "strata", "population_2013", "urban_area_km2_2019", "mean", "df", "fixed_se", "fixed_ci_lower", "fixed_ci_upper", "poststratified_se", "poststratified_ci_lower", "poststratified_ci_upper"]
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for result in city_results:
            fixed_result = result["fixed_weight"]
            post_result = result["poststratified_fixed_targets"]
            writer.writerow({**{key: result[key] for key in columns[:9]}, "mean": fixed_result["mean"],
                             "df": fixed_result["degrees_of_freedom"], "fixed_se": fixed_result["standard_error"],
                             "fixed_ci_lower": fixed_result["ci95_lower"], "fixed_ci_upper": fixed_result["ci95_upper"],
                             "poststratified_se": post_result["standard_error"],
                             "poststratified_ci_lower": post_result["ci95_lower"], "poststratified_ci_upper": post_result["ci95_upper"]})
    print(json.dumps({"checks": report["checks"], "equal_city_means": composite_results,
                      "area_regressions": regressions}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
