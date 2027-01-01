"""Find 1-Lipschitz test functions. Only the separate integer verifier proves the bound."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1] / "results"
GRID = np.arange(-100, 401) / 100
SCALE = 10**7
# Endpoints in thousandths of an eV per H site.
CUTS = (3070, 3280, 3380, 3450, 3500, 3550, 3600, 3700, 3900, 4460)


def supports(hist):
    known = set(hist["single_bin"])
    missing = set()
    groups = []
    for i, count in enumerate(hist["heights_as_counts"]):
        indices = range(5 * i, 5 * i + 6)
        if i in known:
            groups.append((count, indices))
        else:
            missing.update(indices)
    groups.append((890, sorted(missing)))
    groups.append((428, (0, 500)))
    assert sum(count for count, _ in groups) == 13863
    return groups


def search(lo, hi, groups, z, weights, mae):
    # Variables are phi at grid knots, lower bounds on phi(x)-lambda*|x|
    # by support group, lambda, and an upper bound on the correction term.
    width = len(GRID) + len(groups) + 2
    constraints = []
    rhs = []
    for j in range(len(GRID) - 1):
        row = np.zeros(width)
        row[j:j + 2] = (1, -1)
        constraints.extend((row, -row))
        rhs.extend((0.01, 0.01))
    objective = np.zeros(width)
    objective[-2:] = (mae, -1)
    for group, (count, indices) in enumerate(groups, len(GRID)):
        objective[group] = count / 13863
        for j in indices:
            row = np.zeros(width)
            row[group] = 1
            row[j] = -1
            row[-2] = abs(GRID[j])
            constraints.append(row)
            rhs.append(0)

    for tick in range(lo, hi + 1):
        values = tick * z / 1000
        position = np.clip((values + 1) * 100, 0, 500)
        left = np.minimum(position.astype(int), 499)
        fraction = position - left
        row = np.zeros(width)
        row[-1] = -1
        np.add.at(row, left, weights * (1 - fraction))
        np.add.at(row, left + 1, weights * fraction)
        constraints.append(row)
        rhs.append(-weights @ np.maximum(values - 4, 0))

    bounds = [(None, None)] * width
    bounds[100] = (0, 0)
    bounds[-2] = (-1, 1)
    result = linprog(-objective, A_ub=np.array(constraints), b_ub=rhs,
                     bounds=bounds, method="highs")
    if not result.success:
        raise RuntimeError(result.message)
    phi = np.rint(SCALE * result.x[:len(GRID)]).astype(int)
    # A floating optimizer can exceed the slope constraint by a few ulps.
    for i in range(1, len(phi)):
        step = SCALE // 100
        phi[i] = np.clip(phi[i], phi[i - 1] - step, phi[i - 1] + step)
    return {"start": lo, "stop": hi, "lambda": round(result.x[-2] * SCALE),
            "phi": phi.tolist()}


def main():
    paper = json.loads((RESULTS / "paper.json").read_text())
    groups = supports(paper["S20"]["100%"])
    mae = next(p["h"] for p in paper["S19"] if p["n"] == 803669)
    frequencies = json.loads((RESULTS / "h_fractions.json").read_text())["frequencies"]
    z = np.array([float(Fraction(s)) for s in frequencies])
    weights = np.array(list(frequencies.values())) / 13863
    blocks = [search(lo, hi, groups, z, weights, mae) for lo, hi in zip(CUTS, CUTS[1:])]
    print(json.dumps({"scale": SCALE, "blocks": blocks}, separators=(",", ":")))


if __name__ == "__main__":
    main()
