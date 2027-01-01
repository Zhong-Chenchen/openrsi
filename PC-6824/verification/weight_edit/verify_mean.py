"""Scalar verification by joining entry IDs in original archive order."""
import csv
from math import fsum
from pathlib import Path
import json

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"


def main():
    with (HERE / "mean_results.json").open() as f:
        saved = json.load(f)
    with (RESULTS / "frozen/all.csv").open(newline="") as f:
        frame = {int(r["entry_id"]): r for r in csv.DictReader(f)}
    with (RESULTS / "h-labels.csv").open(newline="") as f:
        labels = {int(r["entry_id"]): float(r["e_form"]) for r in csv.DictReader(f)}
    with (RESULTS / "frozen/probe.csv").open(newline="") as f:
        probe = {int(r["entry_id"]) for r in csv.DictReader(f)}
    split = {"full": list(frame), "probe": [i for i in frame if i in probe],
             "complement": [i for i in frame if i not in probe]}
    with np.load(HERE / "mean.npz", allow_pickle=False) as archive:
        assert set(archive["entry_id"]) == set(frame) == set(labels)
        values = {size: dict(zip(archive["entry_id"].tolist(), archive[size].tolist(), strict=True))
                  for size in ("80", "803", "8036")}
    count = 0
    discrepancy = 0
    for size, predictions in values.items():
        deviations = {"within": {i: predictions[i] - float(frame[i][size]) for i in frame},
                      "early": {i: predictions[i] - values["80"][i] for i in frame}}
        for group, rows in split.items():
            panel = saved["panels"][group]
            assert len(rows) == panel["n"]
            shifts = {"edited": 0}
            for name, difference in deviations.items():
                shifts[name] = fsum(difference[i] for i in rows) / len(rows)
                if group == "complement":
                    shifts[name + "_from_probe"] = fsum(difference[i] for i in probe) / 256
            for name, k in shifts.items():
                residual = [predictions[i] - k - labels[i] for i in rows]
                expected = panel[name][size]
                discrepancy = max(discrepancy, abs(fsum(residual) / len(rows) - expected["bias"]),
                                  abs(fsum(map(abs, residual)) / len(rows) - expected["mae"]))
                count += 2
            original_errors = [float(frame[i][size]) - labels[i] for i in rows]
            expected = panel["baseline"][size]
            discrepancy = max(discrepancy, abs(fsum(original_errors) / len(rows) - expected["bias"]),
                              abs(fsum(map(abs, original_errors)) / len(rows) - expected["mae"]))
            count += 2
    assert discrepancy < 1e-12 and count == 84
    print("PASS all 84 means and MAEs with archive-order ID joins, max discrepancy", discrepancy)
    for case, (estimate, lo, hi) in saved["complement_paired_95"].items():
        assert lo <= hi
        print(case, f"{estimate:.9f}", f"[{lo:.9f}, {hi:.9f}]")


if __name__ == "__main__":
    main()
