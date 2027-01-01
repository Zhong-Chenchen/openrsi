"""Score every direct H weight edit from sealed predictions and archived labels."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
SIZES = ("80", "803", "8036")


def table(name):
    with (RESULTS / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def summarize(x):
    return {"min": float(x.min()), "median": float(np.median(x)), "max": float(x.max())}


def main():
    raw = HERE / "weights.npz"
    digest = sha256(raw.read_bytes()).hexdigest()
    assert digest == (HERE / "weights.sha256").read_text().split()[0]
    probe = table("frozen/probe.csv")
    control = table("frozen/id.csv")
    id_truth = np.array([float(r["source_energy"]) for r in control])
    population = json.loads((RESULTS / "population.json").read_text())
    names = ["Z" + str(i) for i in population["source_elements"]] + ["source_mean"]
    with np.load(raw, allow_pickle=False) as data:
        assert data["names"].tolist() == names
        assert len(set(names)) == len(names) == 86
        for split, frozen in (("h", probe), ("id", control)):
            assert len(set(data[split + "_ids"])) == len(frozen) == 256
            assert data[split + "_ids"].tolist() == [int(r["entry_id"]) for r in frozen]
        target_ids = data["h_ids"]
        predictions = np.stack([data[s + "_h"] for s in SIZES]).astype(float)
        source = np.stack([data[s + "_id"] for s in SIZES]).astype(float)
        pre_gap = float(max(data[s + "_gaps"].max() for s in SIZES))
    assert source.shape == predictions.shape == (3, 87, 256)
    assert np.isfinite(predictions).all() and np.isfinite(source).all()
    assert pre_gap < 1e-6
    assert np.all(source == source[:, :1])
    base_errors = {}
    for j, size in enumerate(SIZES):
        for split, matrix, frozen in (("h", predictions, probe), ("id", source, control)):
            previous = np.array([float(r[size]) for r in frozen])
            largest = float(np.abs(matrix[j, 0] - previous).max())
            assert largest < 1e-5
            base_errors[size + "_" + split] = largest

    # The whole forecast table and both entry-ID lists are checked before scoring.
    labels = {int(r["entry_id"]): float(r["e_form"]) for r in table("h-labels.csv")}
    assert len(labels) == 13863
    truth = np.array([labels[i] for i in target_ids])
    id_mae = np.abs(source[:, 0] - id_truth).mean(axis=1)
    bias = (predictions - truth).mean(axis=2)
    mae = np.abs(predictions - truth).mean(axis=2)
    variants = predictions[:, 1:]
    drift = (variants - predictions[:, :1]).mean(axis=2)
    early_drift = (variants - variants[:1]).mean(axis=2)
    centered = variants - drift[:, :, None] - truth
    early = variants - early_drift[:, :, None] - truth
    assert np.max(np.abs(centered.mean(axis=2) - bias[:, :1])) < 1e-12
    assert np.max(np.abs(early.mean(axis=2) - bias[:1, 1:])) < 1e-12
    within_mae = np.abs(centered).mean(axis=2)
    early_mae = np.abs(early).mean(axis=2)
    summary = {"matrix_sha256": digest, "all_id_max_drift": 0.0, "max_pre_gap": pre_gap,
               "max_base_differences": base_errors, "sizes": {}, "contrasts": {}}
    data_rows = []
    for i, size in enumerate(SIZES):
        raw_mae = mae[i, 1:]
        raw_bias = bias[i, 1:]
        summary["sizes"][size] = {
            "base_mae": float(mae[i, 0]), "base_bias": float(bias[i, 0]),
            "id_mae": float(id_mae[i]), "mae": summarize(raw_mae), "bias": summarize(raw_bias),
            "within_anchor_improved": int(np.sum(within_mae[i] < raw_mae)),
            "within_anchor_gain": summarize(raw_mae - within_mae[i]),
            "early_anchor_improved": int(np.sum(early_mae[i] < raw_mae)),
            "early_anchor_gain": summarize(raw_mae - early_mae[i]),
        }
        for j, name in enumerate(names):
            data_rows.append(dict(size=size, name=name, bias=raw_bias[j], mae=raw_mae[j],
                                  drift=drift[i, j], within_mae=within_mae[i, j],
                                  early_drift=early_drift[i, j], early_mae=early_mae[i, j]))
        summary["sizes"][size]["source_mean"] = data_rows[-1]
    summary["both_drift_signs"] = int(np.sum((drift.min(0) < 0) & (drift.max(0) > 0)))
    for i, j in ((0, 1), (1, 2), (0, 2)):
        bias_up = bias[j, 1:] > bias[i, 1:]
        mae_up = mae[j, 1:] > mae[i, 1:]
        joint = bias_up & mae_up & (id_mae[j] < id_mae[i])
        summary["contrasts"][SIZES[i] + "-" + SIZES[j]] = {
            "bias_up": int(bias_up.sum()), "mae_up": int(mae_up.sum()),
            "joint": int(joint.sum()), "joint_names": np.array(names)[joint].tolist(),
            "early_mae_up": int(np.sum(early_mae[j] > early_mae[i])),
            "within_mae_up": int(np.sum(within_mae[j] > within_mae[i])),
            "raw_mae_change": summarize(mae[j, 1:] - mae[i, 1:]),
        }
    with (HERE / "scores.csv").open("w", newline="") as stream:
        out = csv.DictWriter(stream, fieldnames=list(data_rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(data_rows)
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
