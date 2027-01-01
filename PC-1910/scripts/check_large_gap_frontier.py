#!/usr/bin/env python3
"""Portable Decimal frontier audit for the locked 5+ panels."""

import csv
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).parent.parent
LOCK = ROOT / "evidence/audit/large-gap-lock.csv"
META = ROOT / "evidence/audit/large-gap-lock.json"
OUT = ROOT / "evidence/audit/large-gap-frontier.csv"


def main():
    meta = json.loads(META.read_text())
    if hashlib.sha256(LOCK.read_bytes()).hexdigest() != meta["sha256"]:
        raise SystemExit("large-gap lock SHA mismatch")
    rows = list(csv.DictReader(LOCK.open(newline="")))
    if len(rows) != meta["rows"]:
        raise SystemExit("row count mismatch")
    bytask = {}
    for task in ("J5", "U5", "M5"):
        rs = [r for r in rows if r["task"] == task]
        groups = defaultdict(list)
        for r in rs:
            groups[r["formula"]].append(r)
        fixed = {
            f: (
                [r for r in g if 2 * int(r["poor20"]) < int(r["sites"])],
                [r for r in g if 2 * int(r["poor55"]) >= int(r["sites"])],
            )
            for f, g in groups.items()
        }
        fixed = {f: x for f, x in fixed.items() if x[0] and x[1]}
        bytask[task] = fixed
        print(
            task,
            "fixed_formulas",
            len(fixed),
            "low_rows",
            sum(len(x[0]) for x in fixed.values()),
            "high_rows",
            sum(len(x[1]) for x in fixed.values()),
            "pairs",
            sum(len(a) * len(b) for a, b in fixed.values()),
        )
    fields = [
        "task",
        "formula",
        "low_id",
        "high_id",
        "elements",
        "low_p20",
        "low_p55",
        "high_p20",
        "high_p55",
        "jarvis_overlap",
        "df_gap",
        "constant_minimax",
        "graph_ensemble_maxerr",
        "graph_ensemble_lower",
        "graph_ensemble_upper",
        "graph_allseed_maxerr",
        "graph_allseed_lower",
        "graph_allseed_upper",
        "frozen_maxerr",
        "frozen_lower",
        "frozen_upper",
        "ensemble_nonempty",
        "allseed_nonempty",
        "frozen_nonempty",
    ]
    out = []
    for task, fixed in bytask.items():
        for f, (low, high) in fixed.items():
            for low_row in low:
                for high_row in high:
                    gap = abs(Decimal(high_row["target"]) - Decimal(low_row["target"]))
                    upper = gap / Decimal(2)
                    cols = {
                        "graph_ensemble": ["graph20", "graph55"],
                        "graph_allseed": [
                            f"graph{size}_{seed}"
                            for size in (20, 55)
                            for seed in (1910, 1911, 1912)
                        ],
                        "frozen": ["frozen20", "frozen55"],
                    }
                    worst = {
                        model: max(
                            abs(Decimal(row[c]) - Decimal(row["target"]))
                            for c in columns
                            for row in (low_row, high_row)
                        )
                        for model, columns in cols.items()
                    }
                    out.append(
                        {
                            "task": task,
                            "formula": f,
                            "low_id": low_row["id"],
                            "high_id": high_row["id"],
                            "elements": low_row["elements"],
                            "low_p20": f"{Decimal(low_row['poor20'])/Decimal(low_row['sites']):.12g}",
                            "low_p55": f"{Decimal(low_row['poor55'])/Decimal(low_row['sites']):.12g}",
                            "high_p20": f"{Decimal(high_row['poor20'])/Decimal(high_row['sites']):.12g}",
                            "high_p55": f"{Decimal(high_row['poor55'])/Decimal(high_row['sites']):.12g}",
                            "jarvis_overlap": low_row["jarvis_overlap"],
                            "df_gap": str(gap),
                            "constant_minimax": str(upper),
                            "graph_ensemble_maxerr": str(worst["graph_ensemble"]),
                            "graph_ensemble_lower": str(worst["graph_ensemble"]),
                            "graph_ensemble_upper": str(upper),
                            "graph_allseed_maxerr": str(worst["graph_allseed"]),
                            "graph_allseed_lower": str(worst["graph_allseed"]),
                            "graph_allseed_upper": str(upper),
                            "frozen_maxerr": str(worst["frozen"]),
                            "frozen_lower": str(worst["frozen"]),
                            "frozen_upper": str(upper),
                            "ensemble_nonempty": str(worst["graph_ensemble"] < upper),
                            "allseed_nonempty": str(worst["graph_allseed"] < upper),
                            "frozen_nonempty": str(worst["frozen"] < upper),
                        }
                    )
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print("frontier_rows", len(out))
    for task in ("J5", "U5", "M5"):
        z = [r for r in out if r["task"] == task]
        for key in ("ensemble_nonempty", "allseed_nonempty", "frozen_nonempty"):
            print(task, key, sum(r[key] == "True" for r in z))
        print(
            task, "all_three_seed_frontier_count", sum(r["allseed_nonempty"] == "True" for r in z)
        )
        for r in z:
            if r["ensemble_nonempty"] == "True" or r["allseed_nonempty"] == "True":
                print("NONEMPTY", r)


if __name__ == "__main__":
    main()
