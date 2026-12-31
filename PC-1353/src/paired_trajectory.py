"""Estimate the paired displacement contrast with transported and common particle labels."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from disorder import LAGS, SEEDS, summary
from mc import DIAM, ROOT

RUNS = ROOT / ".private/runs/series"
OUT = ROOT / "results/paired-trajectory"
PLACEMENTS = ("lattice", "offsite")
BOX = np.sqrt(1400)
PINS = 7
BOOTSTRAP_SEED = 135351


def label(movers, pins):
    tree = cKDTree(pins % BOX, boxsize=BOX)
    distance = tree.query(movers % BOX)[0]
    return distance < 8 * DIAM, distance > 24 * DIAM


def weighted_contrast(values, masks):
    near, far = masks
    if near.ndim == 1:
        near = np.broadcast_to(near, values.shape)
        far = np.broadcast_to(far, values.shape)
    return values[near].mean() - values[far].mean()


def load_series(run, stage, lag, reference, key):
    directory = run / f"T{stage}"
    data = np.load(directory / "positions.npy", mmap_mode="r")
    meta = json.loads((directory / "complete.json").read_text())
    assert data.shape == (2304, 1400, 2) and meta["stride"] == 4
    assert sha256(memoryview(data).cast("B")).hexdigest() == reference[key]["frame_sha256"]
    # Recorded frames 9, 18, ..., 2304 are the 256 whole Brownian times.
    frames = data[8::9]
    assert np.all(frames[:, :PINS] == frames[0, :PINS])
    disp = (frames[lag:] - frames[:-lag]) * (2 / DIAM)
    msd = np.einsum("ijk,ijk->ij", disp[:, PINS:], disp[:, PINS:])
    masks = label(frames[:-lag, PINS:], frames[0, :PINS])
    for name, mask in zip(("near", "far"), masks):
        assert mask.sum() == int(reference[key][name + "_count"])
        np.testing.assert_allclose(msd[mask].mean(), float(reference[key][name]), atol=1.e-8, rtol=0)
    return disp, msd, masks


def calculate(seed, stage, lag, reference):
    paths = [RUNS / f"{mode}-{seed}" for mode in PLACEMENTS]
    starts = [np.load(path / "start.npy") for path in paths]
    np.testing.assert_array_equal(starts[0][PINS:], starts[1][PINS:])
    base = starts[0][PINS:]
    cohort = [label(base, s[:PINS]) for s in starts]
    common = tuple(a & b for a, b in zip(*cohort))
    # Keep the same six labelled reference neighbours for both paths. Pins have displacement 0.
    tree = cKDTree(starts[0] % BOX, boxsize=BOX)
    distance, indices = tree.query(base % BOX, k=8)
    assert np.all(distance[:, 0] == 0) and np.max(distance[:, 6]) < np.min(distance[:, 7])
    shell = indices[:, 1:7]
    row = dict(seed=seed, stage=stage, lag=lag, common_near=int(common[0].sum()),
               common_far=int(common[1].sum()))
    paths_data = [load_series(path, stage, lag, reference, (mode, seed, stage))
                  for path, mode in zip(paths, PLACEMENTS)]
    for mode, (disp, msd, masks) in zip(PLACEMENTS, paths_data):
        for other, (_, _, assignment) in zip(PLACEMENTS, paths_data):
            row[f"{mode}_with_{other}"] = weighted_contrast(msd, assignment)
        row[mode + "_common"] = weighted_contrast(msd, common)
        cage = sum(disp[:, idx] for idx in shell.T) / 6
        relative = disp[:, PINS:] - cage
        parts = {
            "coherent": (cage**2).sum(axis=2),
            "relative": (relative**2).sum(axis=2),
            "cross": 2 * (relative * cage).sum(axis=2),
        }
        np.testing.assert_allclose(sum(parts.values()), msd, rtol=1.e-11, atol=1.e-11)
        for part, values in parts.items():
            row[f"{mode}_{part}"] = weighted_contrast(values, common)
    ll, lo = row["lattice_with_lattice"], row["lattice_with_offsite"]
    ol, oo = row["offsite_with_lattice"], row["offsite_with_offsite"]
    row.update(total=oo - ll, trajectory=((ol - ll) + (oo - lo)) / 2,
               relabel=((lo - ll) + (oo - ol)) / 2)
    for name in ("common", "coherent", "relative", "cross"):
        row[name] = row["offsite_" + name] - row["lattice_" + name]
    assert abs(row["trajectory"] + row["relabel"] - row["total"]) < 1.e-12
    assert abs(row["coherent"] + row["relative"] + row["cross"] - row["common"]) < 1.e-12
    return row


def write(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    with (ROOT / "results/series-summary/primary.csv").open() as f:
        reference = {(r["start"], int(r["seed"]), int(r["stage"])): r for r in csv.DictReader(f)}
    rows, table = [], []
    resample = np.random.default_rng(BOOTSTRAP_SEED).integers(0, len(SEEDS), (20000, len(SEEDS)))
    for stage, lag in LAGS.items():
        group = [calculate(seed, stage, lag, reference) for seed in SEEDS]
        rows.extend(group)
        for name in ("total", "trajectory", "relabel", "common", "coherent", "relative", "cross"):
            interval = summary([r[name] for r in group], resample)
            table.append(dict(stage=stage, lag=lag, metric=name, **interval))
            print(stage, name, interval["mean"], interval["t_low"], interval["t_high"],
                  interval["positive"], flush=True)
    write(OUT / "maps.csv", rows)
    write(OUT / "summary.csv", table)


if __name__ == "__main__":
    main()
