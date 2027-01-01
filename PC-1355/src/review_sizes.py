"""Apply both fixed-centre nulls to all three original near-stage RP sizes."""
import csv
from pathlib import Path

import numpy as np

from review_nulls import DRAWS, SEED, features, selected, trials

SIZES = {"small": 1024, "matched": 4356, "large": 9216}
RUNS = {"small": (135530, 135531, 135532),
        "matched": (135510, 135511), "large": (135530, 135531, 135532)}


def main():
    with Path("results/final-56.csv").open() as f:
        reference = {(r["run"], int(r["frame"])): r for r in csv.DictReader(f)
                     if r["stage"] == "near"}
    with Path("results/review_null_draws.csv").open() as f:
        middle = {(int(r["map"]), int(r["frame"]), int(r["draw"])): r
                  for r in csv.DictReader(f) if r["stage"] == "near"}
    outputs = {}
    print("Implanted RP at inverse coupling 0.0140, 5.6a gap, 3 degree jump")
    print(f"seed={SEED} draws={DRAWS} centres fixed, normals uniform, jumps permuted")
    with Path("results/review_size_draws.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["run", "n", "frame", "defects", "observed_pairs", "draw",
                         "fixed_centres", "fixed_shuffle_all"])
        for name, size in SIZES.items():
            maps = []
            for pinmap in RUNS[name]:
                run = f"{name}-rp-{pinmap}"
                with np.load(Path("data") / run / "near.npz") as data:
                    frames, box = data["positions"], data["box"]
                assert frames.shape == (8, size, 2)
                totals = np.zeros((DRAWS+1, 2), dtype=int)
                defects = 0
                for frame, xy in enumerate(frames):
                    centres, directions, jumps, nd = features(xy, box)
                    observed = selected(centres, directions, jumps, box)
                    ref = reference[run, frame]
                    assert nd == int(ref["defects"]) and observed == int(ref["gb_pairs"])
                    assert float(ref["gamma_inverse"]) == .014
                    defects += nd
                    totals[-1] += observed
                    # Distinct streams for small and large boxes with the same nominal map seed.
                    seed = [SEED, pinmap, 0, frame, size]
                    rng = np.random.default_rng(seed)
                    all_rng = np.random.default_rng(seed + [1])
                    randomizations = trials(centres, jumps, box, rng)
                    for r in range(DRAWS):
                        if name == "matched":
                            row = middle[pinmap, frame, r]
                            counts = [int(row[x]) for x in ("fixed_centres", "fixed_shuffle_all")]
                        else:
                            normals, marks, _ = next(randomizations)
                            counts = [selected(centres, normals, v, box)
                                      for v in (marks, all_rng.permutation(jumps))]
                        writer.writerow([run, size, frame, nd, observed, r, *counts])
                        totals[r] += counts
                scores = 2 * totals / defects
                maps.append(scores)
                print(f"{run} D={defects} observed={scores[-1,0]:.7f}",
                      "mean_null", *(f"{v:.7f}" for v in scores[:-1].mean(axis=0)), flush=True)
            outputs[name] = np.mean(maps, axis=0)
    outputs["large-small"] = outputs["large"] - outputs["small"]
    for group, data in outputs.items():
        for i, label in enumerate(("fixed_centres", "fixed_shuffle_all")):
            values = data[:-1, i]
            obs = data[-1, i]
            lo, hi = np.quantile(values, [.025, .975])
            print(f"{group} {label} obs={obs:.7f} null={values.mean():.7f} "
                  f"excess={obs-values.mean():+.7f} q025={lo:.7f} q975={hi:.7f} "
                  f"ge={np.count_nonzero(values >= obs)}/{DRAWS}")


if __name__ == "__main__":
    main()
