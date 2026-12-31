#!/usr/bin/env python3
"""Compare two different contact measures on matched capital-domain aggregates."""

import argparse
import csv
import hashlib
import json
import math
import pathlib

import numpy as np
from scipy.stats import norm, t


ROOT = pathlib.Path(__file__).resolve().parents[2]
INPUTS = {
    "pns": ROOT / "results/pns2013_capitals.csv",
    "design": ROOT / "results/pns2013_design_capitals.csv",
    "covariance": ROOT / "results/pns2013_design_covariance.csv",
    "phone": ROOT / "results/calibration_audit_terra_witness.csv",
    "linkage": ROOT / "results/linkage.csv",
}


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate {key} in input")
    return result


def fit(x, outcome):
    inverse = np.linalg.inv(x.T @ x)
    projection = inverse @ x.T
    coefficients = projection @ outcome
    residual = outcome - x @ coefficients
    leverage = np.sum(x * projection.T, axis=1)
    se = np.sqrt(np.sum((projection[2] * residual / (1 - leverage)) ** 2))
    critical = t.ppf(0.975, len(outcome) - x.shape[1])
    return {
        "area_slope": float(coefficients[2]),
        "hc3_se": float(se),
        "hc3_t95": [float(coefficients[2] - critical * se),
                     float(coefficients[2] + critical * se)],
        "population_slope": float(coefficients[1]),
    }, projection


def bootstrap_slopes(population, area, outcomes, draws, seed):
    rng = np.random.default_rng(seed)
    result = np.empty((draws, outcomes.shape[1]))
    result.fill(np.nan)
    for start in range(0, draws, 1024):
        stop = min(draws, start + 1024)
        indexes = rng.integers(0, len(population), size=(stop - start, len(population)))
        p = population[indexes]
        a = area[indexes]
        y = outcomes[indexes]
        p = p - p.mean(axis=1, keepdims=True)
        a = a - a.mean(axis=1, keepdims=True)
        y = y - y.mean(axis=1, keepdims=True)
        pp = np.sum(p * p, axis=1)
        aa = np.sum(a * a, axis=1)
        pa = np.sum(p * a, axis=1)
        py = np.sum(p[:, :, None] * y, axis=1)
        ay = np.sum(a[:, :, None] * y, axis=1)
        denominator = pp * aa - pa * pa
        valid = denominator > 1e-12
        result[start:stop][valid] = (
            pp[valid, None] * ay[valid] - pa[valid, None] * py[valid]
        ) / denominator[valid, None]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draws", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument("--outdir", type=pathlib.Path, default=ROOT / ".cache/pns_cdr_paired_replay")
    args = parser.parse_args()
    if args.draws <= 0:
        parser.error("--draws must be positive")

    survey = read_csv(INPUTS["pns"])
    design = indexed(read_csv(INPUTS["design"]), "state")
    assert len(survey) == 27 and len(design) == 27
    capitals = [row for row in survey if row["state"] != "53"]
    assert len(capitals) == len(indexed(capitals, "code")) == 26
    assert len(indexed(capitals, "state")) == 26

    phone_all = read_csv(INPUTS["phone"])
    phone = indexed([row for row in phone_all if row["control_year"] == "2013"
                     and row["graph_year"] == "2010"], "code")
    exact_links = indexed([row for row in read_csv(INPUTS["linkage"])
                           if row["link"] == "matched"], "code")
    assert len(phone) == len(exact_links) == 99

    covariance_rows = read_csv(INPUTS["covariance"])
    covariance_by_state = indexed(covariance_rows, "state")
    states = [row["state"] for row in capitals]
    covariance = np.array([[float(covariance_by_state[s][q]) for q in states] for s in states])
    assert np.allclose(covariance, covariance.T, atol=1e-14)
    assert np.linalg.eigvalsh(covariance).min() > -1e-12

    paired = []
    for row in capitals:
        state, code = row["state"], row["code"]
        d, w, link = design[state], phone[code], exact_links[code]
        assert d["code"] == code and link["source_code"] == link["code"] == code
        assert d["city"] == row["city"] == link["city"]
        assert int(d["sample_n"]) == int(row["sample_n"])
        assert int(w["n_control"]) == int(row["population_2013"])
        assert float(w["area2019"]) == float(row["urban_area_km2_2019"])
        assert abs(float(d["mean"]) - float(row["weighted_total_mean"])) < 1e-12
        assert abs(float(d["se"]) ** 2 - float(covariance_by_state[state][state])) < 1e-12
        same_city = [variant for variant in phone_all if variant["code"] == code]
        assert len(same_city) == 7
        assert {variant["w"] for variant in same_city} == {w["w"]}
        assert {variant["area2019"] for variant in same_city} == {w["area2019"]}
        paired.append({
            "state": state, "ibge_code": code, "city": row["city"],
            "population_2013": int(row["population_2013"]),
            "urban_area_km2_2019": float(row["urban_area_km2_2019"]),
            "pns_sample_n": int(row["sample_n"]),
            "pns_weighted_family_mean": float(row["weighted_family_mean"]),
            "pns_weighted_friend_mean": float(row["weighted_friend_mean"]),
            "pns_weighted_total_mean": float(row["weighted_total_mean"]),
            "pns_design_se": float(d["se"]),
            "phone_sample_users": int(w["u"]), "phone_w": float(w["w"]),
        })

    population = np.log([row["population_2013"] for row in paired])
    area = np.log([row["urban_area_km2_2019"] for row in paired])
    means = np.array([row["pns_weighted_total_mean"] for row in paired])
    phone_means = np.array([row["phone_w"] for row in paired])
    assert np.all(means > 0) and np.all(phone_means > 0)
    assert all(abs(row["pns_weighted_family_mean"] + row["pns_weighted_friend_mean"]
                   - row["pns_weighted_total_mean"]) < 1e-12 for row in paired)
    x = np.column_stack([np.ones(len(paired)), population, area])
    log_pns, log_phone = np.log(means), np.log(phone_means)
    pns_fit, projection = fit(x, log_pns)
    phone_fit, _ = fit(x, log_phone)
    difference_fit, _ = fit(x, log_pns - log_phone)
    assert abs(difference_fit["area_slope"] - pns_fit["area_slope"] + phone_fit["area_slope"]) < 1e-12
    residual_area = area - np.column_stack([np.ones(len(paired)), population]) @ np.linalg.lstsq(
        np.column_stack([np.ones(len(paired)), population]), area, rcond=None)[0]
    fwl = residual_area @ log_pns / (residual_area @ residual_area)
    assert abs(fwl - pns_fit["area_slope"]) < 1e-10

    average = float(means.mean())
    survey_mean_se = float(np.sqrt(covariance.sum()) / len(paired))
    survey_mean_df = sum(int(design[state]["df"]) for state in states)
    critical_t = t.ppf(0.975, survey_mean_df)
    gradient = projection[2] / means
    design_se = float(np.sqrt(gradient @ covariance @ gradient))
    critical_normal = norm.ppf(0.975)
    design_interval = [difference_fit["area_slope"] - critical_normal * design_se,
                       difference_fit["area_slope"] + critical_normal * design_se]

    draws = bootstrap_slopes(population, area, np.column_stack([log_pns, log_phone]),
                             args.draws, args.seed)
    valid = draws[np.all(np.isfinite(draws), axis=1)]
    if len(valid) < 0.99 * args.draws:
        raise ValueError("More than 1% of bootstrap designs were singular")
    difference_draws = valid[:, 0] - valid[:, 1]

    result = {
        "inputs_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest()
                          for name, path in INPUTS.items()},
        "matching": {"state_capitals": len(paired), "unique_exact_code_matches": len(paired),
                     "mismatched_population_or_area": 0, "excluded_federal_district": True,
                     "phone_table_variants_checked_per_city": 7},
        "reproduced_from_derived_aggregates": {
            "equal_city_mean": average, "design_se": survey_mean_se,
            "design_df": survey_mean_df,
            "design_t95": [average - critical_t * survey_mean_se, average + critical_t * survey_mean_se],
            "max_abs_design_mean_difference": max(abs(float(design[row["state"]]["mean"])
                                                   - float(row["weighted_total_mean"])) for row in capitals),
        },
        "regression": {"model": "log(outcome) ~ intercept + log(population_2013) + log(area_2019)",
                       "pns": pns_fit, "phone": phone_fit, "pns_minus_phone": difference_fit,
                       "fwl_pns_check": float(fwl)},
        "fixed_city_survey_design_only": {
            "delta_method_se_for_pns_and_difference": design_se,
            "difference_normal_95": design_interval,
            "phone_and_controls": "fixed",
            "cross_city_covariance_max_abs": float(np.max(np.abs(covariance - np.diag(np.diag(covariance))))),
        },
        "paired_city_bootstrap": {
            "seed": args.seed, "requested_draws": args.draws, "valid_draws": len(valid),
            "pns_slope_percentile_95": np.quantile(valid[:, 0], [0.025, 0.975]).tolist(),
            "phone_slope_percentile_95": np.quantile(valid[:, 1], [0.025, 0.975]).tolist(),
            "difference_percentile_95": np.quantile(difference_draws, [0.025, 0.975]).tolist(),
            "covariance_between_slopes": float(np.cov(valid.T, ddof=1)[0, 1]),
        },
    }
    args.outdir.mkdir(parents=True, exist_ok=True)
    with (args.outdir / "paired_capitals.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(paired[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(paired)
    output = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (args.outdir / "results.json").write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
