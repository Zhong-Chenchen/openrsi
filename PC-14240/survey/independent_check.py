#!/usr/bin/env python3
"""Independently audit PC-14240 from the paper's archived LaTeX source.

Requires numpy and scipy.  The source archive is a separately obtained,
version-pinned upstream input; no data from baseline/analyze.py are imported.
Optional baseline CSV and selection JSON are *comparison* inputs only.
No source table is written or redistributed.
"""

import argparse
import csv
import datetime
import hashlib
import io
import itertools
import json
import math
import os
import random
import tarfile
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binomtest, rankdata, spearmanr

SOURCE_SHA256 = "24fa271e81de51084b354ed774963bf8fb7f1a84cba4bc49a379342827d3a332"
TEX_SHA256 = "3990f235f6081a750f2f188b775e751a4b6e937c66aab5b636dd4efdff976cd6"
BANDS = ("8-11", "11-14", "14-17", "17-20")


def read_author_source(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected author source archive SHA-256")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        tex = archive.extractfile("events_M.tex").read()
    if hashlib.sha256(tex).hexdigest() != TEX_SHA256:
        raise ValueError("Unexpected events_M.tex SHA-256")
    body = tex.decode("utf-8").split(r"\endlastfoot", 1)[1]
    rows, events, current = [], {}, None
    for chunk in body.split(r"\\"):
        chunk = chunk.replace(r"\hline", "").strip()
        if "&" not in chunk:
            continue
        cells = [x.strip() for x in chunk.split("&")]
        if len(cells) != 8:
            raise ValueError(f"Expected 8 table cells, found {len(cells)}")
        if cells[0]:
            current = int(cells[0])
            if current in events:
                raise ValueError("Duplicate event header")
            events[current] = {
                "date": datetime.datetime.strptime(cells[1], "%d %b %y").date().isoformat(),
                "class": float(cells[2].removeprefix("M")),
                "no_qpp": cells[3] == "No QPP",
            }
        if cells[3] == "No QPP":
            continue
        if current is None:
            raise ValueError("Data preceded first event")
        band = cells[3].replace("--", "-")
        if band not in BANDS:
            raise ValueError(f"Unexpected energy band {band}")
        for which, col in (("P1", 4), ("P2", 6)):
            if not cells[col]:
                continue
            a, b = cells[col].strip("$").split(r"\pm")
            rows.append({"event_id": current, "date": events[current]["date"],
                         "class": events[current]["class"], "band": band,
                         "component": which, "period": float(a), "sigma": float(b),
                         "depth": float(cells[col + 1])})
    if sorted(events) != list(range(1, 19)) or [n for n in events if events[n]["no_qpp"]] != [11]:
        raise ValueError("Unexpected source event IDs or No QPP entry")
    keys = [(x["event_id"], x["band"], x["component"]) for x in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate event/band/component")
    return events, rows


def compare_pdf_extraction(events, source_rows, csv_file):
    with csv_file.open(newline="", encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))
    parsed = {}
    for r in csv_rows:
        if r["no_qpp_reported"] == "True":
            event = events[int(r["event_id"])]
            if not event["no_qpp"] or r["date"] != event["date"] or float(r["goes_m_subclass"]) != event["class"]:
                raise AssertionError("No-QPP event metadata disagree with source")
            if any(r[x] for x in ("band_kev", "component", "period_min", "period_sigma_min", "modulation_depth_percent")):
                raise AssertionError("No-QPP event contains unexpected values")
            continue
        key = (int(r["event_id"]), r["band_kev"], r["component"])
        if key in parsed:
            raise ValueError("Duplicate CSV key")
        parsed[key] = (r["date"], float(r["goes_m_subclass"]), float(r["period_min"]),
                       float(r["period_sigma_min"]), float(r["modulation_depth_percent"]))
    truth = {(r["event_id"], r["band"], r["component"]):
             (r["date"], r["class"], r["period"], r["sigma"], r["depth"]) for r in source_rows}
    mismatches = [str(k) for k in sorted(set(truth) | set(parsed)) if truth.get(k) != parsed.get(k)]
    if mismatches:
        raise AssertionError(f"PDF / author TeX row mismatches: {mismatches}")
    return {"rows_compared": len(parsed), "row_mismatches": 0,
            "fields": ["event", "date", "GOES class", "band", "component", "period", "period uncertainty", "depth"]}


def extrema(y, gamma):
    """Enumerate all 2**n box vertices, independent of the sorted-cut algorithm."""
    vertices = np.array(list(itertools.product((1., gamma), repeat=len(y))))
    averages = (vertices @ np.asarray(y)) / vertices.sum(axis=1)
    return float(averages.min()), float(averages.max())


def bounds(low, high, gamma):
    lmin, lmax = extrema(low, gamma)
    hmin, hmax = extrema(high, gamma)
    return hmin - lmax, hmax - lmin


def independent_permutation_p(x, y, n, seed):
    rng = np.random.default_rng(seed)
    rx, ry = rankdata(x), rankdata(y)
    rx, ry = rx-rx.mean(), ry-ry.mean()
    denominator = math.sqrt(float((rx @ rx)*(ry @ ry)))
    observed = float((rx @ ry)/denominator)
    extreme, left = 0, n
    while left:
        batch = min(20000, left)
        shuffled = np.argsort(rng.random((batch, len(ry))), axis=1)
        values = (ry[shuffled] @ rx)/denominator
        extreme += int(np.count_nonzero(np.abs(values) >= abs(observed)-1e-12))
        left -= batch
    return {"rho": observed, "p_two_sided": (extreme+1)/(n+1), "extreme": extreme,
            "permutations": n, "seed": seed}


def selection_audit(rows, n_boot, seed):
    sample = [r for r in rows if r["band"] == "8-11" and r["component"] == "P1"]
    low = [math.log(r["depth"]) for r in sample if r["class"] < 5]
    high = [math.log(r["depth"]) for r in sample if r["class"] >= 5]
    if len(low) != 8 or len(high) != 8:
        raise ValueError(f"Unexpected group sizes {len(low)}, {len(high)}")
    rng = random.Random(seed)
    low_boot, high_boot = [], []
    for _ in range(n_boot):
        low_boot.append([rng.choice(low) for _ in low])
        high_boot.append([rng.choice(high) for _ in high])
    low_boot, high_boot = np.asarray(low_boot), np.asarray(high_boot)
    output = {}
    for gamma in (1., 1.25, 1.5, 2., 3., 5.):
        lowv, highv = bounds(low, high, gamma)
        weights = np.array(list(itertools.product((1., gamma), repeat=8)))
        # Each bootstrap row is one independently resampled flare group.
        lm = (low_boot @ weights.T) / weights.sum(axis=1)
        hm = (high_boot @ weights.T) / weights.sum(axis=1)
        lboot = hm.min(axis=1) - lm.max(axis=1)
        hboot = hm.max(axis=1) - lm.min(axis=1)
        output[str(gamma)] = {
            "log_contrast_interval": [lowv, highv],
            "geometric_depth_ratio_interval": [math.exp(lowv), math.exp(highv)],
            "percentile_95_for_lower_log_endpoint": np.quantile(lboot, [.025,.975]).tolist(),
            "percentile_95_for_upper_log_endpoint": np.quantile(hboot, [.025,.975]).tolist(),
        }
    threshold = brentq(lambda g: bounds(low, high, g)[1], 1., 1000.)
    return {"groups": [len(low), len(high)], "bounds": output, "threshold": threshold,
            "bootstrap_replicates": n_boot, "bootstrap_seed": seed}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True, help="pinned arXiv v1 source archive")
    p.add_argument("--baseline-csv", type=Path, help="optional PDF-derived table for rowwise comparison")
    p.add_argument("--selection-json", type=Path, help="optional program output for comparison")
    p.add_argument("--replicates", type=int, default=5000)
    p.add_argument("--seed", type=int, default=14242)
    p.add_argument("--permutations", type=int, default=200000)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    events, rows = read_author_source(args.source)
    perband = {}
    for band in BANDS:
        rs = [r for r in rows if r["band"] == band]
        p1 = [r for r in rs if r["component"] == "P1"]
        x, md, period = ([r[k] for r in p1] for k in ("class", "depth", "period"))
        perband[band] = {"n_p1":len(p1), "n_components":len(rs),
            "mean_p1":float(np.mean(md)), "median_p1":float(np.median(md)),
            "mean_all":float(np.mean([r["depth"] for r in rs])),
            "median_all":float(np.median([r["depth"] for r in rs])),
            "rho_class_depth":float(spearmanr(x,md).statistic),
            "rho_class_period":float(spearmanr(x,period).statistic)}
    primary = [r for r in rows if r["band"] == "8-11" and r["component"] == "P1"]
    x, y = ([r[k] for r in primary] for k in ("class", "depth"))
    eventband = {(r["event_id"],r["band"]):r["depth"] for r in rows if r["component"] == "P1"}
    paired = [(eventband[(i,"8-11")],eventband[(i,"17-20")]) for i in events
              if (i,"8-11") in eventband and (i,"17-20") in eventband]
    increases = sum(b>a for a,b in paired)
    out = {"source_archive_sha256":SOURCE_SHA256, "source_table_sha256":TEX_SHA256,
           "number_of_events":len(events), "no_qpp_events":[n for n in events if events[n]["no_qpp"]],
           "bands":perband,
           "class_depth_8_11": {"scipy_spearman":float(spearmanr(x,y).statistic),
                                 "scipy_asymptotic_p_two_sided":float(spearmanr(x,y).pvalue),
                                 "permutation":independent_permutation_p(x,y,args.permutations,91826)},
           "paired": {"n":len(paired), "increases":increases,
                      "sign_p_two_sided":float(binomtest(increases,len(paired),.5).pvalue),
                      "median_ratio":float(np.median([b/a for a,b in paired]))},
           "selection_audit":selection_audit(rows,args.replicates,args.seed)}
    if args.baseline_csv:
        out["pdf_source_comparison"] = compare_pdf_extraction(events,rows,args.baseline_csv)
    if args.selection_json:
        orig = json.loads(args.selection_json.read_text())
        if orig["bootstrap_seed"] != args.seed or orig["bootstrap_replicates"] != args.replicates:
            raise ValueError("Bootstrap seed/count differ from supplied selection JSON")
        for gamma, result in out["selection_audit"]["bounds"].items():
            for key, computed in result.items():
                np.testing.assert_allclose(computed,orig["bounds"][gamma][key],rtol=1e-11,atol=1e-11)
        np.testing.assert_allclose(out["selection_audit"]["threshold"],
                                   orig["smallest_gamma_allowing_nonnegative_contrast"],atol=1e-10)
        out["selection_json_comparison"] = "all six interval pairs, 12 endpoint quantile pairs, and threshold agree"
    rendered = json.dumps(out,indent=2,sort_keys=True)+"\n"
    if args.output:
        args.output.write_text(rendered,encoding="utf-8")
    print(rendered,end="")


if __name__ == "__main__":
    main()
