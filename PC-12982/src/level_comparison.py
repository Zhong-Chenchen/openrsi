"""Recompute every area-exponent comparison at a fixed PNS reference mean."""
import csv
import json
from math import isclose
from pathlib import Path
from statistics import fmean

import numpy as np

from baseline import fit


def read(name):
    with (Path("results") / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def estimate(rows, year, area_source="api"):
    x = [int(row[f"n{year}"]) for row in rows]
    y = [float(row[f"area_{area_source}_2019"]) for row in rows]
    beta, se = fit(x, y)
    # Cross-check the scalar centered formula with a two-column least-squares solve.
    design = np.column_stack([np.ones(len(x)), np.log(x)])
    check = np.linalg.lstsq(design, np.log(y), rcond=None)[0][1]
    assert 0 < beta < 1 and abs(beta - check) < 1e-12
    return dict(n=len(x), population_year=year, area_2019=area_source, beta=beta,
                classical_se=se, predicted_contacts=1 / (1 - beta))


def main():
    pns = read("pns_cdr_paired/paired_capitals.csv")
    phone = [r for r in read("linkage.csv") if r["link"] == "matched"]
    full = read("level_inputs.csv")
    by_code = {r["ibge_code"]: r for r in full}
    capitals = [by_code[r["ibge_code"]] for r in pns]
    matched = [by_code[r["code"]] for r in phone]
    assert len(by_code) == len(full) == 319
    assert all(int(r["n2022"]) > 100000 for r in full)
    assert len({r["ibge_code"] for r in capitals}) == len(pns) == 26
    assert len({r["ibge_code"] for r in matched}) == len(matched) == 99
    assert {r["ibge_code"] for r in capitals} <= {r["ibge_code"] for r in matched}
    for r, paired in zip(capitals, pns):
        assert int(r["n2013"]) == int(paired["population_2013"])
        assert float(r["area_api_2019"]) == float(paired["urban_area_km2_2019"])
    witness = {r["code"]: r for r in read("calibration_audit_terra_witness.csv")
               if r["graph_year"] == r["control_year"] == "2010"}
    assert set(witness) == {r["ibge_code"] for r in matched}
    for r in matched:
        source = witness[r["ibge_code"]]
        assert int(r["n2010"]) == int(source["n_control"])
        assert float(r["area_api_2019"]) == float(source["area2019"])

    mean = fmean(float(r["pns_weighted_total_mean"]) for r in pns)
    sets = {"capitals": capitals, "phone": matched, "over_100k_in_2022": full}
    reference = [estimate(capitals, 2013), estimate(matched, 2010, "workbook"),
                 estimate(full, 2022)]
    for result, expected in zip(reference, [2.56105426, 3.38915, 4.88150393]):
        assert isclose(result["predicted_contacts"], expected, rel_tol=0, abs_tol=5e-6)
        result["capital_mean_minus_prediction"] = mean - result["predicted_contacts"]
    same_source = {name: [estimate(rows, year) for year in (2010, 2013, 2019, 2022)]
                   for name, rows in sets.items()}
    alt = estimate([r for r in full if int(r["n2022"]) > 300000], 2022)
    assert alt["n"] == 93 and abs(alt["predicted_contacts"] - 4.49489397) < 1e-7
    print(json.dumps(dict(pns_26_equal_city_mean=mean, beta_matching_mean=1 - 1/mean,
                          original_specs=reference, fixed_membership_api=same_source,
                          alternative_threshold=alt), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
