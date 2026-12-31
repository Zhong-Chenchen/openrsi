"""Report reproducible per-map and paired-temperature finite-history effects."""
import csv
import math
from collections import defaultdict
from pathlib import Path


def read(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def mean(values):
    return math.fsum(values)/len(values) if values else math.nan


def sem(values):
    if len(values) < 2:
        return math.nan
    m = mean(values)
    return math.sqrt(math.fsum((v-m)**2 for v in values)/(len(values)*(len(values)-1)))


def write(path, rows):
    with Path(path).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def block(stage, frame):
    if stage == "high":
        return "high"
    if stage == "age" and frame < 5:
        return "age_first5"
    if stage == "age" and frame >= 15:
        return "age_last5"
    return None


def main():
    correlations = read("results/orientation-original.csv") + read("results/orientation-replicate.csv")
    lookup = {(r["run"], r["stage"], int(r["frame"])): r for r in correlations}
    assert len(lookup) == len(correlations) == 72
    blocks = defaultdict(list)
    for row in read("results/final-56.csv"):
        k = (row["run"], row["stage"], int(row["frame"]))
        if k in lookup:
            blocks[(row["run"], block(row["stage"], int(row["frame"])))].append((row, lookup[k]))
    rows = []
    for (run, label), group in sorted(blocks.items()):
        assert len(group) == (8 if label == "high" else 5)
        primary = [x[0] for x in group]
        orient = [x[1] for x in group]
        defects = sum(int(r["defects"]) for r in primary)
        rows.append(dict(run=run, block=label, n=int(primary[0]["n"]),
                         gamma_inverse=float(primary[0]["gamma_inverse"]), frames=len(group),
                         psi6=mean([float(r["psi6"]) for r in primary]),
                         psiT=mean([float(r["psiT"]) for r in primary]),
                         defect_density=mean([float(r["defect_density"]) for r in primary]),
                         gb_fraction=(2*sum(int(r["gb_pairs"]) for r in primary)/defects
                                      if defects else math.nan),
                         g6_2_4=mean([float(r["g6_2_4"]) for r in orient]),
                         g6_8_10=mean([float(r["g6_8_10"]) for r in orient]),
                         g6_16_18=mean([float(r["g6_16_18"]) for r in orient])))
    assert len(rows) == 12
    write("results/aging-blocks.csv", rows)
    by_run = defaultdict(dict)
    for row in rows:
        by_run[row["run"]][row["block"]] = row
    variables = ("psi6", "psiT", "defect_density", "gb_fraction", "g6_2_4", "g6_8_10", "g6_16_18")
    deltas = []
    for run, groups in sorted(by_run.items()):
        assert set(groups) == {"high", "age_first5", "age_last5"}
        d = {"run": run, "gamma_inverse": groups["high"]["gamma_inverse"]}
        for v in variables:
            d[v+"_late_minus_early"] = groups["age_last5"][v] - groups["age_first5"][v]
        deltas.append(d)
    write("results/aging-deltas.csv", deltas)
    print("Aging blocks and paired late-minus-early differences")
    for r in deltas:
        print(r)

    map_rows = read("results/final-maps.csv")
    primary = [r for r in map_rows if float(r["gap"]) == 5.6 and float(r["threshold"]) == 3.0]
    groups = defaultdict(dict)
    for r in primary:
        groups[r["run"]][r["stage"]] = r
    pairs = defaultdict(list)
    for run, stages in groups.items():
        if "near" not in stages or "high" not in stages:
            continue
        a, b = stages["near"], stages["high"]
        group = (int(a["n"]), a["protocol"], a["initial"])
        row = dict(run=run, n=group[0], protocol=group[1], initial=group[2],
                   gamma_near=float(a["gamma_inverse"]), gamma_high=float(b["gamma_inverse"]))
        for v in ("psi6", "psiT", "defect_density", "gb_fraction"):
            row[v+"_delta"] = float(b[v]) - float(a[v])
        pairs[group].append(row)
    paired = [row for group in sorted(pairs) for row in pairs[group]]
    write("results/temperature-pairs.csv", paired)
    summaries = []
    for group, members in sorted(pairs.items()):
        row = dict(n=group[0], protocol=group[1], initial=group[2], maps=len(members))
        for v in ("psi6", "psiT", "defect_density", "gb_fraction"):
            vals = [r[v+"_delta"] for r in members if math.isfinite(r[v+"_delta"])]
            row[v+"_delta_mean"] = mean(vals)
            row[v+"_delta_sem"] = sem(vals)
            row[v+"_delta_maps"] = len(vals)
        summaries.append(row)
    write("results/temperature-paired-summary.csv", summaries)
    print("Within-map high-minus-near temperature differences")
    for r in summaries:
        print(r)


if __name__ == "__main__":
    main()
