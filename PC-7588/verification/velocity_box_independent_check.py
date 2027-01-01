#!/usr/bin/env python3
"""Independent Cholesky/contrast-coefficient check for velocity-box bounds."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from scipy.linalg import cho_factor, cho_solve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from intercept_replay import C_KMS, MANTICORE_EXCLUDED_CIDS, MANTICORE_HOST, dl_flat_lcdm, read_cov, read_table


def fit(table, C, velocity, removed=()):
    cid = table["CID"]; cal = table["IS_CALIBRATOR"] == 1; hf = table["USED_IN_SH0ES_HF"] == 1
    mapped = np.array([str(c) in MANTICORE_HOST for c in cid])
    keep = hf | (cal & mapped & ~np.isin(cid, np.asarray(MANTICORE_EXCLUDED_CIDS, dtype=object)))
    if removed:
        host = np.array([MANTICORE_HOST.get(str(c), "") for c in cid], dtype=object)
        keep &= ~np.isin(host, np.asarray(removed, dtype=object))
    idx = np.flatnonzero(keep); calm = cal[idx]
    host = np.array([MANTICORE_HOST.get(str(c), "HF") for c in cid[idx]], dtype=object)
    z = table["zHD"][idx].copy()
    for j, i in enumerate(idx):
        if cal[i]:
            z[j] = (1 + table["zCMB"][i]) / (1 + float(velocity[host[j]]) / C_KMS) - 1
    if np.any(z <= 0):
        return None
    y = table["m_b_corr"][idx] - 5*np.log10(dl_flat_lcdm(z, table["zHEL"][idx]))
    X = np.column_stack((np.ones(len(idx)), calm.astype(float)))
    Cs = C[np.ix_(idx, idx)]
    cf = cho_factor(Cs, lower=True, check_finite=True)
    CiX = cho_solve(cf, X); covb = np.linalg.inv(X.T @ CiX)
    a = cho_solve(cf, X) @ covb[:, 1]
    return float(a @ y), float(np.sqrt(covb[1,1])), a @ X, idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=ROOT / "inputs/Pantheon+SH0ES.dat")
    ap.add_argument("--cov", type=Path, default=ROOT / "inputs/Pantheon+SH0ES_STAT+SYS.cov")
    ap.add_argument("--velocity-table", type=Path, default=ROOT / "inputs/table_d1_velocity.csv")
    ap.add_argument("--results", type=Path, default=ROOT / "results/velocity_box_worst_case.json")
    a = ap.parse_args()
    t, _ = read_table(a.data)
    _, C = read_cov(a.cov)
    data = json.loads(a.results.read_text())
    import csv
    vt = {}
    with a.velocity_table.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            vt[row["host"]] = {"v": float(row["manticore_vpec_kms"]), "lo": float(row["manticore_err_low_kms"]), "hi": float(row["manticore_err_high_kms"])}
    rng = np.random.default_rng(7588)
    out = {"schema": "pc7588-velocity-box-independent-check/1", "scenarios": {}}
    for name, removed in [("all_35_hosts", ()), ("omit_M101_N4424_N4536", ("M101", "N4424", "N4536"))]:
        d = data["scenarios"][name]
        central = {h: vt[h]["v"] for h in vt}
        l1 = {h: vt[h]["v"] - vt[h]["lo"] for h in vt if h not in removed}
        checks = []
        for label, vel in [("central", central), ("lambda1_lower", l1), ("critical_witness", d["lower_zero_witness_velocity_kms"])]:
            r = fit(t, C, vel, removed)
            if r is None: raise AssertionError(label + " has non-positive redshift")
            checks.append({"label": label, "delta": r[0], "se": r[1], "contrast_X": [float(x) for x in r[2]]})
            assert np.max(np.abs(r[2] - np.array([0.0, 1.0]))) < 2e-12
            if label == "central": assert abs(r[0] - float(d["central_delta_mag"])) < 2e-11
            if label == "lambda1_lower": assert abs(r[0] - float(d["box_lambda_1_lower_mag"])) < 2e-11
            if label == "critical_witness": assert abs(r[0]) < 3e-11
        valid = 0; outside = 0; proposals = 0
        lower = float(d["box_lambda_1_lower_mag"]); upper = d["box_lambda_1_upper_mag"]
        while valid < 100 and proposals < 1000:
            proposals += 1
            vel = {h: vt[h]["v"] + rng.uniform(-vt[h]["lo"], vt[h]["hi"]) for h in vt if h not in removed}
            r = fit(t, C, vel, removed)
            if r is None: continue
            valid += 1
            if r[0] < lower - 2e-10 or (upper is not None and r[0] > float(upper) + 2e-10): outside += 1
        assert outside == 0 and valid == 100
        out["scenarios"][name] = {"checks": checks, "valid_interior_draws": valid, "outside_box_count": outside, "proposals": proposals}
    print(json.dumps(out, indent=2))

if __name__ == "__main__": main()
