"""Rebuild all 39,180 forecasts from expanded sites, then summarize the original MP bins."""
import csv

import numpy as np

from check_new_seeds import FITS, ROOT, SEEDS, SIZES
from graphs import Graphs
from quarter_pairs import cross_pairs, load_panel


def rebuild(panel):
    graph = Graphs.load("M")
    rows = np.array([int(r["row"]) for r in panel])
    counts = np.array([int(r["sites"]) for r in panel])
    np.testing.assert_array_equal(counts, np.diff(graph.offsets)[rows])
    np.testing.assert_array_equal(graph.ids[rows], [r["id"] for r in panel])
    first = np.cumsum(counts) - counts
    descriptors = graph.x[graph.sites(rows)]
    print("Rows", len(rows), "sites", descriptors.shape[0], "width", descriptors.shape[1])
    pred = {}
    for size in SIZES:
        forecasts = []
        for seed in SEEDS:
            with np.load(FITS / f"M5-{size}-{seed}.npz", allow_pickle=False) as fit:
                np.testing.assert_array_equal(rows, fit["rows"])
                # Sparse first multiply, all unmerged sites and float64 accumulators.
                x = descriptors @ fit["0.weight"].T + fit["0.bias"]
                x = x / (1 + np.exp(-x))
                x = x @ fit["2.weight"].T + fit["2.bias"]
                x = x / (1 + np.exp(-x))
                sites = (x @ fit["4.weight"].T + fit["4.bias"]).ravel()
                replay = np.add.reduceat(sites, first) / counts
                delta = np.max(np.abs(replay - fit["pred"]))
                assert delta < 1e-5
                print(size, seed, "max absolute replay error", f"{delta:.9g}")
                forecasts.append(fit["pred"])
        pred[size] = np.stack(forecasts)
    return pred


def summarize(panel, pred):
    data = load_panel("M5")
    indices = {row["row"]: i for i, row in enumerate(panel)}
    targets = np.empty(len(indices))
    for group in data.values():
        for r in group:
            targets[indices[r["row"]]] = float(r["target"])
    assert sum(map(len, data.values())) == len(indices) == len(panel) == 3265
    for cut in (1, 2, 3):
        for scope in ((20000,), (55000,), SIZES):
            pairs = list(cross_pairs(data, cut, scope))
            formulas = {a["formula"] for a, b in pairs}
            print("cut", cut, "/4", "scope", scope, "formulas", len(formulas), "pairs", len(pairs))
            for side, group in enumerate(("low", "high")):
                members = {pair[side]["row"] for pair in pairs}
                chosen = np.array(sorted(indices[r] for r in members))
                diffs = []
                for size in scope:
                    forecast = pred[size][:, chosen]
                    errors = np.abs(forecast.mean(axis=0) - targets[chosen])
                    individual = np.abs(forecast - targets[chosen]).mean(axis=1)
                    diffs.append(individual)
                    print(size, group, "n", len(chosen), "MAE", f"{errors.mean():.8f}",
                          "hits 0.10 / 0.05", int(sum(errors < 0.10)), int(sum(errors < 0.05)),
                          "seed MAEs", *(f"{v:.8f}" for v in individual))
                if len(scope) == 2:
                    print("  seeds improving", int(sum(diffs[0] > diffs[1])), "of", len(SEEDS))


if __name__ == "__main__":
    with (ROOT / "coverage/M5.csv").open(newline="") as f:
        panel = list(csv.DictReader(f))
    summarize(panel, rebuild(panel))
    print("PASS 39180 forecasts and all matched supports")
