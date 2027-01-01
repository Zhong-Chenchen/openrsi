"""Compare the predeclared source-mean intervention on the probe and its complement."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
SIZES = ("80", "803", "8036")


def bootstrap(columns):
    """Paired rows, shared across all seven predeclared contrasts."""
    random = np.random.default_rng(682407)
    values = np.column_stack(list(columns.values()))
    means = []
    for start in range(0, 1999, 32):
        indices = random.integers(0, len(values), size=(min(32, 1999 - start), len(values)))
        means.append(values[indices].mean(axis=1))
    replicates = np.concatenate(means)
    assert replicates.shape == (1999, len(columns))
    result = {}
    for i, key in enumerate(columns):
        result[key] = [float(values[:, i].mean()),
                       *np.quantile(replicates[:, i], [0.025, 0.975]).tolist()]
    return result


def summary(errors):
    return {size: {"bias": float(row.mean()), "mae": float(np.mean(np.abs(row)))}
            for size, row in zip(SIZES, errors, strict=True)}


def main():
    matrix = HERE / "mean.npz"
    digest = sha256(matrix.read_bytes()).hexdigest()
    assert digest == (HERE / "mean.sha256").read_text().split()[0]
    with np.load(matrix, allow_pickle=False) as table:
        identifiers = table["entry_id"].tolist()
        edited = np.stack([table[s] for s in SIZES]).astype(float)
    with (RESULTS / "frozen/all.csv").open(newline="") as stream:
        original = {int(r["entry_id"]): [float(r[s]) for s in SIZES] for r in csv.DictReader(stream)}
    assert len(identifiers) == len(original) == 13863 and set(identifiers) == set(original)
    baseline = np.array([original[k] for k in identifiers]).T
    with np.load(HERE / "weights.npz", allow_pickle=False) as probe:
        np.testing.assert_array_equal(probe["h_ids"], identifiers[:256])
        for i, size in enumerate(SIZES):
            np.testing.assert_array_equal(edited[i, :256], probe[size + "_h"][-1])
            np.testing.assert_array_equal(baseline[i, :256], probe[size + "_h"][0])
    assert np.isfinite(edited).all() and np.isfinite(baseline).all()
    offsets = {}
    for sample, group in (("full", slice(None)), ("probe", slice(256)),
                          ("complement", slice(256, None))):
        offsets[sample] = {"within": (edited[:, group] - baseline[:, group]).mean(axis=1),
                           "early": (edited[:, group] - edited[:1, group]).mean(axis=1)}

    # The changes above depend only on predictions.
    with (RESULTS / "h-labels.csv").open(newline="") as stream:
        labels = {int(r["entry_id"]): float(r["e_form"]) for r in csv.DictReader(stream)}
    assert set(labels) == set(identifiers)
    y = np.array([labels[k] for k in identifiers])
    result = {"sha256": digest, "panels": {}}
    for sample, group in (("full", slice(None)), ("probe", slice(256)),
                          ("complement", slice(256, None))):
        raw = edited[:, group] - y[group]
        base = baseline[:, group] - y[group]
        panel = {"n": len(y[group]), "baseline": summary(base), "edited": summary(raw)}
        for anchor, delta in offsets[sample].items():
            panel[anchor] = summary(raw - delta[:, None])
            panel[anchor + "_offsets"] = delta.tolist()
            if sample == "complement":
                panel[anchor + "_from_probe"] = summary(raw - offsets["probe"][anchor][:, None])
        result["panels"][sample] = panel

    raw = (edited - y)[:, 256:]
    base = (baseline - y)[:, 256:]
    mae_change = abs(raw[2]) - abs(raw[1])
    original_change = abs(base[2]) - abs(base[1])
    columns = {
        "edited_bias_change": raw[2] - raw[1],
        "edited_mae_change": mae_change,
        "base_bias_change": base[2] - base[1],
        "base_mae_change": original_change,
        "mae_change_difference": mae_change - original_change,
    }
    for name, delta in offsets["probe"].items():
        columns[name + "_transferred_gain"] = abs(raw[2]) - abs(raw[2] - delta[2])
    result["complement_paired_95"] = bootstrap(columns)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
