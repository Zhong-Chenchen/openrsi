"""Summarize the zero-count fit against the iid control and PCR-8638 sub-baseline."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    rows = read(ROOT / "audit_counts" / "fits.csv")
    grouped = {}
    for row in rows:
        grouped.setdefault(row["variant"], {})[row["model"]] = row
    output = []
    for variant, models in grouped.items():
        iid = models["iid"]
        spatial = models["spatial"]
        params = json.loads(spatial["p"])
        output.append({
            "variant": variant,
            "n": iid["n"],
            "zero": iid["zero"],
            "positive": iid["positive"],
            "iid_loglik": iid["loglik_total"],
            "spatial_loglik": spatial["loglik_total"],
            "iid_bic": iid["bic"],
            "spatial_bic": spatial["bic"],
            "delta_bic_iid_minus_spatial": float(iid["bic"]) - float(spatial["bic"]),
            "beta": params[1],
            "theta_status": params[4],
            "theta_mark": params[5],
            "log_range": params[6],
            "hit_bounds": spatial["hit_bounds"],
        })
    out_path = ROOT / "results" / "count_comparison.csv"
    out_path.parent.mkdir(exist_ok=True)
    with out_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)

    reference_rows = {r["subset"]: r for r in read(ROOT / "results" / "baseline" / "recheck_8638.csv")}
    checks = []
    for variant, subset in (("aids_full_join_zero", "census"),
                            ("aids_recorded_rows", "in_file")):
        model = grouped[variant]["iid"]
        reference = reference_rows[subset]
        checks.append({
            "variant": variant,
            "reference_subset": subset,
            "fit_loglik": model["loglik_total"],
            "reference_power_loglik": reference["ll_power"],
            "absolute_difference": abs(float(model["loglik_total"]) - float(reference["ll_power"])),
            "status": "pass" if abs(float(model["loglik_total"]) - float(reference["ll_power"])) < 1e-6 else "review",
        })
    with (ROOT / "results" / "count_reference_checks.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(checks[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(checks)


if __name__ == "__main__":
    main()
