#!/usr/bin/env python3
"""Portable standard-library checker for the locked large-gap certificate table."""

import csv
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

LOCK = Path(__file__).parent.parent / "evidence/audit/certificate-lock.csv"
META = Path(__file__).parent.parent / "evidence/audit/certificate-lock.json"


def hit(value, target, tau):
    return abs(Decimal(value) - Decimal(target)) < tau


def main():
    meta = json.loads(META.read_text())
    digest = hashlib.sha256(LOCK.read_bytes()).hexdigest()
    if digest != meta["sha256"]:
        raise SystemExit("certificate lock SHA mismatch")
    rows = list(csv.DictReader(LOCK.open(newline="")))
    if len(rows) != meta["rows"] or len({(r["task"], r["row"]) for r in rows}) != len(rows):
        raise SystemExit("row lock mismatch")
    for task in ("U4", "M4"):
        rs = [r for r in rows if r["task"] == task]
        groups = defaultdict(list)
        for r in rs:
            groups[r["formula"]].append(r)
        fixed = {
            f: (
                [r for r in g if 2 * int(r["poor20000"]) < int(r["sites"])],
                [r for r in g if 2 * int(r["poor55000"]) >= int(r["sites"])],
            )
            for f, g in groups.items()
        }
        fixed = {f: x for f, x in fixed.items() if x[0] and x[1]}
        formulas = len(fixed)
        low = sum(len(x[0]) for x in fixed.values())
        high = sum(len(x[1]) for x in fixed.values())
        total = sum(len(low_row) * len(high_row) for low_row, high_row in fixed.values())
        print(
            task,
            "train_element_limit",
            3,
            "test_element_count",
            4,
            "fixed_formulas",
            formulas,
            "low_rows",
            low,
            "high_rows",
            high,
            "pairs",
            total,
        )
        for tau in (Decimal("0.10"), Decimal("0.05")):
            eligible = []
            cert = {m: [] for m in ("graph", "composition", "frozen")}
            for f, (lo, hi) in fixed.items():
                for low_row in lo:
                    for high_row in hi:
                        gap = abs(Decimal(high_row["target"]) - Decimal(low_row["target"]))
                        if gap < 2 * tau:
                            continue
                        eligible.append((f, low_row, high_row, gap))
                        for m in cert:
                            ok = True
                            for s in ("20", "55"):
                                ok &= hit(high_row[m + s], high_row["target"], tau) and hit(
                                    low_row[m + s], low_row["target"], tau
                                )
                            if ok:
                                cert[m].append((f, low_row, high_row, gap))
            print(
                task,
                "tau",
                tau,
                "eligible_pairs",
                len(eligible),
                "eligible_formulas",
                len({x[0] for x in eligible}),
                "eligible_high_rows",
                len({x[2]["row"] for x in eligible}),
            )
            for m, vals in cert.items():
                print(
                    task,
                    "tau",
                    tau,
                    m,
                    "certified_pairs",
                    len(vals),
                    "formulas",
                    len({x[0] for x in vals}),
                    "high_rows",
                    len({x[2]["row"] for x in vals}),
                )
                for f, low_row, high_row, g in vals[:3]:
                    print(" ", f, low_row["id"], high_row["id"], "gap", g)
            if eligible and cert["composition"]:
                raise SystemExit("composition model unexpectedly certifies an eligible pair")
            if tau == Decimal("0.10") and cert["graph"]:
                print("NOTE primary graph certificate present")
        # formula-independent proof: every eligible interval pair is disjoint.
        print(task, "constant_baseline_proof", "strict intervals disjoint whenever gap >= 2*tau")


if __name__ == "__main__":
    main()
