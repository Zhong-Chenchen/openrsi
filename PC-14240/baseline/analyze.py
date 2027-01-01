#!/usr/bin/env python3
"""Reproduce an event-level analysis of Kanaujiya et al. 2026, Table 1.

Reads the author's version-pinned PDF, not a checked-in copy of the data.
All computations use only Python's standard library and one pdftotext process.
"""

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import random
import re
import statistics
import subprocess
import sys
import urllib.request
from pathlib import Path

URL = "https://arxiv.org/pdf/2610.39866v1"
PDF_SHA256 = "85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b"
BANDS = ("8-11", "11-14", "14-17", "17-20")
EVENT = re.compile(r"^\s*(\d+)\s+(\d+\s+[A-Z][a-z]{2}\s+\d{2})\s+M(\d+\.\d+)\s+(.*)$")
MEASUREMENT = re.compile(
    r"\b(8.11|11.14|14.17|17.20)\s+(\d+\.\d+)\s*±\s*(\d+\.\d+)\s+(\d+\.\d+)"
    r"(?:\s+(\d+\.\d+)\s*±\s*(\d+\.\d+)\s+(\d+\.\d+))?"
)


def pdf_bytes(args):
    if args.download:
        request = urllib.request.Request(URL, headers={"User-Agent": "PC-14240-reproducibility/1.0"})
        with urllib.request.urlopen(request, timeout=45) as response:
            pdf = response.read()
    else:
        pdf = args.pdf.read_bytes()
    digest = hashlib.sha256(pdf).hexdigest()
    if digest != PDF_SHA256:
        raise ValueError(f"Unexpected PDF SHA-256: {digest}; expected {PDF_SHA256}")
    return pdf


def read_table(pdf):
    # Page 5 contains the first part; page 6 begins in the middle of event 5.
    proc = subprocess.run(
        ["pdftotext", "-layout", "-f", "5", "-l", "6", "-", "-"],
        input=pdf, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    text = proc.stdout.decode("utf-8")
    if "APPENDIX" not in text or "Table 1" not in text:
        raise ValueError("Cannot identify Table 1 in extracted PDF text")
    events, measurements = {}, []
    current = None
    for line in text.splitlines():
        e = EVENT.match(line)
        if e:
            event_id = int(e.group(1))
            if event_id in events:
                raise ValueError(f"duplicate event {event_id}")
            current = event_id
            events[event_id] = {
                "event_id": event_id,
                "date": dt.datetime.strptime(e.group(2), "%d %b %y").date().isoformat(),
                "goes_m_subclass": float(e.group(3)),
                "no_qpp_reported": "No QPP" in e.group(4),
            }
        match = MEASUREMENT.search(line)
        if not match:
            continue
        if current is None:
            raise ValueError("measurement found before first event")
        band = match.group(1).replace("–", "-").replace("—", "-")
        if band not in BANDS:
            raise ValueError(f"Unexpected band {band}")
        for component, offset in (("P1", 2), ("P2", 5)):
            if match.group(offset) is None:
                continue
            measurements.append({
                **events[current], "band_kev": band, "component": component,
                "period_min": float(match.group(offset)),
                "period_sigma_min": float(match.group(offset + 1)),
                "modulation_depth_percent": float(match.group(offset + 2)),
            })
    validate(events, measurements)
    return events, measurements


def validate(events, measurements):
    if sorted(events) != list(range(1, 19)):
        raise ValueError(f"Expected event ids 1..18; found {sorted(events)}")
    if [e["event_id"] for e in events.values() if e["no_qpp_reported"]] != [11]:
        raise ValueError("Expected the event 11 'No QPP' entry")
    keys = [(r["event_id"], r["band_kev"], r["component"]) for r in measurements]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate event, band, component")
    p1_counts = [sum(r["band_kev"] == b and r["component"] == "P1" for r in measurements) for b in BANDS]
    p2_counts = [sum(r["band_kev"] == b and r["component"] == "P2" for r in measurements) for b in BANDS]
    if p1_counts != [16, 16, 13, 14] or p2_counts != [5, 5, 5, 5]:
        raise ValueError(f"Unexpected Table 1 row counts: P1={p1_counts}, P2={p2_counts}")
    # Cross-page continuation and a row on each page, manually read from the PDF.
    checks = {(1, "8-11", "P1"): (1.30, 2.72), (5, "17-20", "P2"): (3.09, 5.41),
              (14, "8-11", "P1"): (1.95, 13.99), (18, "17-20", "P2"): (3.68, 14.30)}
    for key, expected in checks.items():
        row = next((r for r in measurements if (r["event_id"], r["band_kev"], r["component"]) == key), None)
        if row is None or (row["period_min"], row["modulation_depth_percent"]) != expected:
            raise ValueError(f"Failed independent visual spot check: {key}")


def ranks(values):
    indices = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    start = 0
    while start < len(values):
        stop = start + 1
        while stop < len(values) and values[indices[stop]] == values[indices[start]]:
            stop += 1
        rank = (start + 1 + stop) / 2
        for index in indices[start:stop]:
            out[index] = rank
        start = stop
    return out


def pearson(x, y):
    xm, ym = statistics.mean(x), statistics.mean(y)
    dx, dy = [v - xm for v in x], [v - ym for v in y]
    denom = math.sqrt(sum(v * v for v in dx) * sum(v * v for v in dy))
    return sum(a * b for a, b in zip(dx, dy)) / denom if denom else None


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def correlation_with_uncertainty(x, y, seed=14240, n_perm=100000, n_boot=10000):
    rx, ry = ranks(x), ranks(y)
    obs = pearson(rx, ry)
    rng = random.Random(seed)
    # Rank ties are fixed in permutation tests; +1 prevents reporting zero p.
    shuffled = ry.copy()
    extreme = 0
    for _ in range(n_perm):
        rng.shuffle(shuffled)
        value = pearson(rx, shuffled)
        extreme += abs(value) >= abs(obs) - 1e-12
    p_perm = (extreme + 1) / (n_perm + 1)
    rng = random.Random(seed + 1)
    boot = []
    n = len(x)
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        r = spearman([x[j] for j in idx], [y[j] for j in idx])
        if r is not None:
            boot.append(r)
    boot.sort()
    if len(boot) < n_boot * 0.95:
        raise ValueError("Too many bootstrap resamples had undefined correlation")
    lo = boot[math.floor(0.025 * (len(boot) - 1))]
    hi = boot[math.floor(0.975 * (len(boot) - 1))]
    loo = [spearman(x[:i] + x[i+1:], y[:i] + y[i+1:]) for i in range(n)]
    return {"spearman_rho": obs, "permutation_p_two_sided": p_perm,
            "permutations": n_perm, "bootstrap_replicates": n_boot,
            "bootstrap_seed": seed + 1, "permutation_seed": seed,
            "bootstrap_95_percentile": [lo, hi], "leave_one_out_range": [min(loo), max(loo)]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--pdf", type=Path, help="local arXiv v1 PDF")
    source.add_argument("--download", action="store_true", help="download the pinned PDF over HTTPS")
    ap.add_argument("--write-csv", type=Path, help="optional local derived table; do not redistribute")
    ap.add_argument("--write-json", type=Path, help="optional output with aggregate results")
    args = ap.parse_args()
    try:
        pdf = pdf_bytes(args)
        events, records = read_table(pdf)
        p1 = [r for r in records if r["component"] == "P1"]
        bands = {}
        for band in BANDS:
            rows = [r for r in p1 if r["band_kev"] == band]
            x = [r["goes_m_subclass"] for r in rows]
            md = [r["modulation_depth_percent"] for r in rows]
            period = [r["period_min"] for r in rows]
            all_depth = [r["modulation_depth_percent"] for r in records if r["band_kev"] == band]
            bands[band] = {"n_events_p1": len(rows), "p1_mean_depth_percent": statistics.mean(md),
                "p1_median_depth_percent": statistics.median(md),
                "p1_p2_n_components": len(all_depth), "p1_p2_mean_depth_percent": statistics.mean(all_depth),
                "p1_p2_median_depth_percent": statistics.median(all_depth),
                "p1_spearman_class_vs_depth": spearman(x, md),
                "p1_spearman_class_vs_period": spearman(x, period)}
        primary = [r for r in p1 if r["band_kev"] == "8-11"]
        x = [r["goes_m_subclass"] for r in primary]
        y = [r["modulation_depth_percent"] for r in primary]
        per_event = {}
        for row in p1:
            per_event.setdefault(row["event_id"], {})[row["band_kev"]] = row["modulation_depth_percent"]
        paired = [(v["8-11"], v["17-20"]) for v in per_event.values() if "8-11" in v and "17-20" in v]
        positive = sum(hi > lo for lo, hi in paired)
        negative = sum(hi < lo for lo, hi in paired)
        n_nonzero = positive + negative
        sign_p = min(1.0, 2 * sum(math.comb(n_nonzero, k) for k in range(min(positive, negative) + 1)) / (2 ** n_nonzero))
        # Post-hoc diagnostics only: alter the component selection or remove
        # the three largest observed depths. These are not independent tests.
        p2_primary = {r["event_id"]: r for r in records if r["band_kev"] == "8-11" and r["component"] == "P2"}
        alternate = [p2_primary.get(r["event_id"], r) for r in primary]
        without_three = sorted(primary, key=lambda r: r["modulation_depth_percent"])[:-3]
        out = {"source": {"arxiv": "2610.39866v1", "url": URL, "sha256": PDF_SHA256,
                          "extracted_pdf_pages": [5, 6]},
               "n_events_total": len(events), "events_without_qpp_reported": [11],
               "n_events_with_any_p1": len(per_event), "band_summaries": bands,
               "exploratory_8_11_p1_goes_m_subclass_vs_depth": correlation_with_uncertainty(x, y),
               "post_hoc_sensitivity_8_11": {
                   "p2_if_available_else_p1_rho": spearman(
                       [r["goes_m_subclass"] for r in alternate],
                       [r["modulation_depth_percent"] for r in alternate]),
                   "remove_three_largest_depths_rho": spearman(
                       [r["goes_m_subclass"] for r in without_three],
                       [r["modulation_depth_percent"] for r in without_three])},
               "paired_8_11_to_17_20_p1": {"n_events": len(paired), "increased": positive,
                   "decreased": negative, "tied": len(paired) - n_nonzero,
                   "sign_test_p_two_sided": sign_p,
                   "median_high_to_low_ratio": statistics.median([hi / lo for lo, hi in paired])},
               "interpretation": "Selected measurements; phase, completeness, detectability and measurement errors are not established."}
        if args.write_csv:
            args.write_csv.parent.mkdir(parents=True, exist_ok=True)
            with args.write_csv.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(records[0]))
                writer.writeheader()
                # Preserve the explicit non-detection as one empty measurement
                # row, so a consumer cannot mistake the 17 detections for the
                # full 18-event Table 1 cohort.
                no_qpp_rows = [{**e, "band_kev": "", "component": "", "period_min": "",
                                "period_sigma_min": "", "modulation_depth_percent": ""}
                               for e in events.values() if e["no_qpp_reported"]]
                writer.writerows(sorted(records + no_qpp_rows,
                                        key=lambda r: (r["event_id"], r["band_kev"], r["component"])))
        rendered = json.dumps(out, indent=2, sort_keys=True) + "\n"
        if args.write_json:
            args.write_json.parent.mkdir(parents=True, exist_ok=True)
            args.write_json.write_text(rendered, encoding="utf-8")
        sys.stdout.write(rendered)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
