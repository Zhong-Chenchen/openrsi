"""Quantitative B/S transfer bounds with measured pair losses and drag removal."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
MOMENTS = RESULTS / "pair_moments.csv"
NAMES = ("base", "fine60", "halfdt")
VARIANTS = ("measured", "centered", "viscous")


def extract_moments(output):
    """Keep the two quartics and signed damping data for each weighted window."""
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["run", "block", "K", "B", "S", "L_B", "L_S"])
        for name in NAMES:
            with np.load(ROOT / ".private/dns" / f"{name}_diag.npz", allow_pickle=False) as data:
                times, widths = data["t"], data["cutoffs"]
                assert data["obs"][[3, 5]].tolist() == ["B", "S_pair"]
                table = data["table"][:, len(widths):]
                for block in range(11):
                    start = 100+50*max(block-1, 0)
                    end = start+50 if block else 600
                    samples = table[(times >= start) & (times <= end)]
                    weights = np.ones(len(samples))
                    weights[[0, -1]] = .5
                    means = np.average(samples, weights=weights, axis=0)
                    for K, row in zip(widths, means):
                        B, S = row[3], row[5]
                        writer.writerow([name, block, int(K), B[0], S[0], -B[2], -S[2]])


def lower(H, T, W):
    """Smallest m>=0 with W+3m>=0 and (T-2m)_+^2 <= H(W+3m)."""
    if H < 0:
        raise ValueError("Negative diagonal")
    floor = max(0., -W/3)
    t, w = T-2*floor, max(W, 0.)
    if t <= 0 or t*t <= H*w:
        return floor
    if H == 0:
        return floor+t/2
    # The smaller quadratic root, rationalized after shifting by floor.
    gap = t*t-H*w
    discriminant = H*(9*H+24*t+16*w)
    return floor + 2*gap/(4*t+3*H+math.sqrt(discriminant))


def bounds(window, row, moments, alpha):
    scale = 4*alpha/window["A"]
    c, r = row["c"], row["r"]
    lam = row["lambda"]
    d = row["e"]/2+c+r-1
    H = window["D0_over_A"] + lam
    T = c+r-2*row["ell_S"]
    W = 1+2*d-3*row["ell_B"]-lam
    center = 2*scale*window["M"]**2
    B, S = moments["B"], moments["S"]
    variants = {
        "measured": (H, T, W),
        "centered": (H-center, T-center*r, W-center*r*r),
        "viscous": (H-scale*(window["fourth_moment"]+B), T-2*scale*S, W-2*scale*B),
    }
    answer = {}
    for key, (h, t, w) in variants.items():
        x = t-2*row["export_S_over_A"]
        y = w+3*row["minus_export_B_over_A"]
        slack = h*y-x*x
        bound = lower(h, t, w)
        assert h >= 0 and y >= -1e-12 and slack >= -1e-11
        assert bound <= row["directional_max_over_A"]+1e-12
        answer[key] = bound
    assert answer["measured"] <= answer["centered"]+1e-12
    assert answer["centered"] <= answer["viscous"]+1e-12
    return answer


def calculate():
    with MOMENTS.open() as stream:
        moments = {(r["run"], int(r["block"]), int(r["K"])):
                   {key: float(r[key]) for key in ("B", "S", "L_B", "L_S")}
                   for r in csv.DictReader(stream)}
    records = []
    for name in NAMES:
        data = json.loads((RESULTS / f"galerkin_tradeoff_{name}.json").read_text())
        alpha = data["parameters"]["alpha"]
        for j, window in enumerate([data["window"], *data["blocks_50"]]):
            for row in window["rows"]:
                key = name, j, int(row["K"])
                result = bounds(window, row, moments.pop(key), alpha)
                records.append({"run": name, "block": j, "K": key[2],
                                "m": row["directional_max_over_A"], **result})
    assert not moments and len(records) == 396
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--extract", action="store_true",
                        help="Rebuild the portable quartic inputs from local diagnostics")
    if parser.parse_args().extract:
        extract_moments(MOMENTS)
    print(json.dumps(calculate(), indent=2, allow_nan=False))
