"""Score the fixed fresh-seed tests and reconstruct site predictions in NumPy."""
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1] / "evidence"
FITS = ROOT / "fresh-seeds"
PAIRS = ((54101, 67036, 0.10), (120535, 117233, 0.05))
SIZES = (20000, 55000)
SEEDS = range(1913, 1919)


def evaluate(rows, model):
    # Expanded sites in float64, no coalescing and no PyTorch readout.
    state = rows
    for layer in ("0", "2", "4"):
        state = state @ model[layer + ".weight"].T + model[layer + ".bias"]
        if layer != "4":
            state = state / (1 + np.exp(-state))
    return float(state.mean())


def main():
    with (ROOT / "coverage/M5.csv").open(newline="") as f:
        panel = list(csv.DictReader(f))
    ids = [int(row["row"]) for row in panel]
    assert len(set(ids)) == len(ids) == 3265
    inputs = np.load(FITS / "site-inputs.npz", allow_pickle=False)
    original = {}
    for size in SIZES:
        with (ROOT / f"estimates/M5-{size}-graph.csv").open(newline="") as f:
            original[size] = {int(r["row"]): r for r in csv.DictReader(f)}
    results = {}
    discrepancies = []
    for size in SIZES:
        for seed in SEEDS:
            name = f"M5-{size}-{seed}"
            weights = FITS / (name + ".npz")
            checksum = sha256(weights.read_bytes()).hexdigest()
            assert (FITS / (name + ".txt")).read_text().splitlines()[-1] == "PASS " + checksum
            with np.load(weights, allow_pickle=False) as model:
                np.testing.assert_array_equal(model["rows"], ids)
                forecasts = model["pred"]
                assert len(forecasts) == 3265 and np.isfinite(forecasts).all()
                for key in inputs.files:
                    i = int(key)
                    replay = evaluate(inputs[key], model)
                    recorded = forecasts[ids.index(i)]
                    discrepancies.append(abs(replay - recorded))
                    results[i, size, seed] = (recorded, replay)
    assert len(discrepancies) == 48 and max(discrepancies) < 1e-5
    print("12 fits x 3265 forecasts. 48 independent site readouts agree within 1e-5.")

    with (ROOT / "pairwise/labels-M5.csv").open(newline="") as f:
        targets = {int(r["row"]): float(r["native"]) for r in csv.DictReader(f)}
    for first, second, tolerance in PAIRS:
        floor = abs(targets[first] - targets[second]) / 2
        assert floor >= tolerance
        selected = [panel[ids.index(i)] for i in (first, second)]
        low, high = selected
        assert low["formula"] == high["formula"]
        assert 4 * int(low["poor20000"]) < 3 * int(low["sites"])
        assert 4 * int(high["poor55000"]) >= 3 * int(high["sites"])
        print(low["formula"], first, second, "tolerance", tolerance, "constant floor", floor)
        passed = 0
        for seed in SEEDS:
            errors = [tuple(abs(x - targets[i]) for x in results[i, size, seed])
                      for size in SIZES for i in (first, second)]
            assert all((x < tolerance) == (y < tolerance) for x, y in errors)
            worst = max(x for x, y in errors)
            passed += int(worst < tolerance)
            print("seed", seed, "errors", *(f"{x:.9f}" for x, y in errors), "pass", worst < tolerance)
        ensemble = max(abs(np.mean([results[i, size, s][0] for s in SEEDS]) - targets[i])
                       for size in SIZES for i in (first, second))
        earlier = sum(all(abs(float(original[size][i][f"seed{s}"]) - targets[i]) < tolerance
                          for size in SIZES for i in (first, second)) for s in range(1910, 1913))
        assert earlier == 3
        print("fresh successes", passed, "/ 6", "all six", passed == 6, "combined", passed + earlier,
              "/ 9", "fresh ensemble worst", f"{ensemble:.9f}", "pass", ensemble < tolerance)
    print("PASS")


if __name__ == "__main__":
    main()
