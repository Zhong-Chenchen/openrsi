#!/usr/bin/env python3
"""Exact low-order subset sensitivity for the 18 cross-season RM additions."""
from __future__ import annotations
import itertools, json, time
from pathlib import Path
import replay_expanded as re

ROOT = Path(__file__).resolve().parents[1]
BASE = list(re.pairs50)
EXTRA = list(re.pairs68[len(BASE):])


def label(i):
    o, n, _ = EXTRA[i]
    return {"index": i, "old_name": o["name"], "rm_name": n["name"]}


def effect(pairs):
    rows = [p[0] for p in pairs]
    base = re.fit(rows)
    rfe = re.fit(rows, True)
    return float(rfe["delta2lnL_om03"] - base["delta2lnL_om03"]), base, rfe


def compact_fit(f):
    return {
        "success": bool(f["success"]),
        "fixed_om03_success": bool(f["fixed_om03"]["success"]),
        "fixed_om23_success": bool(f["fixed_om23"]["success"]),
        "nll": f["nll"], "delta2lnL_om03": f["delta2lnL_om03"],
        "om": f["om"], "gamma": f["gamma"], "sigma": f["sigma"],
    }


def fit_ok(f):
    return bool(f["success"] and f["fixed_om03"]["success"] and f["fixed_om23"]["success"])


def record_subset(kind, indices, value, base_fit, rfe_fit):
    return {
        "kind": kind, "indices": list(indices), "members": [label(i) for i in indices],
        "effect_delta2lnL_om03": value,
        "base_fit": compact_fit(base_fit), "rfe_fit": compact_fit(rfe_fit),
        "all_required_fit_success": bool(fit_ok(base_fit) and fit_ok(rfe_fit)),
    }


def success_stats(records):
    fits = [r[k] for r in records for k in ("base_fit", "rfe_fit")]
    return {
        "fit_count": len(fits),
        "free_success_count": sum(x["success"] for x in fits),
        "fixed_om03_success_count": sum(x["fixed_om03_success"] for x in fits),
        "fixed_om23_success_count": sum(x["fixed_om23_success"] for x in fits),
        "all_required_fit_success": all(x["success"] and x["fixed_om03_success"] and x["fixed_om23_success"] for x in fits),
    }


def main():
    t0 = time.time()
    base_effect, _, _ = effect(BASE)
    full_effect, _, _ = effect(re.pairs68)
    additions = []
    for i in range(18):
        val, f, q = effect(BASE + [EXTRA[i]])
        additions.append(record_subset("add", (i,), val, f, q))
    removal1 = []
    for i in range(18):
        val, f, q = effect(BASE + [EXTRA[j] for j in range(18) if j != i])
        removal1.append(record_subset("remove", (i,), val, f, q))
    removal_minima = {}
    for k in (2, 3):
        vals = []
        for comb in itertools.combinations(range(18), k):
            keep = BASE + [EXTRA[j] for j in range(18) if j not in comb]
            val, f, q = effect(keep)
            vals.append(record_subset("remove", comb, val, f, q))
        removal_minima[str(k)] = {
            "tested_count": len(vals), "negative_count": sum(x["effect_delta2lnL_om03"] < 0 for x in vals),
            "success_stats": success_stats(vals),
            "minimum_effect": min(vals, key=lambda x: x["effect_delta2lnL_om03"]),
        }
    witness4 = (3, 9, 11, 12)
    val4, f4, q4 = effect(BASE + [EXTRA[j] for j in range(18) if j not in witness4])
    out = {
        "schema": "pc3819-crossseason-subset-sensitivity/2",
        "fixed_model": "replay_expanded common symmetric lag-error convention, flat LCDM H0=70, Om prior [0,1]",
        "base_50_effect_delta2lnL_om03": base_effect, "full_68_effect_delta2lnL_om03": full_effect,
        "extra_count": 18, "extras": [label(i) for i in range(18)],
        "addition_k1": {
            "tested_count": 18, "positive_count": sum(x["effect_delta2lnL_om03"] >= 0 for x in additions),
            "success_stats": success_stats(additions), "minimum": min(additions, key=lambda x: x["effect_delta2lnL_om03"]),
            "maximum": max(additions, key=lambda x: x["effect_delta2lnL_om03"]), "all": additions,
        },
        "removal_k1": {
            "tested_count": 18, "negative_count": sum(x["effect_delta2lnL_om03"] < 0 for x in removal1),
            "success_stats": success_stats(removal1), "minimum": min(removal1, key=lambda x: x["effect_delta2lnL_om03"]), "all": removal1,
        },
        "removal_k2_k3_exhaustive": removal_minima,
        "removal_k4_witness": record_subset("remove", witness4, val4, f4, q4),
        "historical_failed_attempt": "submission/data/crossseason_powell_failure_history.json",
        "runtime_seconds": time.time() - t0,
    }
    outpath = ROOT / "data" / "crossseason_subset_sensitivity.json"
    outpath.write_text(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False)+"\n")
    print(json.dumps({"base":base_effect,"full":full_effect,"add_k1_positive_count":out["addition_k1"]["positive_count"],"add_k1_all_fit_success":out["addition_k1"]["success_stats"]["all_required_fit_success"],"remove_k1_all_fit_success":out["removal_k1"]["success_stats"]["all_required_fit_success"],"remove_k2_min":removal_minima["2"]["minimum_effect"],"remove_k3_min":removal_minima["3"]["minimum_effect"],"remove_k2_all_fit_success":removal_minima["2"]["success_stats"]["all_required_fit_success"],"remove_k3_all_fit_success":removal_minima["3"]["success_stats"]["all_required_fit_success"],"remove_k4_witness":out["removal_k4_witness"],"runtime_seconds":time.time()-t0},indent=2,ensure_ascii=False))

if __name__ == "__main__": main()
