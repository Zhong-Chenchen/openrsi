"""Match physical weight edits to the independent post-linear replacement experiment."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
SIZES = ("80", "803", "8036")


def digest(ids):
    return sha256(ids.astype("<i8").tobytes()).hexdigest()


def align(physical, hook, control):
    h_meta = json.loads((RESULTS / "q-intervention-raw.json").read_text())
    id_meta = json.loads((RESULTS / "q-id-negative-control.json").read_text())
    frozen = json.loads((RESULTS / "frozen/manifest.json").read_text())
    for size in SIZES:
        for manifest in (h_meta, id_meta):
            assert manifest["checkpoints"]["ref-" + size] == frozen["checkpoints"][size]
    for other in (hook, control):
        np.testing.assert_array_equal(physical["names"], other["labels"])
        np.testing.assert_array_equal(physical["id_ids"], other["id_entry_ids"])
    np.testing.assert_array_equal(physical["h_ids"], hook["h_entry_ids"])
    np.testing.assert_array_equal(hook["id_rows"], control["id_rows"])
    for group in ("h", "id"):
        ids = physical[group + "_ids"]
        assert len(ids) == len(set(ids)) == 256
        assert digest(ids) == h_meta[group + "_ids_sha256"]
        assert digest(ids) == h_meta[group + "_entry_ids_sha256"]
        assert digest(hook[group + "_rows"]) == h_meta[group + "_rows_sha256"]
    assert digest(physical["id_ids"]) == id_meta["ids_sha256"] == id_meta["id_entry_ids_sha256"]
    assert digest(control["id_rows"]) == id_meta["id_rows_sha256"]


def statistics(forecasts, base, y):
    errors = forecasts - y
    bias = errors.mean(axis=-1)
    mae = np.abs(errors).mean(axis=-1)
    shift = (forecasts - base[:, None, :]).mean(axis=-1)
    centered = np.abs(errors - shift[:, :, None]).mean(axis=-1)
    return bias, mae, shift, centered


def main():
    with np.load(HERE / "weights.npz", allow_pickle=False) as direct, \
         np.load(RESULTS / "q-intervention-raw.npz", allow_pickle=False) as hook, \
         np.load(RESULTS / "q-id-negative-control.npz", allow_pickle=False) as control:
        align(direct, hook, control)
        ids = direct["h_ids"]
        names = direct["names"]
        a, b, base = [], [], []
        for size in SIZES:
            run = "ref-" + size
            original = direct[size + "_h"][0]
            base.append(original)
            np.testing.assert_array_equal(original, hook[run + "_h_base"])
            id_predictions = direct[size + "_id"]
            for negative in (hook[run + "_id_base"], hook[run + "_id_li"], control[run + "_base"]):
                np.testing.assert_array_equal(id_predictions[0], negative)
            assert id_predictions[1:].tobytes() == control[run + "_variants"].tobytes()
            a.append(direct[size + "_h"][1:])
            b.append(hook[run + "_h_variants"])
    a, b, base = (np.array(v, dtype=np.float64) for v in (a, b, base))
    assert a.shape == b.shape == (3, 86, 256)
    delta = abs(a - b)
    assert np.isfinite(delta).all() and delta.max() < 1e-4
    print("PASS 66048 ID comparisons by bytes, 768 original H forecasts, ordered IDs and checkpoint hashes")
    print("66048 H edits, unequal float32 values", np.count_nonzero(delta),
          "max discrepancy", f"{delta.max():.10g}", "mean", f"{delta.mean():.10g}")
    with (RESULTS / "h-labels.csv").open(newline="") as f:
        targets = {int(r["entry_id"]): float(r["e_form"]) for r in csv.DictReader(f)}
    y = np.array([targets[i] for i in ids])
    scores = json.loads((RESULTS / "q_intervention_scores.json").read_text())
    saved = {(r["run"], r["label"]): r for r in scores["rows"]}
    left = statistics(a, base, y)
    right = statistics(b, base, y)
    for x, z, key in zip(left, right, ("bias", "mae", "drift_mean", "anchored_mae"), strict=True):
        recorded = [[saved["ref-" + size, name][key] for name in names] for size in SIZES]
        np.testing.assert_allclose(recorded, z, rtol=0, atol=1e-12)
        print(key, "max between implementations", f"{np.max(abs(x - z)):.10g}")
    info = json.loads((HERE / "summary.json").read_text())
    changes = 0
    for i, j in ((0, 1), (1, 2), (0, 2)):
        key = SIZES[i] + "-" + SIZES[j]
        assert info["sizes"][SIZES[i]]["id_mae"] > info["sizes"][SIZES[j]]["id_mae"]
        events = []
        for bias, mae, drift, centered in (left, right):
            events.append((bias[j] > bias[i]) & (mae[j] > mae[i]))
        assert names[events[0]].tolist() == info["contrasts"][key]["joint_names"]
        different = names[events[0] != events[1]].tolist()
        changes += len(different)
        print(key, "joint counts direct/hook", *(int(e.sum()) for e in events), "different", different)
    print("Joint decisions differing across 258 tests", changes)
    print("Anchor-benefit decisions differing across 258 tests",
          np.count_nonzero((left[3] < left[1]) != (right[3] < right[1])))
    print("PASS all 258 hook scores and paired comparison")


if __name__ == "__main__":
    main()
