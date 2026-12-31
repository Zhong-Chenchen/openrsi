"""Recover inputs from damping and transfer columns and minimize by bisection."""
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"


def bisect(h, t, w):
    def feasible(m):
        return w+3*m >= 0 and max(t-2*m, 0)**2 <= h*(w+3*m)

    if feasible(0):
        return 0.
    lo, hi = 0., 1.
    while not feasible(hi):
        hi *= 2
    for _ in range(90):
        mid = (lo+hi)/2
        if feasible(mid):
            hi = mid
        else:
            lo = mid
    return hi


def main():
    with (RESULTS / "pair_moments.csv").open() as stream:
        source = list(csv.DictReader(stream))
    calculated = json.loads((RESULTS / "viscous_bound.json").read_text())
    assert len(source) == len(calculated) == 396
    windows = {}
    independent = {}
    for name in ("base", "fine60", "halfdt"):
        data = json.loads((RESULTS / f"galerkin_tradeoff_{name}.json").read_text())
        old = json.loads((RESULTS / f"blocks_{name}.json").read_text())
        independent[name] = {(row["K"], row["observable"]): row["mean"] for row in old["rows"]
                             if row["filter"] == "gaussian"}
        for block, w in enumerate([data["window"], *data["blocks_50"]]):
            for row in w["rows"]:
                windows[name, block, int(row["K"])] = (data["parameters"]["alpha"], w, row)
    max_error, least_det = 0., float("inf")
    positive = {k: [0, 0] for k in ("measured", "centered", "viscous")}
    examples = []
    for sample, expected in zip(source, calculated):
        idx = name, block, K = sample["run"], int(sample["block"]), int(sample["K"])
        assert idx == (expected["run"], expected["block"], expected["K"])
        alpha, w, row = windows.pop(idx)
        B, S, LB, LS = [float(sample[k]) for k in ("B", "S", "L_B", "L_S")]
        if block == 0:
            b, s = independent[name][K, "B"], independent[name][K, "S_pair"]
            assert np.allclose([B, S, LB, LS], [b[0], s[0], -b[2], -s[2]],
                               rtol=1e-12, atol=1e-10)
        A, r, M = w["A"], row["r"], w["M"]
        R = row["lambda"]*A
        full = np.array([[w["D0_over_A"]*A+R, 2*LS], [2*LS, 3*LB-R]])
        mean = np.array([1., r])
        centered = full-8*alpha*M**2*np.outer(mean, mean)
        viscous = full-4*alpha*np.array([[w["fourth_moment"]+B, 2*S], [2*S, 2*B]])
        assert np.linalg.eigvalsh(centered-viscous)[0] >= -1e-9
        for kind, matrix in (("measured", full), ("centered", centered), ("viscous", viscous)):
            gram = matrix/A
            assert np.linalg.eigvalsh(gram)[0] >= -1e-12
            least_det = min(least_det, float(np.linalg.det(gram)))
            # Undo the actual transfers only after constructing the loss matrix.
            h = gram[0, 0]
            t = gram[0, 1]+2*row["export_S_over_A"]
            v = gram[1, 1]-3*row["minus_export_B_over_A"]
            result = bisect(h, t, v)
            max_error = max(max_error, float(abs(result-expected[kind])))
            if result > 1e-12:
                positive[kind][int(block > 0)] += 1
                if block == 0 and kind == "viscous":
                    examples.append([name, K, float(result), float(expected["m"])])
        assert abs(expected["m"]-row["directional_max_over_A"]) < 1e-14
    assert not windows and max_error < 1e-12
    print(json.dumps({"status": "pass", "cases": len(source), "roots": 3*len(source),
                      "min_gram_determinant": least_det, "max_root_error": max_error,
                      "positive_counts_whole_then_blocks": positive,
                      "positive_viscous_whole_run_K_bound_m": examples}, indent=2))


if __name__ == "__main__":
    main()
