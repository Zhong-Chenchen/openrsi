"""Compare two source-only fits with different initialization seeds.

Only checkpoint metadata, predictions, row IDs and the H-presence mask are
read. No reference energy is loaded.
"""
import argparse
import json
from pathlib import Path

import numpy as np


def summary(values):
    values = np.asarray(values, dtype=np.float64)
    return dict(mean=float(values.mean()), sd=float(values.std()),
                mean_abs=float(np.abs(values).mean()), rms=float(np.sqrt(np.mean(values**2))))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    left_report = json.loads((args.left / "report.json").read_text())
    right_report = json.loads((args.right / "report.json").read_text())
    left_config, right_config = left_report["config"], right_report["config"]
    for key in ("n", "fraction", "draw", "epochs", "batch_size", "drop_last", "steps_per_epoch", "probe"):
        if left_config.get(key) != right_config.get(key):
            raise ValueError(f"incompatible config field {key}")
    if left_config["seed"] == right_config["seed"]:
        raise ValueError("the comparison requires distinct model seeds")
    with np.load(args.left / "probes.npz", allow_pickle=False) as left, np.load(args.right / "probes.npz", allow_pickle=False) as right:
        for key in ("id_rows", "h_rows"):
            if not np.array_equal(left[key], right[key]):
                raise ValueError(f"probe rows differ: {key}")
        result = dict(n=left_config["n"], seeds=[left_config["seed"], right_config["seed"]],
                      id_rows_sha256=left_report["probes"]["id_rows_sha256"],
                      h_rows_sha256=left_report["probes"]["h_rows_sha256"],
                      left_h=summary(left["h_pred"]), right_h=summary(right["h_pred"]),
                      left_id=summary(left["id_pred"]), right_id=summary(right["id_pred"]),
                      h_difference=summary(right["h_pred"] - left["h_pred"]),
                      id_difference=summary(right["id_pred"] - left["id_pred"]),
                      h_correlation=float(np.corrcoef(left["h_pred"], right["h_pred"])[0, 1]),
                      id_correlation=float(np.corrcoef(left["id_pred"], right["id_pred"])[0, 1]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
