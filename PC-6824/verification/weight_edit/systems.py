"""Hold out entire chemical systems when transferring the prediction offsets."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
SIZES = ("80", "803", "8036")


def load_predictions():
    for name in ("mean", "inference"):
        assert sha256((HERE / (name + ".npz")).read_bytes()).hexdigest() == (
            HERE / (name + ".sha256")
        ).read_text().split()[0]
    with np.load(HERE / "mean.npz", allow_pickle=False) as f:
        ids = f["entry_id"]
        edited = np.array([f[s] for s in SIZES], dtype=float)
    with (RESULTS / "frozen/all.csv").open(newline="") as f:
        source = {int(r["entry_id"]): [float(r[s]) for s in SIZES] for r in csv.DictReader(f)}
    base = np.array([source[i] for i in ids]).T
    with np.load(HERE / "inference.npz", allow_pickle=False) as f:
        np.testing.assert_array_equal(ids, f["entry_id"][:len(ids)])
        z = f["z"]
        ptr = f["ptr"]
        systems = [tuple(np.unique(z[a:b]).tolist()) for a, b in zip(ptr[:len(ids)], ptr[1:])]
    assert len(set(ids)) == len(source) == len(systems) == 13863
    assert all(1 in system for system in systems)
    groups = {s: k for k, s in enumerate(sorted(set(systems)))}
    return ids, base, edited, np.array([groups[s] for s in systems])


def contrasts(values, group, counts):
    sums = np.bincount(group, weights=values)
    signed = sums * np.sign(values.mean())
    # To erase the sign in as few deletions as possible, delete the largest
    # same-sign group totals first. Accumulate from the remaining end.
    residuals = np.cumsum(np.sort(signed))[::-1]
    losses = np.flatnonzero(residuals <= 0)
    return dict(mean=float(values.mean()), equal_system=float(np.mean(sums / counts)),
                erase=int(losses[0]) if losses.size else None)


def describe(predictions, truth, systems, keep):
    _, group, counts = np.unique(systems[keep], return_inverse=True, return_counts=True)
    out = dict(n=int(keep.sum()), systems=len(counts), largest=int(counts.max()), models={}, contrasts={})
    effects = {}
    absolute = {}
    for name, forecast in predictions.items():
        errors = forecast[1:, keep] - truth[keep]
        absolute[name] = np.abs(errors)
        out["models"][name] = dict(bias=errors.mean(1).tolist(), mae=absolute[name].mean(1).tolist())
        effects[name + "_change"] = absolute[name][1] - absolute[name][0]
    effects["difference"] = effects["edit_change"] - effects["base_change"]
    for model, reference in (("edit_same", "edit"), ("edit_early", "edit"), ("base_early", "base")):
        effects[model + "_gain"] = absolute[reference][1] - absolute[model][1]
    for name, values in effects.items():
        out["contrasts"][name] = contrasts(values, group, counts)
    return out


def main():
    ids, base, edit, systems = load_predictions()
    pred = {"base": base, "edit": edit}
    shifts = {}
    for key, raw, reference in (("edit_same", edit, base), ("edit_early", edit, edit[:1]),
                                ("base_early", base, base[:1])):
        shift = (raw[:, :256] - reference[:, :256]).mean(axis=1)
        pred[key] = raw - shift[:, None]
        shifts[key] = shift.tolist()
    keep = np.arange(len(ids)) >= 256
    unseen = ~np.isin(systems, systems[:256])
    assert not np.any(unseen & ~keep)
    with (RESULTS / "h-labels.csv").open(newline="") as f:
        labels = {int(r["entry_id"]): float(r["e_form"]) for r in csv.DictReader(f)}
    y = np.array([labels[i] for i in ids])
    result = dict(probe_systems=len(set(systems[:256])), shifts=shifts,
                  complement=describe(pred, y, systems, keep),
                  disjoint=describe(pred, y, systems, unseen))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
