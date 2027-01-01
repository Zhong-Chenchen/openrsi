"""Check system-level transfers using decimal arithmetic, scalar joins and sorted deletions."""
from collections import defaultdict
import csv
from decimal import Decimal, getcontext
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
SIZES = ("80", "803", "8036")
getcontext().prec = 60


def table(path):
    with (RESULTS / path).open(newline="") as f:
        return {int(r["entry_id"]): r for r in csv.DictReader(f)}


def avg(values):
    return sum(values) / len(values)


def check(actual, expected):
    assert abs(float(actual) - expected) < 1e-12


def audit_contrast(name, changes, expected, signs):
    sums = sorted((sum(v) for v in changes.values()), reverse=True)
    total = sum(sums)
    n = sum(map(len, changes.values()))
    check(total / n, expected["mean"])
    check(avg([avg(v) for v in changes.values()]), expected["equal_system"])
    if total < 0:
        sums = [-v for v in reversed(sums)]
    left = abs(total)
    k = 0
    for amount in sums[:-1]:
        if left <= 0:
            break
        left -= amount
        k += 1
    assert (k if left <= 0 else None) == expected["erase"]
    if left <= 0:
        assert left + sums[k - 1] > 0
        signs.extend([abs(left), left + sums[k - 1]])
    print(name, "crystal", f"{total/n:.9f}", "system", f"{expected['equal_system']:.9f}",
          "erase", expected["erase"])


def main():
    expected = json.loads((HERE / "systems.json").read_text())
    probe = set(table("frozen/probe.csv"))
    base = {i: [Decimal(row[s]) for s in SIZES] for i, row in table("frozen/all.csv").items()}
    with np.load(HERE / "inference.npz", allow_pickle=False) as data:
        ids, z, ptr = data["entry_id"], data["z"], data["ptr"]
        systems = {int(i): frozenset(z[ptr[k]:ptr[k + 1]].tolist())
                   for k, i in enumerate(ids) if int(i) in base}
    with np.load(HERE / "mean.npz", allow_pickle=False) as f:
        forecasts = [f[size].tolist() for size in SIZES]
        edit = {int(i): list(map(Decimal, row))
                for i, *row in zip(f["entry_id"], *forecasts, strict=True)}
    assert set(base) == set(edit) == set(systems)
    excluded = {systems[i] for i in probe}
    assert len(excluded) == expected["probe_systems"] and len(probe) == 256
    predictions = {"base": base, "edit": edit}
    for name, original, anchor in (("base_early", base, base), ("edit_early", edit, edit),
                                   ("edit_same", edit, base)):
        shifts = []
        for j in range(3):
            q = j if name == "edit_same" else 0
            offset = avg([original[i][j] - anchor[i][q] for i in probe])
            check(offset, expected["shifts"][name][j])
            shifts.append(offset)
        predictions[name] = {i: [x - off for x, off in zip(v, shifts, strict=True)]
                             for i, v in original.items()}
    truth = {i: Decimal(r["e_form"]) for i, r in table("h-labels.csv").items()}
    margins = []
    for name in ("complement", "disjoint"):
        result = expected[name]
        kept = [i for i in base if i not in probe and (name == "complement" or systems[i] not in excluded)]
        counts = defaultdict(int)
        for i in kept:
            counts[systems[i]] += 1
        assert (len(kept), len(counts), max(counts.values())) == (
            result["n"], result["systems"], result["largest"]
        )
        print(name, "rows", len(kept), "systems", len(counts), "max size", max(counts.values()))
        effects = {}
        errors = {}
        for model, values in predictions.items():
            target = result["models"][model]
            errors[model] = {}
            for j in (1, 2):
                e = {i: values[i][j] - truth[i] for i in kept}
                check(avg(list(e.values())), target["bias"][j - 1])
                errors[model][j] = {i: abs(v) for i, v in e.items()}
                check(avg(list(errors[model][j].values())), target["mae"][j - 1])
            effects[model + "_change"] = {i: errors[model][2][i] - errors[model][1][i] for i in kept}
        effects["difference"] = {i: effects["edit_change"][i] - effects["base_change"][i] for i in kept}
        for model in ("edit_same", "edit_early", "base_early"):
            raw = model.split("_")[0]
            effects[model + "_gain"] = {i: errors[raw][2][i] - errors[model][2][i] for i in kept}
        assert set(effects) == set(result["contrasts"])
        for key, values in effects.items():
            groups = defaultdict(list)
            for i, v in values.items():
                groups[systems[i]].append(v)
            audit_contrast(key, groups, result["contrasts"][key], margins)
    print("Minimum absolute remaining sum at an adjacent decision", f"{min(margins):.10g}")
    print("PASS all shifts, 40 model summaries, 18 contrasts and deletion boundaries")


if __name__ == "__main__":
    main()
