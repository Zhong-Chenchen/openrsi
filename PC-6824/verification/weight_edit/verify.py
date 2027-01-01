"""Independently score all saved predictions using scalar arithmetic and keyed joins."""
import csv
from math import fsum
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
RUNS = ("80", "803", "8036")


def mean(values):
    return fsum(values) / 256


def main():
    with (RESULTS / "h-labels.csv").open(newline="") as stream:
        target = {int(r["entry_id"]): float(r["e_form"]) for r in csv.DictReader(stream)}
    with (HERE / "scores.csv").open(newline="") as stream:
        cases = {(r["size"], r["name"]): r for r in csv.DictReader(stream)}
    assert len(cases) == 258
    with np.load(HERE / "weights.npz", allow_pickle=False) as data:
        names = data["names"].tolist()
        entries = data["h_ids"].tolist()
        truth = [target[x] for x in entries]
        gap = 0.0
        for size in RUNS:
            source = data[size + "_id"]
            assert all(row.tobytes() == source[0].tobytes() for row in source[1:])
            baseline = mean(data[size + "_h"][0])
            for index, name in enumerate(names, 1):
                row = cases.pop((size, name))
                values = data[size + "_h"][index].tolist()
                errors = [a - b for a, b in zip(values, truth, strict=True)]
                shift = mean(values) - baseline
                anchor = mean(values) - mean(data["80_h"][index])
                reference = {
                    "bias": mean(errors), "mae": mean(map(abs, errors)),
                    "drift": shift, "within_mae": mean(abs(e - shift) for e in errors),
                    "early_drift": anchor, "early_mae": mean(abs(e - anchor) for e in errors),
                }
                for column, value in reference.items():
                    gap = max(gap, abs(value - float(row[column])))
        assert not cases and gap < 1e-12
        print("258 score rows and six columns per row PASS, max discrepancy", gap)
        print("66048 H-free predictions identical at the byte level PASS")


if __name__ == "__main__":
    main()
