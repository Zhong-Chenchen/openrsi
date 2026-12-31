"""Build the local comparison table for the reproducible GDP joint model.

The table keeps the continuous likelihood comparison separate from the fixed-
total person score. Values are read from already verified fit tables so this
summary does not refit or alter any model.
"""
from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def number(value):
    return float(value) if value not in ("", "nan", "None") else None


def write(path, values):
    fields = list(values[0])
    with path.open("w", newline="") as handle:
        out = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        out.writeheader()
        out.writerows(values)


def main():
    baseline = [r for r in rows(RESULTS / "baseline" / "fits.csv")
                if r["series"] == "usa_gdp"]
    continuous = [r for r in baseline if r["model"] in {"L2", "L", "G1", "G"}]
    reference = min(number(r["bic_n"]) for r in continuous)
    output = []
    for r in continuous:
        bic = number(r["bic_n"])
        output.append({
            "family": "2016_reference",
            "model": r["model"],
            "constraint": "free_beta",
            "measure": "continuous",
            "n": r["n"],
            "parameters": r["k"],
            "beta": r["beta"],
            "bic": f"{bic:.12f}",
            "relative_to_best_continuous": f"{reference - bic:.12f}",
            "within_family_delta_bic": "",
            "nominal_k3_p": r["p_release"],
            "calibration_note": "reference positive-only fit",
        })

    sensitivity = rows(RESULTS / "us_gdp" / "sensitivity.csv")
    free = {(r["kernel"], r["kind"]): r for r in sensitivity if r["constraint"] == "free"}
    constrained = {(r["kernel"], r["kind"]): r for r in sensitivity
                   if r["constraint"] == "linear"}
    for key, r in free.items():
        bic = number(r["bic"])
        null = constrained.get(key)
        null_bic = number(null["bic"]) if null else None
        output.append({
            "family": "PC6727_joint",
            "model": f"{r['kernel']}_{r['kind']}",
            "constraint": "free_beta",
            "measure": "continuous",
            "n": r["n"],
            "parameters": r["k"],
            "beta": r["beta"],
            "bic": f"{bic:.12f}",
            "relative_to_best_continuous": f"{reference - bic:.12f}",
            "within_family_delta_bic": "" if null_bic is None else f"{null_bic - bic:.12f}",
            "nominal_k3_p": r["stat_p"],
            "calibration_note": "nominal fixed-fit K3 only",
        })

    write(RESULTS / "contribution_comparison.csv", output)

    tests = rows(RESULTS / "us_gdp" / "hierarchy_mc_6727311" / "tests.csv")
    selected = {r["measure"]: r for r in tests
                if r["measure"] in {"max_whitened", "squared_I16", "size_variance",
                                     "k3_ascending", "pearson"}}
    calibration = []
    for key in ("max_whitened", "squared_I16", "size_variance", "k3_ascending", "pearson"):
        r = selected[key]
        calibration.append({
            "model": "matern_hierarchy",
            "diagnostic": key,
            "observed": r["value"],
            "refits": r["simulations"],
            "add_one_p": r["p"],
            "exceedances": r["exceed"],
            "interpretation": "refitted calibration diagnostic",
        })
    write(RESULTS / "joint_calibration.csv", calibration)


if __name__ == "__main__":
    main()

