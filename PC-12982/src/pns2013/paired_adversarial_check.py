#!/usr/bin/env python3
"""Independent, aggregate-only audit of the 26-capital PNS comparison."""

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import pathlib
import re
import sys
import tarfile
import zipfile

import numpy as np
import openpyxl
from scipy.stats import norm, t


ROOT = pathlib.Path.cwd()


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def slope_and_se(log_population, log_area, outcome):
    # Residualize area against the intercept and log(population).  This FWL
    # calculation is independent of the original direct-matrix fit.
    z = np.column_stack((np.ones(len(outcome)), log_population))
    q, _ = np.linalg.qr(z)
    area_resid = log_area - q @ (q.T @ log_area)
    weights = area_resid / np.dot(area_resid, area_resid)
    slope = float(np.dot(weights, outcome))
    outcome_resid = outcome - q @ (q.T @ outcome) - slope * area_resid
    hat_diag = np.sum(q * q, axis=1) + area_resid * weights
    hc3 = math.sqrt(float(np.sum((weights * outcome_resid / (1 - hat_diag)) ** 2)))
    c = float(t.ppf(.975, len(outcome) - 3))
    return slope, hc3, [slope - c * hc3, slope + c * hc3], weights


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pns", type=pathlib.Path, required=True)
    parser.add_argument("--dictionary", type=pathlib.Path, required=True)
    parser.add_argument("--sas-layout", type=pathlib.Path, required=True)
    parser.add_argument("--xlrd-wheel", type=pathlib.Path)
    parser.add_argument("--draws", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261230)
    parser.add_argument("--output", type=pathlib.Path)
    args = parser.parse_args()
    if args.draws < 0:
        parser.error("--draws must be nonnegative")
    if args.xlrd_wheel:
        sys.path.insert(0, str(args.xlrd_wheel))
    import xlrd

    paths = {
        "pns_archive": args.pns,
        "dictionary": args.dictionary,
        "sas_layout": args.sas_layout,
        "paired_table": ROOT / "results/pns_cdr_paired/paired_capitals.csv",
        "pns_table": ROOT / "results/pns2013_capitals.csv",
        "design_table": ROOT / "results/pns2013_design_capitals.csv",
        "covariance": ROOT / "results/pns2013_design_covariance.csv",
        "paired_results": ROOT / "results/pns_cdr_paired/results.json",
        "linkage": ROOT / "results/linkage.csv",
        "phone_paper_text": ROOT / ".cache/literature/mobile.txt",
        "phone_archive": ROOT / ".cache/literature/mobile-src.tar.gz",
        "population": ROOT / ".cache/literature/est.json",
        "urban_area": ROOT / ".cache/literature/a2019.json",
    }
    rows = read_csv(paths["paired_table"])
    pns = {r["state"]: r for r in read_csv(paths["pns_table"])}
    design = {r["state"]: r for r in read_csv(paths["design_table"])}
    matched = [r for r in read_csv(paths["linkage"]) if r["link"] == "matched"]
    links = {r["code"]: r for r in matched}
    assert len(links) == len(matched)
    assert len(rows) == len({r["state"] for r in rows}) == len({r["ibge_code"] for r in rows}) == 26
    assert "53" not in {r["state"] for r in rows}
    states = {r["state"] for r in rows}

    population_data = json.loads(paths["population"].read_text(encoding="utf-8"))
    area_data = json.loads(paths["urban_area"].read_text(encoding="utf-8"))
    population_series = next(v for v in population_data if v["id"] == "9324")["resultados"][0]["series"]
    area_series = next(v for v in area_data if v["id"] == "12749")["resultados"][0]["series"]
    population_by_code = {v["localidade"]["id"]: v["serie"]["2013"] for v in population_series}
    area_by_code = {v["localidade"]["id"]: v["serie"]["2019"] for v in area_series}
    with tarfile.open(paths["phone_archive"]) as archive:
        phone_workbook = openpyxl.load_workbook(io.BytesIO(archive.extractfile("data-scaling.xlsx").read()),
                                                read_only=True, data_only=True)
    sheet_rows = phone_workbook["Completo"].iter_rows(max_row=101, max_col=28, values_only=True)
    headings = next(sheet_rows)
    phone_rows = [dict(zip(headings, source_row)) for source_row in sheet_rows]
    phone_workbook.close()
    phone_by_code = {str(int(v["Code"])): v for v in phone_rows}
    assert len(phone_by_code) == len(phone_rows) == 100
    for row in rows:
        s, c = row["state"], row["ibge_code"]
        assert pns[s]["code"] == design[s]["code"] == links[c]["source_code"] == c
        assert pns[s]["city"] == design[s]["city"] == links[c]["city"] == row["city"]
        assert row["population_2013"] == pns[s]["population_2013"]
        assert float(row["urban_area_km2_2019"]) == float(pns[s]["urban_area_km2_2019"])
        assert int(row["population_2013"]) == int(population_by_code[c])
        assert float(row["urban_area_km2_2019"]) == float(area_by_code[c])
        assert float(row["phone_w"]) == float(phone_by_code[c]["K"])
        assert int(row["phone_sample_users"]) == int(phone_by_code[c]["Users"])

    sheet = xlrd.open_workbook(str(paths["dictionary"])).sheet_by_index(0)
    dictionary = {}
    targets = {"V0015", "V0025", "V0026", "V0031", "M001", "M003", "M014", "M015", "V00291"}
    for index in range(sheet.nrows):
        current = sheet.row_values(index)
        name = str(current[2]).strip()
        if name not in targets:
            continue
        entries = [current]
        j = index + 1
        while j < sheet.nrows and sheet.cell_value(j, 0) == "":
            entries.append(sheet.row_values(j))
            j += 1
        dictionary[name] = {"start_1based": current[0], "width": current[1],
                            "description": current[4],
                            "codes": [[item[5], item[6]] for item in entries]}
    expected_layout = {
        "V0015": (30, 2), "V0026": (38, 1), "V0031": (39, 1),
        "V0025": (40, 1), "M001": (521, 1), "M003": (523, 1),
        "M014": (544, 2), "M015": (546, 2), "V00291": (1405, 14),
    }
    assert set(dictionary) == set(expected_layout)
    layout = paths["sas_layout"].read_text(encoding="latin-1")
    for name, (start, width) in expected_layout.items():
        assert (dictionary[name]["start_1based"], dictionary[name]["width"]) == (start, width)
        pattern = rf"@0*{start}\s+{name}\s+\$?{width}\."
        assert re.search(pattern, layout)
    for name in ("M014", "M015"):
        codes = {str(item[0]).strip() for item in dictionary[name]["codes"]}
        assert "00" in codes and "01 a 98" in codes

    domains = collections.defaultdict(lambda: {"n": 0, "w": 0., "wf": 0., "wg": 0.})
    counters = collections.Counter()
    status = collections.Counter()
    informants = collections.Counter()
    situations = collections.Counter()
    missing = collections.Counter()
    maxima = {"M014": 0, "M015": 0}
    with zipfile.ZipFile(paths["pns_archive"]) as archive:
        with archive.open("PNS_2013.txt") as source:
            for rec in source:
                if rec[38:39] != b"1" or rec[0:2].decode("ascii") not in states:
                    continue
                counters["capital_records"] += 1
                if rec[39:40] != b"1":
                    continue
                counters["selected_adult_records"] += 1
                status[(rec[29:31].decode("ascii"), rec[520:521].decode("ascii"))] += 1
                if rec[29:31] != b"01" or rec[520:521] != b"1":
                    continue
                counters["completed_adult_records"] += 1
                f = rec[543:545].strip()
                g = rec[545:547].strip()
                try:
                    w = float(rec[1404:1418])
                except ValueError:
                    w = float("nan")
                if not f.isdigit() or not g.isdigit() or int(f) > 98 or int(g) > 98 or not math.isfinite(w) or w <= 0:
                    missing["invalid_or_missing_items_or_weight"] += 1
                    continue
                f, g = int(f), int(g)
                maxima["M014"] = max(maxima["M014"], f)
                maxima["M015"] = max(maxima["M015"], g)
                counters["M014_zero"] += f == 0
                counters["M015_zero"] += g == 0
                counters["both_zero"] += f == 0 and g == 0
                counters["M014_98"] += f == 98
                counters["M015_98"] += g == 98
                counters["either_98"] += f == 98 or g == 98
                informants[rec[522:523].decode("ascii")] += 1
                situations[rec[37:38].decode("ascii")] += 1
                domain = domains[rec[0:2].decode("ascii")]
                domain["n"] += 1
                domain["w"] += w
                domain["wf"] += w * f
                domain["wg"] += w * g

    count_errors = []
    mean_errors = []
    component_errors = []
    for row in rows:
        item = domains[row["state"]]
        count_errors.append(item["n"] - int(row["pns_sample_n"]))
        family = item["wf"] / item["w"]
        friend = item["wg"] / item["w"]
        mean_errors.append(family + friend - float(row["pns_weighted_total_mean"]))
        component_errors.extend((family - float(row["pns_weighted_family_mean"]),
                                 friend - float(row["pns_weighted_friend_mean"])))
    assert all(error == 0 for error in count_errors)
    assert max(map(abs, mean_errors)) < 1e-11
    assert not missing

    population = np.log(np.array([float(r["population_2013"]) for r in rows]))
    area = np.log(np.array([float(r["urban_area_km2_2019"]) for r in rows]))
    means = np.array([float(r["pns_weighted_total_mean"]) for r in rows])
    phones = np.array([float(r["phone_w"]) for r in rows])
    assert np.all(means > 0) and np.all(phones > 0)
    fits = {}
    for name, outcome in (("pns", np.log(means)), ("phone", np.log(phones)),
                          ("difference", np.log(means / phones))):
        coef, se, ci, weights = slope_and_se(population, area, outcome)
        fits[name] = {"slope": coef, "hc3_se": se, "hc3_t95": ci}

    cov_rows = {r["state"]: r for r in read_csv(paths["covariance"])}
    state_order = [r["state"] for r in rows]
    cov = np.array([[float(cov_rows[s][v]) for v in state_order] for s in state_order])
    grad = weights / means
    fixed_se = float(np.sqrt(grad @ cov @ grad))
    normal = float(norm.ppf(.975))
    difference = fits["difference"]["slope"]

    # Draw complete matched city tuples with the original seed.  Unlike the
    # original batched two-response calculation, fit the log ratio directly.
    rng = np.random.default_rng(args.seed)
    bootstrap = []
    singular = 0
    for _ in range(args.draws):
        ii = rng.integers(0, len(rows), len(rows))
        p, a, outcome = population[ii], area[ii], np.log(means[ii] / phones[ii])
        p, a, outcome = p - p.mean(), a - a.mean(), outcome - outcome.mean()
        pp, aa, pa = p @ p, a @ a, p @ a
        determinant = pp * aa - pa * pa
        if determinant <= 1e-12:
            singular += 1
            continue
        bootstrap.append(float((pp * (a @ outcome) - pa * (p @ outcome)) / determinant))

    all_w = sum(v["w"] for v in domains.values())
    result = {
        "input_sha256": {name: sha256(path) for name, path in paths.items()},
        "sample": {"record_counts": dict(counters),
                   "selected_adult_household_type_by_interview_status": {f"{h}|{m}": n for (h, m), n in status.items()},
                   "informant_codes_among_complete": dict(informants),
                   "census_situation_codes_among_complete": dict(situations),
                   "invalid_or_missing": dict(missing), "observed_maxima": maxima,
                   "maximum_absolute_city_count_error": max(map(abs, count_errors)),
                   "maximum_absolute_city_total_mean_error": max(map(abs, mean_errors)),
                   "maximum_absolute_component_mean_error": max(map(abs, component_errors)),
                   "equal_city_mean": float(np.mean(means)),
                   "pooled_weighted_mean_26_capitals": sum(v["wf"] + v["wg"] for v in domains.values()) / all_w},
        "matches": {"n_cities": len(rows), "unique_states": len(states), "federal_district_excluded": "53" not in states,
                    "population_2013_area_2019_phone_k_and_users_match_original_inputs": True},
        "fits": fits,
        "delta": {"design_se": fixed_se, "normal_95": [difference - normal * fixed_se, difference + normal * fixed_se]},
        "bootstrap": {"draws": args.draws, "seed": args.seed, "singular": singular,
                      "difference_percentile_95": np.quantile(bootstrap, [.025, .975]).tolist() if bootstrap else None},
    }
    if args.output:
        with args.output.open("x", encoding="utf-8") as destination:
            json.dump(result, destination, indent=2, ensure_ascii=False)
            destination.write("\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
