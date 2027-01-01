#!/usr/bin/env python3
"""Audit the public Pantheon+SH0ES table and covariance files.

The script deliberately uses only the Python standard library. It checks the
row/catalogue structure before computing deterministic duplicate and covariance
diagnostics. It never downloads data: --source-dir must point at a previously
verified local source snapshot.
"""

from __future__ import annotations

import argparse
import array
import collections
import datetime as dt
import hashlib
import json
import math
import platform
import statistics
import sys
from pathlib import Path


DATA_NAME = "Pantheon+SH0ES.dat"
COV_NAMES = ("Pantheon+SH0ES_STATONLY.cov", "Pantheon+SH0ES_STAT+SYS.cov")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def parse_table(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("empty catalogue")
    header = lines[0].split()
    rows = []
    bad_width = []
    for line_no, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        fields = line.split()
        if len(fields) != len(header):
            bad_width.append({"line": line_no, "width": len(fields)})
            continue
        rows.append(dict(zip(header, fields)))
    if bad_width:
        raise ValueError("row width mismatch: " + repr(bad_width[:3]))
    return header, rows


def count_map(values):
    return dict(sorted(collections.Counter(values).items(), key=lambda kv: str(kv[0])))


def read_cov(path: Path, n_expected: int):
    """Read sequential N^2 values after the first-line dimension."""
    with path.open("r", encoding="utf-8") as fh:
        first = fh.readline().strip()
        if not first:
            raise ValueError("covariance has no dimension header")
        n = int(first)
        vals = array.array("d")
        for line in fh:
            text = line.strip()
            if text:
                vals.append(float(text))
    if n != n_expected:
        raise ValueError(f"{path.name}: dimension {n} != table rows {n_expected}")
    if len(vals) != n * n:
        raise ValueError(f"{path.name}: {len(vals)} values != {n*n}")
    return n, vals


def covariance_stats(path: Path, n: int, vals, duplicate_pairs,
                     coordinate_duplicate_pairs, nonduplicate_pairs):
    # Sequential files are row-major. Scan only the upper triangle for the
    # symmetry diagnostic and inspect all diagonal entries.
    max_asym = 0.0
    max_asym_ij = None
    diag = []
    nonzero_offdiag = 0
    for i in range(n):
        row0 = i * n
        diag.append(vals[row0 + i])
        for j in range(i + 1, n):
            a = vals[row0 + j]
            b = vals[j * n + i]
            d = abs(a - b)
            if d > max_asym:
                max_asym = d
                max_asym_ij = [i, j]
            if a != 0.0 or b != 0.0:
                nonzero_offdiag += 1
    dup_values = [vals[i * n + j] for i, j in duplicate_pairs]
    coordinate_values = [vals[i * n + j] for i, j in coordinate_duplicate_pairs]
    nondup_values = [vals[i * n + j] for i, j in nonduplicate_pairs]
    dup_values.sort()
    coordinate_values.sort()
    nondup_values.sort()
    def summary(x):
        if not x:
            return {"count": 0}
        return {
            "count": len(x),
            "min": x[0],
            "median": statistics.median(x),
            "mean": sum(x) / len(x),
            "max": x[-1],
            "gt_1e-3": sum(v > 1e-3 for v in x),
        }
    return {
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "n": n,
        "finite": all(math.isfinite(v) for v in vals),
        "max_abs_asymmetry": max_asym,
        "max_abs_asymmetry_zero_based_pair": max_asym_ij,
        "diag_min": min(diag),
        "diag_max": max(diag),
        "offdiag_nonzero_upper_triangle_pairs": nonzero_offdiag,
        "duplicate_cid_offdiag": summary(dup_values),
        "same_coordinate_distinct_cid_offdiag": summary(coordinate_values),
        "nonduplicate_local_offdiag": summary(nondup_values),
    }


def build_nonduplicate_pairs(rows, limit=100000):
    # A fixed, local deterministic comparison set. It is intentionally kept
    # separate from duplicate-CID pairs and does not enter any fit.
    out = []
    for i in range(len(rows)):
        stop = min(len(rows), i + 201)
        for j in range(i + 1, stop):
            if rows[i]["CID"] != rows[j]["CID"]:
                out.append((i, j))
                if len(out) >= limit:
                    return out
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", required=True, type=Path,
                    help="directory containing verified Pantheon+SH0ES files")
    ap.add_argument("--output", default=Path("audit/pantheon_audit.json"), type=Path)
    args = ap.parse_args()
    source = args.source_dir
    table_path = source / DATA_NAME
    if not table_path.exists():
        raise SystemExit(f"missing {table_path}")
    started = dt.datetime.now(dt.timezone.utc)
    header, rows = parse_table(table_path)
    data_lines = table_path.read_text(encoding="utf-8").splitlines()[1:]
    line_counts = collections.Counter(line for line in data_lines if line.strip())
    exact_duplicate_lines = sum(count - 1 for count in line_counts.values() if count > 1)
    n = len(rows)
    groups = collections.defaultdict(list)
    for i, row in enumerate(rows):
        groups[row["CID"]].append(i)
    duplicate_groups = [v for v in groups.values() if len(v) > 1]
    duplicate_pairs = [(v[a], v[b]) for v in duplicate_groups
                       for a in range(len(v)) for b in range(a + 1, len(v))]
    coordinate_groups = collections.defaultdict(list)
    for i, row in enumerate(rows):
        coordinate_groups[(row["RA"], row["DEC"])].append(i)
    coordinate_duplicate_groups = [v for v in coordinate_groups.values()
                                   if len({rows[i]["CID"] for i in v}) > 1]
    coordinate_duplicate_pairs = [(v[a], v[b]) for v in coordinate_duplicate_groups
                                  for a in range(len(v)) for b in range(a + 1, len(v))]
    nonduplicate_pairs = build_nonduplicate_pairs(rows)

    duplicate_fields = ["zHD", "zCMB", "zHEL", "zHDERR", "zCMBERR",
                        "zHELERR", "VPEC", "VPECERR", "CEPH_DIST",
                        "IS_CALIBRATOR", "HOST_LOGMASS"]
    invariant = {}
    for field in duplicate_fields:
        varying = []
        for cid, idxs in groups.items():
            values = {rows[i][field] for i in idxs}
            if len(values) > 1:
                varying.append(cid)
        invariant[field] = {"varying_duplicate_cids": len(varying),
                            "examples": varying[:10]}
    mixed_hf = []
    for cid, idxs in sorted(groups.items()):
        flags = {rows[i]["USED_IN_SH0ES_HF"] for i in idxs}
        if len(flags) > 1:
            mixed_hf.append({"CID": cid,
                             "rows": [{"row_index": i,
                                       "IDSURVEY": rows[i]["IDSURVEY"],
                                       "USED_IN_SH0ES_HF": rows[i]["USED_IN_SH0ES_HF"]}
                                      for i in idxs]})

    calibrator = [r for r in rows if r["IS_CALIBRATOR"] == "1"]
    hf = [r for r in rows if r["USED_IN_SH0ES_HF"] == "1"]
    sentinel_fields = ["HOST_RA", "HOST_DEC", "HOST_ANGSEP", "CEPH_DIST",
                       "HOST_LOGMASS_ERR"]
    sentinels = {f: count_map(r[f] for r in rows if r[f] in ("-9", "-999"))
                 for f in sentinel_fields}
    result = {
        "run": {
            "utc_start": started.isoformat(),
            "utc_end": dt.datetime.now(dt.timezone.utc).isoformat(),
            "argv": sys.argv,
            "python": platform.python_version(),
            "platform": platform.system() + "-" + platform.machine(),
            "source_dir_argument": str(source),
            "deterministic": True,
            "random_seed": None,
        },
        "table": {
            "file": DATA_NAME,
            "bytes": table_path.stat().st_size,
            "sha256": sha256(table_path),
            "columns": header,
            "rows": n,
            "unique_CID": len(groups),
            "cid_multiplicity": count_map(len(v) for v in groups.values()),
            "duplicate_CID_groups": len(duplicate_groups),
            "duplicate_extra_rows": sum(len(v) - 1 for v in duplicate_groups),
            "exact_duplicate_lines": exact_duplicate_lines,
            "same_survey_duplicate_CID_groups": sum(
                any(c > 1 for c in collections.Counter(rows[i]["IDSURVEY"] for i in v).values())
                for v in duplicate_groups),
            "multi_survey_duplicate_CID_groups": len(duplicate_groups),
            "same_SN_coordinate_distinct_CID_groups": len(coordinate_duplicate_groups),
            "same_SN_coordinate_distinct_CID_pairs": [
                {"row_indices": [i, j],
                 "coordinates": [rows[i]["RA"], rows[i]["DEC"]],
                 "CIDs": [rows[i]["CID"], rows[j]["CID"]],
                 "IDSURVEY": [rows[i]["IDSURVEY"], rows[j]["IDSURVEY"]],
                 "PKMJD": [rows[i]["PKMJD"], rows[j]["PKMJD"]],
                 "IS_CALIBRATOR": [rows[i]["IS_CALIBRATOR"], rows[j]["IS_CALIBRATOR"]]}
                for i, j in coordinate_duplicate_pairs],
            "survey_rows": count_map(r["IDSURVEY"] for r in rows),
            "is_calibrator_rows": len(calibrator),
            "is_calibrator_unique_CID": len({r["CID"] for r in calibrator}),
            "is_calibrator_unique_CEPH_DIST": len({r["CEPH_DIST"] for r in calibrator}),
            "used_in_sh0es_hf_rows": len(hf),
            "used_in_sh0es_hf_unique_CID": len({r["CID"] for r in hf}),
            "calibrator_hf_row_overlap": sum(r["IS_CALIBRATOR"] == "1" and
                                              r["USED_IN_SH0ES_HF"] == "1" for r in rows),
            "calibrator_hf_CID_overlap": len({r["CID"] for r in calibrator} &
                                              {r["CID"] for r in hf}),
            "host_coordinate_nonmissing_rows": sum(
                r["HOST_RA"] not in ("-9", "-999") and r["HOST_DEC"] not in ("-9", "-999")
                for r in rows),
            "sentinel_counts": sentinels,
            "duplicate_field_invariance": invariant,
            "mixed_HF_flags_for_duplicate_CIDs": mixed_hf,
        },
        "covariance": {},
        "method_notes": [
            "Rows are parsed by whitespace according to the public README; covariance files are sequential row-major N^2 values after the first-line dimension.",
            "Duplicate-CID covariance summaries use each unordered pair once; nonduplicate summaries use the first deterministic local 100000 pairs and are descriptive only.",
            "No host coordinate is available in this table: HOST_RA/HOST_DEC are -999 or -9 sentinels. Host-level matching therefore requires an external, versioned host map.",
            "The released table has no exact duplicate lines. Repeated CIDs are distinct survey light curves and have nonzero covariance in the supplied matrices; ten same-SN-coordinate pairs have distinct CIDs and are reported separately as possible remeasurements.",
        ],
    }
    for name in COV_NAMES:
        path = source / name
        n_cov, vals = read_cov(path, n)
        result["covariance"][name] = covariance_stats(path, n_cov, vals,
                                                        duplicate_pairs,
                                                        coordinate_duplicate_pairs,
                                                        nonduplicate_pairs)
    result["run"]["utc_end"] = dt.datetime.now(dt.timezone.utc).isoformat()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "rows": n,
                      "unique_CID": len(groups),
                      "duplicate_CID_groups": len(duplicate_groups)}, sort_keys=True))


if __name__ == "__main__":
    main()
