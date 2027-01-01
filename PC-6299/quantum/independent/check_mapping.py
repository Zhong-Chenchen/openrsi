#!/usr/bin/env python3
"""Independently audit two 2DEG states and a published-curve baseline.

The input consists of public RODARE figure tables.  No numerical integration
or PIMC simulation is performed.  Only the Python standard library is used.
"""
import argparse
import bisect
import csv
import hashlib
import json
import re
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 40
D = Decimal
if not __debug__:
    raise RuntimeError("Run without -O: this audit relies on assertions")
STATES = [("a", 1, 4, ("N=54", "N=34")),
          ("b", 4, 4, ("N=54", "N=34")),
          ("c", 10, 4, ("N=54", "N=34")),
          ("d", 1, 1, ("N=14",)),
          ("e", 4, 1, ("N=44", "N=34")),
          ("f", 10, 1, ("N=54", "N=34"))]
TEMPERATURES = ("16", "8", "4", "2", "1", "0.5")


def read_curves(path):
    """Parse independently of the baseline script; validate all structure."""
    result = []
    current = None
    for raw in path.read_text().splitlines():
        line = raw.strip()
        match = re.fullmatch(r"# Curve (\d+) of (\d+), (\d+) points", line)
        if match:
            if current is not None:
                assert len(current["points"]) == current["n"]
            index, total, count = map(int, match.groups())
            assert index == len(result)
            current = {"n": count, "total": total, "points": []}
            result.append(current)
        elif line.startswith("# Curve title:"):
            assert current is not None and "title" not in current
            current["title"] = line.split(":", 1)[1].strip().strip('"')
        elif line and not line.startswith("#"):
            assert current is not None
            fields = line.split()
            assert fields[-1] in ("i", "o") and len(fields) in (3, 5)
            current["points"].append(tuple(D(x) for x in fields[:-1]))
    assert result
    assert len(result[-1]["points"]) == result[-1]["n"]
    assert all(c["total"] == len(result) and "title" in c for c in result)
    assert len({c["title"] for c in result}) == len(result)
    for curve in result:
        pts = curve["points"]
        assert all(len(p) == len(pts[0]) for p in pts)
        assert all(a[0] < b[0] for a, b in zip(pts, pts[1:]))
        if len(pts[0]) == 4:
            assert all(min(p[2:]) <= p[1] <= max(p[2:]) for p in pts)
    return result


def verify_inputs(input_dir, manifest):
    entries = json.loads(manifest.read_text())
    by_name = {e["name"]: e for e in entries}
    assert len(by_name) == len(entries)
    names = ["2D_Fig2" + s[0] + ".txt" for s in STATES] + ["Annalen_Fig7.txt"]
    verified = []
    for name in names:
        data = (input_dir / name).read_bytes()
        entry = by_name[name]
        digest = hashlib.sha256(data).hexdigest()
        assert len(data) == entry["size"] and digest == entry["sha256"], name
        verified.append({"name": name, "bytes": len(data), "sha256": digest})
    return verified


def bracket(points, x):
    i = bisect.bisect_left([p[0] for p in points], x)
    if i < len(points) and points[i][0] == x:
        return i, i, D(0)
    if i == 0 or i == len(points):
        raise ValueError(f"{x} is outside the tabulated range")
    lo, hi = i - 1, i
    return lo, hi, (x - points[lo][0]) / (points[hi][0] - points[lo][0])


def linear(points, x):
    lo, hi, w = bracket(points, x)
    if lo == hi:
        return points[lo], points[lo][0], points[hi][0], w
    p, q = points[lo], points[hi]
    out = tuple((1 - w) * u + w * v for u, v in zip(p, q))
    return out, p[0], q[0], w


def pchip_value(points, x):
    """Local monotone PCHIP value; a sensitivity check, not an error bound."""
    lo, hi, t = bracket(points, x)
    if lo == hi:
        return points[lo][1]
    if lo == 0 or hi == len(points) - 1:
        raise ValueError("PCHIP check requires one neighbor on each side")

    def secant(i):
        p, q = points[i], points[i + 1]
        return (q[1] - p[1]) / (q[0] - p[0])

    def derivative(i):
        left, right = secant(i - 1), secant(i)
        if left * right <= 0:
            return D(0)
        hl = points[i][0] - points[i - 1][0]
        hr = points[i + 1][0] - points[i][0]
        w1, w2 = 2 * hr + hl, hr + 2 * hl
        return (w1 + w2) / (w1 / left + w2 / right)

    h = points[hi][0] - points[lo][0]
    return ((2*t**3 - 3*t**2 + 1)*points[lo][1]
            + (t**3 - 2*t**2 + t)*h*derivative(lo)
            + (-2*t**3 + 3*t**2)*points[hi][1]
            + (t**3 - t**2)*h*derivative(hi))


def metrics(points, model):
    selected = [p for p in points if D(0) < p[0] <= D(6)]
    assert selected
    delta = [linear(model, p[0])[0][1] - p[1] for p in selected]
    n = D(len(delta))
    return (len(delta), sum(abs(x) for x in delta)/n,
            (sum(x*x for x in delta)/n).sqrt(), sum(delta)/n,
            max(abs(x) for x in delta))


def write_rows(path, rows):
    assert rows
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input-dir", required=True, type=Path)
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--baseline", required=True, type=Path)
    ap.add_argument("--output-dir", required=True, type=Path)
    args = ap.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    verified = verify_inputs(args.input_dir, args.manifest)
    curves = {name: read_curves(args.input_dir/name) for name in
              [e["name"] for e in verified]}

    labels = []
    recalc = {}
    for letter, rs, theta, pimc_names in STATES:
        filename = "2D_Fig2" + letter + ".txt"
        data = curves[filename]
        expected = [*pimc_names, "HNC", "STLS", "RPA"]
        assert [c["title"] for c in data] == expected
        by_title = {c["title"]: c["points"] for c in data}
        for index, c in enumerate(data):
            labels.append({"file": filename, "curve_index": index,
                           "title": c["title"], "points": c["n"]})
        for name in pimc_names:
            for model in ("HNC", "STLS", "RPA"):
                recalc[("4982/Fig2" + letter, str(rs), str(theta), name, model)] = \
                    metrics(by_title[name], by_title[model])

    data = curves["Annalen_Fig7.txt"]
    data_titles = ["{/Symbol Q}="+t for t in TEMPERATURES]
    # The HNC curves are in a different physical order than the data curves.
    hnc_order = ("16", "1", "2", "4", "8", "0.5")
    expected = data_titles + ["HNC, {/Symbol Q}="+t for t in hnc_order]
    assert [c["title"] for c in data] == expected
    for index, c in enumerate(data):
        labels.append({"file": "Annalen_Fig7.txt", "curve_index": index,
                       "title": c["title"], "points": c["n"]})
    by_title = {c["title"]: c["points"] for c in data}
    for t in TEMPERATURES:
        data_name = "{/Symbol Q}="+t
        recalc[("5025/Fig7", "30", t, "N=34", "HNC")] = \
            metrics(by_title[data_name], by_title["HNC, "+data_name])
    assert len(recalc) == 39

    with args.baseline.open(newline="") as f:
        baseline = list(csv.DictReader(f))
    assert len(baseline) == len(recalc)
    metric_names = ("points_q_le_6", "mae", "rmse",
                    "signed_model_minus_pimc", "max_abs")
    checks, seen = [], set()
    for row in baseline:
        key = tuple(row[n] for n in ("figure", "rs", "theta", "particle_count", "method"))
        assert key in recalc and key not in seen, key
        seen.add(key)
        values = recalc[key]
        assert int(row[metric_names[0]]) == values[0]
        out = {n: row[n] for n in ("figure", "rs", "theta", "particle_count", "method")}
        out["points_q_le_6"] = values[0]
        for name, value in zip(metric_names[1:], values[1:]):
            reference = D(row[name])
            # The original file is rounded to nine significant digits.
            tolerance = max(D("1e-12"), abs(value)*D("5.1e-9"))
            assert abs(value-reference) <= tolerance, (key, name, value, reference)
            out[name+"_recomputed"] = format(value, ".12g")
            out[name+"_published_csv"] = row[name]
        out["result"] = "PASS"
        checks.append(out)
    assert seen == set(recalc)

    b = {c["title"]: c["points"] for c in curves["2D_Fig2b.txt"]}
    a = {c["title"]: c["points"] for c in curves["2D_Fig2d.txt"]}
    sources = {"A_PIMC_N14": a["N=14"], "B_PIMC_N54": b["N=54"],
               "B_PIMC_N34": b["N=34"], "A_HNC": a["HNC"], "B_HNC": b["HNC"]}
    matched, comparisons = [], []
    for x in (D("2.41545"), D("2.412")):
        values = {}
        for name, points in sources.items():
            y, x0, x1, w = linear(points, x)
            pchip = pchip_value(points, x)
            vals = {"linear": y[1], "pchip": pchip}
            if len(y) == 4:
                vals["low"], vals["high"] = min(y[2:]), max(y[2:])
            values[name] = vals
            matched.append({"q_over_qF": str(x), "series": name,
                "q_left": str(x0), "q_right": str(x1), "weight_right": format(w, ".12g"),
                "linear_S": format(y[1], ".12g"),
                "linear_interpolated_bar_low": format(vals["low"], ".12g") if "low" in vals else "",
                "linear_interpolated_bar_high": format(vals["high"], ".12g") if "high" in vals else "",
                "pchip_S_sensitivity_only": format(pchip, ".12g")})
        for left, right in (("A_PIMC_N14", "B_PIMC_N54"),
                            ("A_PIMC_N14", "B_PIMC_N34"),
                            ("B_PIMC_N54", "B_PIMC_N34"),
                            ("A_HNC", "B_HNC"),
                            ("A_HNC", "A_PIMC_N14"),
                            ("B_HNC", "B_PIMC_N54"),
                            ("B_HNC", "B_PIMC_N34")):
            l, r = values[left], values[right]
            interval = "low" in l and "low" in r
            comparisons.append({"q_over_qF": str(x), "left": left, "right": right,
                "linear_left_minus_right": format(l["linear"]-r["linear"], ".12g"),
                "conditional_bar_envelope_low": format(l["low"]-r["high"], ".12g") if interval else "",
                "conditional_bar_envelope_high": format(l["high"]-r["low"], ".12g") if interval else "",
                "pchip_left_minus_right_sensitivity_only": format(l["pchip"]-r["pchip"], ".12g")})
    write_rows(args.output_dir/"matched_values.csv", matched)
    write_rows(args.output_dir/"mapping_comparisons.csv", comparisons)
    write_rows(args.output_dir/"baseline_validation.csv", checks)
    write_rows(args.output_dir/"curve_labels.csv", labels)
    summary = {"verified_inputs": verified, "baseline_rows_checked": len(checks),
               "baseline_rows_passed": sum(x["result"] == "PASS" for x in checks),
               "fig7_pimc_title_order": data_titles,
               "fig7_hnc_title_order": ["HNC, {/Symbol Q}="+t for t in hnc_order],
               "notes": ["Tabulated bands are interpolated endpointwise; no covariance is assumed.",
                         "PCHIP is a sensitivity check, not an interpolation-error bound.",
                         "Classical Gamma=rs/Theta and q*a=sqrt(2)*(q/qF) for an unpolarized 2DEG."]}
    (args.output_dir/"validation_summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(f"Verified {len(verified)} input SHA-256 digests and {len(checks)} baseline rows.")
    for row in comparisons[:4]:
        print(row)


if __name__ == "__main__":
    main()
