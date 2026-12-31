"""Refit the headline models offline from the published aggregate matrices."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

from dual_fit import conditional_pair, count_projection


def read(filename):
    return json.loads(Path(filename).read_text(encoding="utf-8"))


def changes(flow, x, mask):
    gamma = [count_projection(table, x, mask)[0]["coef"][0] for table in flow]
    pair = conditional_pair(flow, x, mask)[0]["coef"][0]
    return [gamma[1] - gamma[0], pair]


def refit_draw(flow, x, mask, weights):
    both = np.outer(weights, weights)
    return changes(flow * both, x, mask & (both > 0))


def london(data, full):
    x, mask = data["london_log_km"], data["london_mask"]
    expected = [
        read("results/london_independent.json")["bands"][0]["full"]["values"][2:],
        read("results/london_matched.json")["matched_32"]["point"][:2],
        read("results/london_2021_recheck.json")["scenarios"]["common_stable"]["point"][:2],
    ]
    report = {}
    names = ("baseline", "age_matched", "common_2011_2021")
    for name, reference in zip(names, expected):
        report[name] = changes(data[name], x, mask)
        np.testing.assert_allclose(report[name], reference, atol=1e-8, rtol=0)
    journal = Path("results/london_2021_exact_bootstrap.jsonl")
    lines = journal.read_text().splitlines()
    rows = [json.loads(line) for line in lines[1:]]
    assert len(rows) == len({tuple(r["counts"]) for r in rows}) == 6435
    for row in rows:
        counts = row["counts"]
        assert len(counts) == 8 and min(counts) >= 0 and sum(counts) == 8
        assert row["weight"] * math.prod(math.factorial(n) for n in counts) == math.factorial(8)
    weights = np.array([row["weight"] for row in rows])
    assert weights.sum() == 8**8
    estimates = np.array([row["estimates"] for row in rows])
    indices = {0, len(rows)//2, len(rows)-1}
    source = read("results/london_2021_exact_bootstrap_full.json")["quantiles"]
    for k, key in enumerate(("commute_ppml", "commute_directed_pair")):
        order = estimates[:, k].argsort()
        cumulative = np.cumsum(weights[order])
        bounds = order[np.searchsorted(40*cumulative, np.array([1, 39])*8**8)]
        indices.update(bounds)
        report[key+"_95"] = estimates[bounds, k].tolist()
        reference = [source[key][p]["value"] for p in ("0.025", "0.975")]
        np.testing.assert_allclose(report[key+"_95"], reference, atol=1e-12, rtol=0)
    if full:
        indices = range(len(rows))
    for i in sorted(indices):
        node = np.asarray(rows[i]["counts"])[data["london_blocks"]]
        fit = refit_draw(data["common_2011_2021"], x, mask, node)
        np.testing.assert_allclose(fit, estimates[i], atol=1e-8, rtol=0)
    report.update(patterns=len(rows), patterns_refit=len(indices))
    return report


def jobs(data, full):
    flow, x, mask = data["jobs"], data["jobs_log_km"], data["jobs_mask"]
    point = changes(flow, x, mask)
    reference = read("results/job_spatial.json")["comparisons"]["2002_2022_km"]["full"]
    np.testing.assert_allclose(point, reference["point"][:2], atol=1e-8, rtol=0)
    spatial = read("work/a_lodes/bootstrap_2002_2022_km_500.json")
    rows = spatial["replicates"]
    assert len(rows) == 500
    labels = np.full(len(x), -1, dtype=int)
    for number, members in enumerate(spatial["blocks"]):
        labels[members] = number
    assert np.all(labels >= 0)
    draws = np.random.default_rng(spatial["seed"]).integers(0, 8, size=(500, 8))
    np.testing.assert_array_equal(draws, [r["block_draw"] for r in rows])
    indices = range(len(rows)) if full else (0, 249, 499)
    for i in indices:
        node = np.bincount(draws[i], minlength=8)[labels]
        fit = refit_draw(flow, x, mask, node)
        reference = [rows[i]["od_change"], rows[i]["pair_change"]]
        np.testing.assert_allclose(fit, reference, atol=1e-8, rtol=0)
    bounds = np.quantile([r["pair_change"] for r in rows], [.025, .975])
    return dict(changes=point, pair_95=bounds.tolist(), draws=len(rows), refit=len(indices))


def taxis(data):
    mask = data["q2_mask"]
    x = data["taxi_log_miles"]
    assert mask.sum() == 32138
    saved = read("results/q2_pair_7d.json")
    report = {}
    samples = ("filtered", "filtered_plus_flex", "all_zone_trips")
    for i, key in enumerate(samples):
        flow = data["q2"][:, i]
        pair = conditional_pair(flow, x, mask)[0]["coef"][0]
        np.testing.assert_allclose(pair, saved["summary"][key]["point"], atol=1e-8, rtol=0)
        report[key] = pair
    draws = np.array([[row["fits"][key]["delta"] for key in samples] for row in saved["draws"]])
    assert draws.shape == (500, 3) and np.all(draws[:, 0] > 0) and np.all(draws[:, 1:] < 0)
    report["difference"] = report["all_zone_trips"] - report["filtered"]
    bounds = np.quantile(draws[:, 2] - draws[:, 0], [.025, .975])
    reference = saved["summary"]["all_zone_trips_minus_filtered"]["date_quantiles"]
    np.testing.assert_allclose(bounds, reference[::2], atol=1e-12, rtol=0)
    report.update(paired_95=bounds.tolist(), paired_draws=len(draws))
    return report


def communications(data):
    with Path("results/acs_nyc_b28002.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    years = data["january_years"]
    np.testing.assert_array_equal(years, [int(r["year"]) for r in rows])
    broadband = [int(r["any"]) / int(r["total"]) for r in rows]
    gamma = [count_projection(flow, data["taxi_log_miles"], data["january_mask"])[0]["coef"][0]
             for flow in data["january"]]
    series = np.column_stack((broadband, gamma))
    design = np.column_stack((np.ones(len(years)), years-years[0]))
    residual = series - design @ np.linalg.lstsq(design, series, rcond=None)[0]
    correlations = [np.corrcoef(s.T)[0, 1] for s in (series, residual)]
    ref = read("results/acs_signs.json")["series"]["any"]["comparisons"]["01_filtered"]
    np.testing.assert_allclose(correlations, [ref["level_r"], ref["detrended_r"]], atol=1e-7, rtol=0)
    return dict(years=years.tolist(), gamma=gamma, correlations=correlations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all-spatial", action="store_true", help="Refit all 6,435 + 500 spatial draws")
    args = parser.parse_args()
    with np.load("results/flow_tables.npz", allow_pickle=False) as tables:
        results = dict(london=london(tables, args.all_spatial), jobs=jobs(tables, args.all_spatial),
                       taxis=taxis(tables), broadband=communications(tables))
    print(json.dumps(results, indent=2, allow_nan=False))
