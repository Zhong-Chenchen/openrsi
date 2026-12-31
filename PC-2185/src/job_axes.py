"""Cross residence and workplace perturbations, including the exact eight-block law."""
from __future__ import annotations

import argparse
from itertools import combinations_with_replacement
import json
from math import factorial, prod
from pathlib import Path

import numpy as np

from check_ny_jobs import A
from job_geography import bands, load_years
from london_opportunities import blocks, projection
from selection_common_support import write_output
from validate_tlc_inputs import digest_file

YEARS = (2002, 2022)
AXES = ("home", "work", "joint")
REFERENCE = A / "bootstrap_2002_2022_km_500.json"
SPATIAL = Path("results/job_spatial.json")


def exact_law():
    # Sorting the eight drawn blocks collapses every ordering to one vector.
    vectors = []
    masses = []
    for sequence in combinations_with_replacement(range(8), 8):
        copies = np.bincount(sequence, minlength=8)
        vectors.append(copies)
        masses.append(factorial(8) // prod(factorial(v) for v in copies))
    assert len(vectors) == 6435 and sum(masses) == 8**8
    return np.stack(vectors), np.array(masses)


def profile_batch(x, exposure, observed):
    """Root of the mean log-distance score, with a bracketed Newton update."""
    target = (observed @ x) / observed.sum(axis=1)
    centered = x - x.mean()
    gamma = np.zeros(len(target))
    lower = np.full_like(gamma, -5.)
    upper = np.full_like(gamma, 5.)
    for _ in range(36):
        weights = exposure * np.exp(-gamma[:, None] * centered)
        mass = weights.sum(axis=1)
        mean = (weights @ x) / mass
        score = mean - target
        done = np.abs(score) < 5e-13
        if done.all():
            return gamma, float(np.max(np.abs(score)))
        variance = (weights @ (x*x)) / mass - mean**2
        assert (variance > 0).all()
        lower = np.where(score > 0, gamma, lower)
        upper = np.where(score < 0, gamma, upper)
        trial = gamma + score/variance
        safe = (lower < trial) & (trial < upper)
        gamma = np.where(done, gamma, np.where(safe, trial, (lower+upper)/2))
    raise ArithmeticError(f"Unresolved tilted means, max error {max(abs(score))}")


def endpoint_inputs(table, resolution, labels, i, j):
    jobs = table["states"].sum(1).astype(float)
    origin_base = jobs[i] * jobs[j]
    if resolution == 64:
        flow = table["flow"][0].astype(float)
        work_label = labels
    else:
        flow = table["workplaces"].astype(float)
        work_label = labels[table["groups"]]
    by_block = []
    for b in range(8):
        subset = flow[:, work_label == b]
        by_block.append((subset @ subset.T)[i, j])
    by_block = np.stack(by_block)
    assert np.array_equal(by_block.sum(axis=0), (flow @ flow.T)[i, j])
    assert (by_block.sum(axis=0) <= origin_base).all()
    return origin_base, by_block, flow, work_label


def fit_changes(inputs, x, labels, i, j, vectors, axis):
    # h_i h_j weights the home pair, w_b weights each workplace term once.
    results = []
    max_error = 0.
    for start in range(0, len(vectors), 64):
        draw = vectors[start:start+64]
        home = np.ones_like(draw) if axis == "work" else draw
        work = np.ones_like(draw) if axis == "home" else draw
        weights = home[:, labels[i]] * home[:, labels[j]]
        gamma = []
        for base, by_block, _, _ in inputs:
            observed = weights * (work @ by_block)
            fitted, error = profile_batch(x, weights*base, observed)
            gamma.append(fitted)
            max_error = max(max_error, error)
        results.extend(gamma[1] - gamma[0])
    return np.asarray(results), max_error


def direct_check(inputs, x, labels, i, j, vectors, axis, values):
    """Use individual work labels, no block collapse, and a scalar Brent root."""
    errors = []
    for idx in np.unique(np.linspace(0, len(vectors)-1, min(11, len(vectors)), dtype=int)):
        draw = vectors[idx]
        home = np.ones_like(draw) if axis == "work" else draw
        weight = home[labels[i]] * home[labels[j]]
        keep = weight > 0
        gamma = []
        for base, _, flow, work_label in inputs:
            work = np.ones_like(draw) if axis == "home" else draw
            events = ((flow * work[work_label]) @ flow.T)[i, j]
            gamma.append(projection(x[keep], (weight*base)[keep], (weight*events)[keep]))
        errors.append(abs(gamma[1]-gamma[0]-values[idx]))
    assert max(errors) < 2e-10
    return max(errors)


def summary(values, masses):
    levels = np.array([.025, .5, .975])
    if masses is None:
        quantiles = np.quantile(values, levels)
        masses = np.ones(len(values), dtype=np.int64)
    else:
        order = np.argsort(values)
        cumulative = np.cumsum(masses[order])
        quantiles = values[order[np.searchsorted(cumulative, levels*cumulative[-1])]]
    return dict(quantiles=quantiles.tolist(), positive_mass=int(masses[values > 0].sum()),
                negative_mass=int(masses[values < 0].sum()), total_mass=int(masses.sum()),
                minimum=float(min(values)), maximum=float(max(values)),
                min_abs=float(min(abs(values))))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pilot", action="store_true")
    opt = parser.parse_args()
    tables, _ = load_years(YEARS)
    centers = tables[YEARS[0]]["centers"]
    logdist, eligible = bands(centers)["km"]
    i, j = np.where(np.triu(eligible, 1))
    x = logdist[i, j]
    assert len(x) == 2012
    labels = blocks(centers)
    discrete = json.loads(REFERENCE.read_text())
    smooth = json.loads(SPATIAL.read_text())
    assert labels.tolist() == smooth["metadata"]["blocks"]
    for k, members in enumerate(discrete["blocks"]):
        assert np.all(labels[members] == k)
    reference = smooth["comparisons"]["2002_2022_km"]["full"]
    draws = np.array(reference["draws"])
    n = 5 if opt.pilot else 1000
    weights = 8 * np.random.default_rng(218502).dirichlet(np.ones(8), size=n)
    copies, masses = exact_law()
    old = discrete["replicates"][:min(n, 500)]
    recorded = np.stack([np.bincount(r["block_draw"], minlength=8) for r in old])
    if opt.pilot:
        copies = np.vstack([recorded, 8*np.eye(8, dtype=int)])
        masses = None
    index = {tuple(row): k for k, row in enumerate(copies)}
    mapping = [index[tuple(row)] for row in recorded]
    scenarios = {"point": (np.ones((1, 8)), None),
                 "deletion": (1-np.eye(8, dtype=int), None),
                 "discrete": (copies, masses), "continuous": (weights, None)}
    hashes = {str(path): digest_file(path) for path in (
        Path(__file__).relative_to(Path.cwd()), REFERENCE, SPATIAL, Path("results/ny_jobs_check.json"))}
    out = dict(complete=False, pilot=opt.pilot, years=YEARS, home_pairs=len(x),
               block_labels=labels.tolist(), seed_continuous=218502, files=hashes,
               exact_order="lexicographic combinations_with_replacement(range(8), 8)",
               contrasts={})
    for resolution, column in ((64, 2), (2325, 3)):
        inputs = [endpoint_inputs(tables[y], resolution, labels, i, j) for y in YEARS]
        target = out["contrasts"][str(resolution)] = {}
        for name, (vectors, multiplicity) in scenarios.items():
            rows = target[name] = {}
            arrays = {}
            for axis in AXES:
                values, error = fit_changes(inputs, x, labels, i, j, vectors, axis)
                check = direct_check(inputs, x, labels, i, j, vectors, axis, values)
                arrays[axis] = values
                row = dict(values=values.tolist(), score_max=error, direct_max=check,
                           summary=summary(values, multiplicity))
                if name == "point":
                    assert abs(values[0] - reference["point"][column]) < 2e-10
                if name == "continuous" and axis == "home":
                    row["archived_max"] = float(max(abs(values-draws[:n, column])))
                if resolution == 64 and name == "discrete" and axis == "joint":
                    original = [r["opportunity_change"] for r in old]
                    row["archived_max"] = float(max(abs(values[mapping]-original)))
                assert row.get("archived_max", 0.) < 2e-10
                rows[axis] = row
                print(resolution, name, axis, row["summary"], flush=True)
            for axis in ("home", "work"):
                rows[f"joint_minus_{axis}"] = summary(arrays["joint"]-arrays[axis], multiplicity)
            write_output(opt.out, out)
    out["complete"] = True
    write_output(opt.out, out)


if __name__ == "__main__":
    main()
