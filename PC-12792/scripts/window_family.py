"""Post-inspection sensitivity scan and a separate specified five-start family.

The observed Baksan endpoints only summarize these observations. The finite
Bonferroni comparison covers the specified starts under the proxy assumptions.
"""
from pathlib import Path
import json
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fallback as fb
import maximum_mark as mm

FIXED_STARTS = (7.0, 7.5, 8.0, 8.5, 9.0)
STEP = 0.01


def starts_between(lo, hi):
    vals = []
    x = lo
    while x < hi - 1e-10:
        vals.append(round(x, 3))
        x += STEP
    vals.append(round(hi, 3))
    return sorted(set(vals))


def evaluate(case):
    lower = mm.projected_minima()
    names = list(lower)
    env = [mm.envelope(case, lower, names, d) for d in range(2)]
    return mm.joint(env, mm.PARTS)


def one(start, scale=1.0, templates=None):
    case = fb.analyze(templates or fb.models(), "envelope", start=start,
                      energy_scale=scale)
    joined = evaluate(case)
    return {
        "start_s": float(start),
        "duration_s": float(13.0 - start),
        "n_kam": len(case["marks"][0]),
        "n_bak": len(case["marks"][1]),
        "maximum_mark": float(joined["0.0"]["upper"]),
        "maximum_mark_half_overlap": float(joined["0.5"]["upper"]),
        "maximum_mark_full_overlap": float(joined["1.0"]["upper"]),
        "all_rank_scan": float(case["groups"]["any"]["joint"]["all_ranks"]),
        "fixed_last_rank": float(case["groups"]["any"]["joint"]["fixed_last_rank"]),
    }


def summarize(rows):
    strata = []
    for label, lo, hi in (("two_baksan_events", 7.0, 7.687),
                          ("one_baksan_event", 7.687, 9.099)):
        selected = [r for r in rows if lo - 1e-9 <= r["start_s"] <= hi + 1e-9]
        if label == "one_baksan_event":
            selected = [r for r in selected if r["start_s"] > lo + 1e-9]
        # A separate endpoint row at 7.687 belongs to the first stratum
        # because the event is retained by the published <= cutoff rule.
        min_max = min(selected, key=lambda r: r["maximum_mark"])
        min_all = min(selected, key=lambda r: r["all_rank_scan"])
        monotone_max = all(a["maximum_mark"] + 2e-12 >= b["maximum_mark"]
                           for a, b in zip(selected, selected[1:]))
        monotone_all = all(a["all_rank_scan"] + 2e-12 >= b["all_rank_scan"]
                           for a, b in zip(selected, selected[1:]))
        strata.append({
            "label": label,
            "start_interval_s": [lo, hi],
            "grid_rows": len(selected),
            "minimum_maximum_mark": min_max["maximum_mark"],
            "minimum_maximum_mark_start_s": min_max["start_s"],
            "minimum_all_rank_scan": min_all["all_rank_scan"],
            "minimum_all_rank_scan_start_s": min_all["start_s"],
            "grid_nonincreasing_maximum_mark": monotone_max,
            "grid_nonincreasing_all_rank_scan": monotone_all,
        })
    max_sum = sum(s["minimum_maximum_mark"] for s in strata)
    all_sum = sum(s["minimum_all_rank_scan"] for s in strata)
    by_start = {row["start_s"]: row for row in rows}
    fixed = [by_start[start] for start in FIXED_STARTS]
    fixed_max = min(r["maximum_mark"] for r in fixed)
    fixed_all = min(r["all_rank_scan"] for r in fixed)
    return {
        "window_family_s": [7.0, 13.0],
        "nonempty_start_domain_s": [7.0, 9.099],
        "boundary_reason": "Baksan events at 7.687 s and 9.099 s split the non-empty family",
        "grid_step_s": STEP,
        "strata": strata,
        "descriptive_stratum_sum_maximum_mark": min(1.0, max_sum),
        "descriptive_stratum_sum_all_rank": min(1.0, all_sum),
        "specified_start_grid_s": list(FIXED_STARTS),
        "specified_grid_maximum_mark_min": fixed_max,
        "specified_grid_all_rank_min": fixed_all,
        "specified_grid_bonferroni_maximum_mark": min(1.0, len(FIXED_STARTS) * fixed_max),
        "specified_grid_bonferroni_all_rank": min(1.0, len(FIXED_STARTS) * fixed_all),
        "specified_grid_bonferroni_both_statistics": min(1.0, 2 * len(FIXED_STARTS) * min(fixed_max, fixed_all)),
        "interpretation": "The two observed strata are descriptive. The fixed comparison is exploratory.",
    }


def main(out):
    templates = fb.models()
    # Anchor the grid at an integral second. Restarting it at 7.687 misses
    # the exact half-second points in the second stratum.
    starts = sorted(set(starts_between(7., 9.099)) | {7.687} | set(FIXED_STARTS))
    rows = [one(start, templates=templates) for start in starts]
    result = summarize(rows)
    result["grid"] = rows
    threshold = {}
    for scale in (1.0, 1.05, 1.10):
        endpoints = [one(7.687, scale, templates), one(9.099, scale, templates)]
        threshold[str(scale)] = {
            "endpoint_maximum_mark": endpoints,
            "descriptive_sum": sum(x["maximum_mark"] for x in endpoints),
        }
    result["threshold_scale_sensitivity"] = threshold
    Path(out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("grid_rows", len(rows))
    for s in result["strata"]:
        print(s["label"], "min_max", s["minimum_maximum_mark"],
              "at", s["minimum_maximum_mark_start_s"],
              "min_all", s["minimum_all_rank_scan"],
              "at", s["minimum_all_rank_scan_start_s"],
              "monotone", s["grid_nonincreasing_maximum_mark"],
              s["grid_nonincreasing_all_rank_scan"])
    print("descriptive_stratum_sum_maximum_mark", result["descriptive_stratum_sum_maximum_mark"])
    print("specified_grid_bonferroni_maximum_mark", result["specified_grid_bonferroni_maximum_mark"])
    print("specified_grid_bonferroni_all_rank", result["specified_grid_bonferroni_all_rank"])
    print("specified_grid_bonferroni_both_statistics", result["specified_grid_bonferroni_both_statistics"])
    for k, v in threshold.items():
        print("energy_scale", k, "sum", v["descriptive_sum"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: window_family.py OUTPUT.json")
    main(sys.argv[1])
