"""Conditional chance-linking controls on the original 32 matched RP frames."""
import csv
from pathlib import Path

import numpy as np

from analyze import (bonds, classify_arrays, dislocations, orientation_jumps,
                     orientational_order, periodic)

SEED = 135517690
DRAWS = 500
MAPS = (135510, 135511)
STAGES = ("near", "high")
CONTROLS = ("fixed_centres", "uniform_centres", "fixed_shuffle_all", "uniform_shuffle_all")


def features(xy, box):
    u, v, degree = bonds(xy, box)
    psi = orientational_order(xy, box, u, v, degree)
    pairs = dislocations(xy, box, u, v, degree)
    dipole = periodic(xy[pairs[:, 1]] - xy[pairs[:, 0]], box)
    centres = (xy[pairs[:, 0]] + dipole / 2) % box
    normals = np.column_stack((-dipole[:, 1], dipole[:, 0]))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    jumps = orientation_jumps(xy, box, degree, psi, centres, normals)
    return centres, normals, jumps, int(np.count_nonzero(degree != 6))


def selected(centres, normals, jumps, box):
    return len(classify_arrays(centres, normals, jumps, box,
                               minimum_pairs=3, threshold_deg=3., max_gap=5.6)[1])


def trials(centres, jumps, box, rng):
    """Share the random marks across both controls within a replicate."""
    valid = np.isfinite(jumps)
    for _ in range(DRAWS):
        angles = rng.uniform(0, 2 * np.pi, len(centres))
        normals = np.column_stack((np.cos(angles), np.sin(angles)))
        shuffled = jumps.copy()
        shuffled[valid] = rng.permutation(jumps[valid])
        positions = rng.random(centres.shape) * box
        yield normals, shuffled, positions


def describe(obs, scores):
    # Monte Carlo variation under a conditional randomization, with frames fixed.
    lower, upper = np.quantile(scores, [.025, .975])
    return (f"observed={obs:.7f} random_mean={scores.mean():.7f} "
            f"random_sd={scores.std(ddof=1):.7f} q025={lower:.7f} q975={upper:.7f} "
            f"at_least_observed={np.count_nonzero(scores >= obs)}/{len(scores)}")


def main():
    with Path("results/final-56.csv").open(newline="") as file:
        reference = {(r["run"], r["stage"], int(r["frame"])): r for r in csv.DictReader(file)}
    print(f"seed={SEED} replicates={DRAWS} gap=5.6a jump=3deg maps={MAPS}")
    print("Nulls condition on each saved frame. Replicates do not resample map histories.")
    out = Path("results/review_null_draws.csv")
    summaries = {}
    with out.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["map", "stage", "frame", "defects", "pairs", "finite_jumps",
                         "observed_pairs", "draw", *CONTROLS])
        for pinmap in MAPS:
            run = f"matched-rp-{pinmap}"
            for idx, stage in enumerate(STAGES):
                hits = np.zeros((DRAWS, len(CONTROLS)), dtype=int)
                observed = defects = 0
                with np.load(Path("data") / run / (stage + ".npz")) as data:
                    frames, box = data["positions"], data["box"]
                assert len(frames) == 8
                for frame, xy in enumerate(frames):
                    centres, directions, jumps, nd = features(xy, box)
                    nobs = selected(centres, directions, jumps, box)
                    row = reference[run, stage, frame]
                    assert (nd, len(centres), nobs) == tuple(int(row[key]) for key in
                                                            ("defects", "dislocation_pairs", "gb_pairs"))
                    observed += nobs
                    defects += nd
                    base = [pinmap, stage, frame, nd, len(centres), np.isfinite(jumps).sum(), nobs]
                    rng = np.random.default_rng([SEED, pinmap, idx, frame])
                    missing_rng = np.random.default_rng([SEED, pinmap, idx, frame, 1])
                    for r, (normals, marks, positions) in enumerate(trials(centres, jumps, box, rng)):
                        all_marks = missing_rng.permutation(jumps)
                        counts = [selected(loc, normals, values, box)
                                  for values in (marks, all_marks)
                                  for loc in (centres, positions)]
                        hits[r] += counts
                        writer.writerow([*base, r, *counts])
                ratio, scores = 2 * observed / defects, 2 * hits / defects
                summaries[pinmap, stage] = ratio, scores
                print(f"{pinmap} {stage} observed_pairs={observed} defects={defects}")
                for j, label in enumerate(CONTROLS):
                    print(label, describe(ratio, scores[:, j]), flush=True)
    changes = []
    for pinmap in MAPS:
        near, high = (summaries[pinmap, stage] for stage in STAGES)
        delta = high[0] - near[0], high[1] - near[1]
        changes.append(delta)
        for j, label in enumerate(CONTROLS):
            print(pinmap, "high-near", label, describe(delta[0], delta[1][:, j]))
    for j, label in enumerate(CONTROLS):
        print("map mean high-near", label, describe(np.mean([c[0] for c in changes]),
              np.mean([c[1][:, j] for c in changes], axis=0)))
    print("PASS: all 32 observed frame numerators, denominators and match counts reproduced.")


if __name__ == "__main__":
    main()
