#!/usr/bin/env python3
"""Audit the vector paths in the two plots bundled in arXiv:2610.39866v1.

The locally read or downloaded author source is held in memory. It is never
unpacked to disk by this script. The script requires analyze.py and pdftotext.
"""

import argparse
from collections import Counter
import hashlib
import io
import json
import re
import statistics
import sys
import tarfile
import urllib.request
import zlib
from pathlib import Path

import analyze

SOURCE_URL = "https://arxiv.org/src/2610.39866v1"
SOURCE_SHA256 = "24fa271e81de51084b354ed774963bf8fb7f1a84cba4bc49a379342827d3a332"
PLOTS = {"mean": "HEL1OS_Mean_MD_M_X_same_axes.pdf",
         "median": "HEL1OS_Median_MD_M_X_same_axes.pdf"}
BLUE = r"0\.1215686275\s+0\.4666666667\s+0\.7058823529 RG /DeviceRGB cs"
COORD = re.compile(r"^\s*([0-9.]+)\s+([0-9.]+)\s+[ml]\s*$", re.M)


def content_stream(pdf):
    candidates = []
    for raw in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", pdf, re.S):
        try:
            text = zlib.decompress(raw).decode("latin-1")
        except zlib.error:
            continue
        if "0.1215686275 0.4666666667 0.7058823529 RG" in text and "re W n /A2" in text:
            candidates.append(text)
    if len(candidates) != 1:
        raise ValueError(f"Expected one PDF plotting stream, found {len(candidates)}")
    return candidates[0]


def extract_plot(pdf):
    content = content_stream(pdf)
    blocks = re.findall(
        r"q\s+([0-9.]+)\s+([0-9.]+)\s+[0-9.]+\s+[0-9.]+\s+re W n /A2 gs 2 J 1 j 0\.8 w\s+"
        + BLUE + r"(.*?)\nS\s", content, re.S,
    )
    if not blocks:
        raise ValueError("No blue individual paths in PDF")
    origins = {float(y0) for _, y0, _ in blocks}
    if len(origins) != 1:
        raise ValueError("Inconsistent plot axis origin")
    y0 = origins.pop()
    paths = [[(float(x), float(y)) for x, y in COORD.findall(body)] for _, _, body in blocks]
    xs = sorted({x for path in paths for x, _ in path})
    if len(xs) != 4:
        raise ValueError(f"Expected four channels; found {len(xs)}")
    # From Table 1 event 1, both leftmost channels have 2.72%; the blue
    # trajectory has two equal-height points. This fixes units per percent.
    anchors = [p for p in paths if len(p) == 2 and p[0][0] == xs[0] and p[1][0] == xs[1]
               and abs(p[0][1] - p[1][1]) < 1e-6]
    if len(anchors) != 1:
        raise ValueError(f"Expected one 2.72% anchor path, found {len(anchors)}")
    y_per_percent = (anchors[0][0][1] - y0) / 2.72
    sequences = [tuple((analyze.BANDS[xs.index(x)], round((y - y0) / y_per_percent, 2)) for x, y in path)
                 for path in paths]
    possible = re.findall(r"2\.5 w\s+" + BLUE + r"\s+(.*?)\nS", content, re.S)
    candidates = [[(float(x), float(y)) for x, y in COORD.findall(path)] for path in possible]
    candidates = [points for points in candidates if len(points) == 4 and [p[0] for p in points] == xs]
    if len(candidates) != 1:
        raise ValueError(f"Expected one heavy blue summary path, found {len(candidates)}")
    points = candidates[0]
    reported = [(y - y0) / y_per_percent for _, y in points]
    return sequences, reported


def compare_tex_table(tex, events, records):
    """Independently cross-check every parsed PDF value against the TeX table."""
    body = tex.split(r"\endlastfoot", 1)[1].split(r"\end{longtable}", 1)[0]
    number = r"(\d+\.\d+)"
    period = re.compile(r"\$" + number + r"\s*\\pm\s*" + number + r"\$")
    extracted, tex_events, current = {}, {}, None
    for raw in body.split(r"\\"):
        raw = raw.replace(r"\hline", "").strip()
        if not raw:
            continue
        fields = [field.strip() for field in raw.split("&")]
        if len(fields) != 8:
            raise ValueError(f"Unexpected TeX table field count: {len(fields)}")
        if fields[0]:
            current = int(fields[0])
            tex_events[current] = {
                "event_id": current,
                "date": analyze.dt.datetime.strptime(fields[1], "%d %b %y").date().isoformat(),
                "goes_m_subclass": float(fields[2][1:]),
                "no_qpp_reported": fields[3] == "No QPP",
            }
        if fields[3] == "No QPP":
            continue
        band = fields[3].replace("--", "-")
        if band not in analyze.BANDS or current is None:
            raise ValueError("Unexpected TeX table band")
        for component, i in (("P1", 4), ("P2", 6)):
            if not fields[i]:
                continue
            match = period.fullmatch(fields[i])
            if not match:
                raise ValueError("Unexpected TeX period format")
            key = (current, band, component)
            if key in extracted:
                raise ValueError("Duplicate TeX measurement")
            extracted[key] = (float(match.group(1)), float(match.group(2)), float(fields[i + 1]))
    pdf_values = {(r["event_id"], r["band_kev"], r["component"]):
                  (r["period_min"], r["period_sigma_min"], r["modulation_depth_percent"]) for r in records}
    if extracted != pdf_values or tex_events != events:
        raise ValueError("The source TeX and PDF-extracted Table 1 disagree")
    return {"n_events_compared": len(events), "n_component_rows_compared": len(records),
            "event_metadata_and_all_values_match": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    pdf_group = parser.add_mutually_exclusive_group(required=True)
    pdf_group.add_argument("--pdf", type=Path, help="version-pinned published PDF")
    pdf_group.add_argument("--download-pdf", dest="download", action="store_true", help="download the pinned PDF")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--source", type=Path, help="arXiv source tarball")
    group.add_argument("--download-source", action="store_true")
    parser.add_argument("--write-json", type=Path)
    args = parser.parse_args()
    try:
        pdf = analyze.pdf_bytes(args)
        events, records = analyze.read_table(pdf)
        if args.download_source:
            request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "PC-14240-reproducibility/1.0"})
            with urllib.request.urlopen(request, timeout=45) as response:
                src = response.read()
        else:
            src = args.source.read_bytes()
        if hashlib.sha256(src).hexdigest() != SOURCE_SHA256:
            raise ValueError("Wrong author source tarball checksum")
        with tarfile.open(fileobj=io.BytesIO(src), mode="r:gz") as archive:
            plots = {name: archive.extractfile(filename).read() for name, filename in PLOTS.items()}
            tex = archive.extractfile("events_M.tex").read().decode("utf-8")
        table = {}
        for row in records:
            if row["component"] == "P1":
                table.setdefault(row["event_id"], []).append((row["band_kev"], row["modulation_depth_percent"]))
        table_paths = [tuple(table[eid]) for eid in sorted(table)]
        output = {"source_sha256": SOURCE_SHA256, "author_table_p1_events": len(table_paths),
                  "tex_table_crosscheck": compare_tex_table(tex, events, records), "figures": {}}
        for name, data in plots.items():
            paths, summaries = extract_plot(data)
            remaining = Counter(paths)
            for sequence in table_paths:
                remaining[sequence] -= 1
            missing = sum(-count for count in remaining.values() if count < 0)
            extra = sum(count for count in remaining.values() if count > 0)
            computed = []
            for band in analyze.BANDS:
                values = [value for path in paths for channel, value in path if channel == band]
                computed.append((statistics.mean if name == "mean" else statistics.median)(values))
            if max(abs(a - b) for a, b in zip(computed, summaries)) > 0.00005:
                raise ValueError(f"{name} summary does not match extracted paths")
            output["figures"][name] = {"n_m_class_paths": len(paths),
                 "n_paths_matching_table_p1": len(table_paths) - missing,
                 "n_table_p1_paths_missing_from_figure": missing,
                 "n_extra_paths_unmatched_to_table_p1": extra,
                 "channel_counts": [sum(any(b == band for b, _ in path) for path in paths) for band in analyze.BANDS],
                 "summary_from_paths_percent": computed,
                 "summary_from_vector_positions_percent_approx": summaries}
        rendered = json.dumps(output, indent=2, sort_keys=True) + "\n"
        if args.write_json:
            args.write_json.write_text(rendered, encoding="utf-8")
        sys.stdout.write(rendered)
    except (OSError, ValueError, tarfile.TarError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
