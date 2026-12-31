"""Independently audit snapshot coverage and stored summary arithmetic."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def equal(a, b, tol=1e-12):
    a, b = float(a), float(b)
    return (math.isnan(a) and math.isnan(b)) or abs(a-b) <= tol


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prefix", default="study")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--allow-missing-age", action="store_true")
    args = p.parse_args()
    base = Path("results")
    tables = [read(base/(args.prefix + s + ".csv")) for s in ("-56", "-215", "-angle5")]
    maps = read(base/(args.prefix+"-maps.csv"))
    summary = read(base/(args.prefix+"-summary.csv"))
    fields = ("n", "defects", "defect_density", "defect5", "defect7", "psi6", "psiT")
    indices = []
    for rows, (gap, threshold) in zip(tables, ((5.6, 3.0), (2.15, 3.0), (5.6, 5.0))):
        index = {}
        for row in rows:
            key = (row["run"], row["stage"], int(row["frame"]))
            assert key not in index, key
            assert equal(row["gap"], gap) and equal(row["threshold"], threshold)
            assert int(row["defect5"]) <= int(row["defects"])
            assert int(row["defect7"]) <= int(row["defects"])
            assert 2*int(row["gb_pairs"]) <= 2*int(row["array_pairs"]) <= int(row["defects"])
            assert equal(row["defect_density"], int(row["defects"])/int(row["n"]))
            index[key] = row
        indices.append(index)
    assert indices[0].keys() == indices[1].keys() == indices[2].keys()
    for key, primary in indices[0].items():
        for other in (indices[1][key], indices[2][key]):
            assert all(equal(primary[k], other[k]) for k in fields), key
        assert int(indices[2][key]["gb_pairs"]) <= int(primary["gb_pairs"]), key
    expected = set()
    run_names = ["base-cp-135510", "base-cp-135511", "base-rp-135510", "base-rp-135511",
                 "matched-rp-135510", "matched-rp-135511"]
    run_names += [f"{size}-{protocol}-{seed}" for seed in (135530, 135531, 135532)
                  for size in ("small", "large") for protocol in ("cp", "rp")]
    for name in run_names:
        run = Path("data")/name
        spec = json.loads((run/"spec.json").read_text())
        for stage in ("low", "near", "high", "age"):
            path = run/(stage+".npz")
            if not path.exists() or (stage in ("high", "age") and not (run/(stage+"-record.json")).exists()):
                continue
            with np.load(path) as archive:
                frames = archive["positions"].shape[0]
                assert archive["positions"].shape == (frames, spec["n"], 2)
            expected.update((name, stage, k) for k in range(frames))
    missing = expected - indices[0].keys()
    if args.allow_missing_age:
        assert all(k[1] == "age" for k in missing), sorted(missing)[:4]
    else:
        assert not missing, sorted(missing)[:4]
    assert not (indices[0].keys() - expected)

    allrows = [row for table in tables for row in table]
    grouped = defaultdict(list)
    for r in allrows:
        grouped[(r["run"], r["stage"], float(r["gap"]), float(r["threshold"]))].append(r)
    assert len(grouped) == len(maps)
    map_index = {(r["run"], r["stage"], float(r["gap"]), float(r["threshold"])): r for r in maps}
    assert len(map_index) == len(maps)
    for key, rows in grouped.items():
        row = map_index[key]
        total = sum(int(r["defects"]) for r in rows)
        assert int(row["frames"]) == len(rows) and int(row["defect_total"]) == total
        for source, target in (("psi6", "psi6"), ("psiT", "psiT"), ("defect_density", "defect_density")):
            assert equal(math.fsum(float(r[source]) for r in rows)/len(rows), row[target]), key
        for source, target, factor in (("gb_pairs", "gb_fraction", 2),
                                       ("array_pairs", "array_fraction", 2),
                                       ("cluster_ge6_defects", "cluster_fraction", 1)):
            val = factor*sum(int(r[source]) for r in rows)/total if total else math.nan
            assert equal(val, row[target]), (key, target)
    populations = defaultdict(list)
    for r in maps:
        k = (int(r["n"]), r["protocol"], r["initial"], r["stage"], float(r["gamma_inverse"]),
             float(r["gap"]), float(r["threshold"]))
        populations[k].append(r)
    assert len(populations) == len(summary)
    for row in summary:
        key = (int(row["n"]), row["protocol"], row["initial"], row["stage"],
               float(row["gamma_inverse"]), float(row["gap"]), float(row["threshold"]))
        group = populations[key]
        assert int(row["maps"]) == len(group)
        for col in ("defect_density", "cluster_fraction", "array_fraction", "gb_fraction", "psi6", "psiT",
                    "drift_psi6", "drift_defect_density"):
            vals = [float(r[col]) for r in group if math.isfinite(float(r[col]))]
            assert int(row[col+"_n"]) == len(vals)
            mean = math.fsum(vals)/len(vals) if vals else math.nan
            sem = (math.sqrt(math.fsum((v-mean)**2 for v in vals)/(len(vals)-1))/math.sqrt(len(vals))
                   if len(vals) > 1 else math.nan)
            assert equal(row[col+"_mean"], mean) and equal(row[col+"_sem"], sem), (key, col)
    out = {"prefix": args.prefix, "runs": len(run_names),
           "frames_per_parameter_pass": len(indices[0]), "parameter_passes": len(tables),
           "map_groups": len(maps), "population_groups": len(summary),
           "missing_age_frames": len(missing), "result": "passed"}
    args.out.write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps(out, indent=2))
    print("All coverage and independent aggregation checks passed")


if __name__ == "__main__":
    main()
