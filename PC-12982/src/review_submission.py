"""Recompute the submitted estimates using just the public aggregate tables."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import norm, t

from exploratory import cr2_fit


RESULTS = Path("results")


def table(name):
    with (RESULTS / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def column(rows, field):
    return np.array([float(row[field]) for row in rows])


def regression(log_pop, log_area, y):
    x = np.column_stack((np.ones_like(log_pop), log_pop, log_area))
    q, r = np.linalg.qr(x)
    coefficients = np.linalg.solve(r, q.T @ y)
    weights = np.linalg.solve(r, q.T)[2]
    adjusted = (y - x @ coefficients) / (1 - np.sum(q*q, axis=1))
    se = np.linalg.norm(adjusted * weights)
    margin = t.ppf(0.975, len(y) - 3) * se
    return coefficients[2], [coefficients[2] - margin, coefficients[2] + margin], weights


def gap_bootstrap(log_pop, log_area, means, configuration):
    # Paired city draws. Use sums of products as an independent check on the
    # centered-array implementation in pns2013/joint_uncertainty.py.
    rng = np.random.default_rng(configuration["seed"])
    size = len(means)
    gaps = []
    crossed = 0
    for start in range(0, configuration["draws"], 4096):
        count = min(4096, configuration["draws"] - start)
        city = rng.integers(0, size, size=(count, size))
        x = log_pop[city]
        y = log_area[city]
        xx = (x*x).mean(axis=1) - x.mean(axis=1)**2
        xy = (x*y).mean(axis=1) - x.mean(axis=1)*y.mean(axis=1)
        assert np.all(xx > 1e-12)
        beta = xy / xx
        crossed += np.count_nonzero(beta >= 1)
        assert np.all(beta != 1)
        gaps.append(means[city].mean(axis=1) - 1 / (1 - beta))
    return np.quantile(np.concatenate(gaps), [0.025, 0.975]), int(crossed)


def main():
    rows = table("pns_cdr_paired/paired_capitals.csv")
    codes = [row["state"] for row in rows]
    assert len(rows) == len(set(codes)) == 26 and "53" not in codes
    assert sum(int(row["pns_sample_n"]) for row in rows) == 25206
    saved = json.loads((RESULTS / "pns_cdr_paired/results.json").read_text())
    x = np.log(column(rows, "population_2013"))
    a = np.log(column(rows, "urban_area_km2_2019"))
    means = column(rows, "pns_weighted_total_mean")
    phone = column(rows, "phone_w")
    estimates = {}
    for key, y in (("pns", np.log(means)), ("phone", np.log(phone)),
                   ("pns_minus_phone", np.log(means / phone))):
        slope, interval, weights = regression(x, a, y)
        reference = saved["regression"][key]
        np.testing.assert_allclose(slope, reference["area_slope"], atol=1e-11, rtol=0)
        np.testing.assert_allclose(interval, reference["hc3_t95"], atol=1e-10, rtol=0)
        estimates[key] = {"slope": slope, "city_hc3_95": interval}

    covariance = {row["state"]: row for row in table("pns2013_design_covariance.csv")}
    variance = np.array([[float(covariance[i][j]) for j in codes] for i in codes])
    gradient = weights / means
    se = np.sqrt(gradient @ variance @ gradient)
    np.testing.assert_allclose(se, saved["fixed_city_survey_design_only"][
        "delta_method_se_for_pns_and_difference"], rtol=0, atol=1e-12)
    estimates["pns"]["fixed_city_design_only_95"] = (
        estimates["pns"]["slope"] + se * norm.ppf([0.025, 0.975])).tolist()
    mean_se = np.sqrt(variance.sum()) / len(means)
    design = saved["reproduced_from_derived_aggregates"]
    mean_ci = means.mean() + mean_se * t.ppf([0.025, 0.975], design["design_df"])
    np.testing.assert_allclose(mean_ci, design["design_t95"], rtol=0, atol=1e-10)
    beta = np.polyfit(x, a, 1)[0]
    model = 1 / (1 - beta)
    joint = json.loads((RESULTS / "pns2013_joint_uncertainty_seed20261230.json").read_text())
    gap_ci, crossed = gap_bootstrap(x, a, means, joint["configuration"])
    reference = joint["paired_city_bootstrap"]["difference_quantiles"]
    np.testing.assert_allclose(gap_ci, [reference["0.025"], reference["0.975"]],
                               rtol=0, atol=1e-9)
    assert crossed == 1
    estimates["levels"] = dict(mean=means.mean(), survey_95=mean_ci.tolist(), beta=beta,
                               model=model, gap=means.mean()-model, gap_95=gap_ci.tolist(),
                               draws=joint["configuration"]["draws"], beta_at_least_one=crossed)
    for key in ("mean", "beta", "model", "gap"):
        field = {"model": "transform", "gap": "difference"}.get(key, key)
        np.testing.assert_allclose(estimates["levels"][key], joint["point"][field],
                                   rtol=0, atol=1e-11)

    base = [row for row in table("calibration_audit_terra_witness.csv")
            if row["control_year"] == row["graph_year"] == "2010"]
    states = np.array([row["code"][:2] for row in base])
    assert len(base) == 99 and len(set(states)) == 27
    fit = cr2_fit(np.log(column(base, "w")), column(base, "n_control"),
                  column(base, "area2019"), states)
    np.testing.assert_allclose([fit["estimate"], fit["cr2_lo"], fit["cr2_hi"]],
                               [-0.041350958, -0.122516154, 0.039814239], atol=1e-9, rtol=0)
    estimates["phone_99"] = fit
    print(json.dumps(estimates, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
