#!/usr/bin/env python3
"""Check saved regressions with least squares and a per-draw paired bootstrap."""

import csv
import json
import pathlib

import numpy as np
from scipy.stats import t


HERE = pathlib.Path(__file__).resolve().parents[2] / "results/pns_cdr_paired"
with (HERE / "paired_capitals.csv").open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
saved = json.loads((HERE / "results.json").read_text(encoding="utf-8"))

x = np.column_stack([
    np.ones(len(rows)),
    np.log([float(row["population_2013"]) for row in rows]),
    np.log([float(row["urban_area_km2_2019"]) for row in rows]),
])
y = np.column_stack([
    np.log([float(row["pns_weighted_total_mean"]) for row in rows]),
    np.log([float(row["phone_w"]) for row in rows]),
])
coefficients = np.linalg.lstsq(x, y, rcond=None)[0]
assert np.allclose(coefficients[2], [saved["regression"]["pns"]["area_slope"],
                                    saved["regression"]["phone"]["area_slope"]], atol=1e-10)

difference = y[:, 0] - y[:, 1]
difference_coefficient = np.linalg.lstsq(x, difference, rcond=None)[0]
inverse = np.linalg.pinv(x.T @ x)
residual = difference - x @ difference_coefficient
leverage = np.einsum("ij,jk,ik->i", x, inverse, x)
meat = x.T @ np.diag((residual / (1 - leverage)) ** 2) @ x
se = np.sqrt((inverse @ meat @ inverse)[2, 2])
critical = t.ppf(0.975, len(rows) - x.shape[1])
ci = difference_coefficient[2] + np.array([-1, 1]) * critical * se
assert np.allclose(ci, saved["regression"]["pns_minus_phone"]["hc3_t95"], atol=1e-9)

specification = saved["paired_city_bootstrap"]
rng = np.random.default_rng(specification["seed"])
boot = []
for _ in range(specification["requested_draws"]):
    indexes = rng.integers(0, len(rows), size=len(rows))
    if np.linalg.matrix_rank(x[indexes]) < x.shape[1]:
        continue
    beta = np.linalg.lstsq(x[indexes], y[indexes], rcond=None)[0]
    boot.append(beta[2])
boot = np.array(boot)
assert len(boot) == specification["valid_draws"]
checks = {
    "pns_slope_percentile_95": np.quantile(boot[:, 0], [0.025, 0.975]),
    "phone_slope_percentile_95": np.quantile(boot[:, 1], [0.025, 0.975]),
    "difference_percentile_95": np.quantile(boot[:, 0] - boot[:, 1], [0.025, 0.975]),
}
errors = {name: float(np.max(np.abs(value - specification[name]))) for name, value in checks.items()}
assert max(errors.values()) < 1e-8
print(json.dumps({"least_squares_slopes": coefficients[2].tolist(),
                  "paired_hc3_interval": ci.tolist(),
                  "valid_bootstrap_draws": len(boot),
                  "bootstrap_interval_max_abs_errors": errors}, indent=2))
