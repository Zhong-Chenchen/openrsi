"""Compute the PC-1910 geometric coverage on the prepared OQMD21 arrays.

The reader uses only OQMD structure arrays and the H mask.  It never opens the
upstream CSV and does not load ``source_y.npy``.  The descriptor and nearest
neighbour rule match ``graphs.py`` and ``coverage_sites.py``: two Gaussian
radial channels, a fixed random seven-dimensional species embedding, same
central-species matching, a 75th development-site percentile, and nested
20,000/55,000 at-most-four-element prefixes.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import gcd
from pathlib import Path
import csv
import hashlib
import json
import time

import numpy as np
from scipy.spatial import cKDTree


CACHE = Path("../PC-6824/local/oqmd")
OUT = Path("evidence/oqmd")
SEED = 93254
SIZES = (20_000, 55_000)
DEV_SIZE = 2_500
CUTOFF = 4.0


def reduced_key(z):
    counts = Counter(map(int, z))
    divisor = 0
    for value in counts.values():
        divisor = gcd(divisor, value)
    return tuple((element, count // divisor) for element, count in sorted(counts.items()))


def key_text(key):
    return "Z" + "_".join(f"{z}x{n}" for z, n in key)


def site_descriptors(row, ptr, z, frac, cell, species, embed):
    """Return central atomic numbers and 14-dimensional site descriptors."""
    lo, hi = int(ptr[row]), int(ptr[row + 1])
    atomic = np.asarray(z[lo:hi], dtype=np.int16)
    f = np.asarray(frac[lo:hi], dtype=np.float64)
    lattice = np.asarray(cell[row], dtype=np.float64)
    if len(atomic) == 0 or not np.isfinite(lattice).all() or not np.isfinite(f).all():
        raise ValueError(f"invalid OQMD structure row {row}")
    inverse = np.linalg.inv(lattice)
    positions = (f @ lattice)
    positions = (positions @ inverse % 1.0) @ lattice
    limits = np.ceil(CUTOFF * np.linalg.norm(inverse, axis=0)).astype(int)
    offsets = np.stack(
        np.meshgrid(*(np.arange(-bound, bound + 1) for bound in limits), indexing="ij"),
        axis=-1,
    ).reshape(-1, 3)
    points = ((offsets @ lattice)[:, None, :] + positions[None, :, :]).reshape(-1, 3)
    edges = cKDTree(positions).sparse_distance_matrix(
        cKDTree(points), CUTOFF, output_type="coo_matrix"
    )
    valid = edges.data > 1e-6
    if int((~valid).sum()) != len(atomic):
        raise ValueError(f"coincident sites in OQMD row {row}")
    source = edges.row[valid]
    target = edges.col[valid] % len(atomic)
    distances = edges.data[valid]
    channel = np.searchsorted(species, atomic[target])
    sums = np.zeros((len(atomic), len(species), 2), dtype=np.float64)
    weight = np.exp(-0.5 * ((distances - 1.9) / 0.46) ** 2)
    weight *= np.minimum(1.0, (CUTOFF - distances) * 2.0) / 3.0
    np.add.at(sums[:, :, 0], (source, channel), weight)
    weight = np.exp(-0.5 * ((distances - 3.0) / 0.46) ** 2)
    weight *= np.minimum(1.0, (CUTOFF - distances) * 2.0) / 3.0
    np.add.at(sums[:, :, 1], (source, channel), weight)
    descriptor = np.concatenate((sums[:, :, 0] @ embed, sums[:, :, 1] @ embed), axis=1)
    return atomic, descriptor


def make_trees(rows, ptr, z, frac, cell, species, embed, label):
    central_parts = []
    descriptor_parts = []
    started = time.monotonic()
    for count, row in enumerate(rows, 1):
        central, descriptor = site_descriptors(row, ptr, z, frac, cell, species, embed)
        central_parts.append(central)
        descriptor_parts.append(descriptor)
        if count % 5000 == 0:
            print(f"{label} structures {count}/{len(rows)} elapsed {time.monotonic() - started:.1f}s", flush=True)
    central = np.concatenate(central_parts)
    descriptor = np.concatenate(descriptor_parts)
    trees = {}
    for element in species:
        mask = central == element
        if np.any(mask):
            trees[int(element)] = cKDTree(descriptor[mask])
    print(f"{label} sites {len(central)} trees {len(trees)} elapsed {time.monotonic() - started:.1f}s", flush=True)
    return trees


def distances_for_row(row, ptr, z, frac, cell, species, embed, trees):
    central, descriptor = site_descriptors(row, ptr, z, frac, cell, species, embed)
    distances = np.full(len(central), np.inf, dtype=np.float64)
    for element in np.unique(central):
        mask = central == element
        distances[mask] = trees[int(element)].query(descriptor[mask], workers=1)[0]
    return distances


def digest_bytes(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-train", type=int, default=None, help="smoke-test cap, does not produce a fixed result")
    parser.add_argument("--max-test", type=int, default=None, help="smoke-test cap, does not produce a fixed result")
    parser.add_argument("--tag", default="full")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    ptr = np.load(CACHE / "ptr.npy", mmap_mode="r")
    z = np.load(CACHE / "z.npy", mmap_mode="r")
    frac = np.load(CACHE / "frac.npy", mmap_mode="r")
    cell = np.load(CACHE / "cell.npy", mmap_mode="r")
    has_h = np.load(CACHE / "has_h.npy", mmap_mode="r")
    rows = np.flatnonzero(~has_h)
    keys = []
    for row in rows:
        keys.append(reduced_key(z[int(ptr[row]):int(ptr[row + 1])]))
    multiplicity = Counter(keys)
    train_pool = np.asarray([int(row) for row, key in zip(rows, keys) if len(key) < 5], dtype=np.int64)
    test_rows = np.asarray(
        [int(row) for row, key in zip(rows, keys) if len(key) >= 5 and multiplicity[key] > 1],
        dtype=np.int64,
    )
    rng = np.random.default_rng(SEED)
    permutation = rng.permutation(train_pool)
    if args.max_train is None:
        train_sizes = SIZES
        train_prefixes = [permutation[:size] for size in SIZES]
        dev_rows = permutation[SIZES[-1]:SIZES[-1] + DEV_SIZE]
    else:
        smoke = min(args.max_train, len(permutation))
        train_sizes = (smoke,)
        train_prefixes = [permutation[:smoke]]
        dev_rows = permutation[smoke:smoke + min(100, DEV_SIZE)]
    if args.max_test is not None:
        test_rows = test_rows[:args.max_test]
    # `z` is site-packed, so row indices cannot index it directly.  The
    # prepared source alphabet is small and fixed.  Removing atomic number 1
    # keeps the random draw identical to the H-free selected structures.
    species = np.unique(z)
    species = species[species != 1]
    generator = np.random.default_rng(5963)
    embed = generator.normal(size=(len(species), 7))
    embed /= np.linalg.norm(embed, axis=1, keepdims=True)

    trees_by_size = {}
    for size, prefix in zip(train_sizes, train_prefixes):
        trees_by_size[size] = make_trees(prefix, ptr, z, frac, cell, species, embed, f"train{size}")
    development = []
    for row in dev_rows:
        distances = distances_for_row(int(row), ptr, z, frac, cell, species, embed, trees_by_size[train_sizes[-1]])
        development.extend(distances.tolist())
    development = np.asarray(development, dtype=np.float64)
    threshold = float(np.quantile(development, 0.75))
    if not np.isfinite(threshold):
        raise ValueError("non-finite development threshold")

    output = OUT / f"coverage-{args.tag}.csv"
    records = []
    with output.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["row", "id", "formula_key", "n_elements", "sites", *[f"poor{size}" for size in train_sizes]])
        for count, row in enumerate(test_rows, 1):
            row = int(row)
            key = reduced_key(z[int(ptr[row]):int(ptr[row + 1])])
            distances = [distances_for_row(row, ptr, z, frac, cell, species, embed, trees_by_size[size]) for size in train_sizes]
            poor = [int(np.count_nonzero(distance > threshold)) for distance in distances]
            sites = int(ptr[row + 1] - ptr[row])
            writer.writerow([row, int(ids[row]), key_text(key), len(key), sites, *poor])
            records.append((key, poor, sites))
            if count % 1000 == 0:
                print(f"test structures {count}/{len(test_rows)}", flush=True)
    support = {}
    for index, size in enumerate(train_sizes):
        by_formula = defaultdict(list)
        for key, poor, sites in records:
            by_formula[key].append((poor[index], sites))
        supported = []
        for key, values in by_formula.items():
            low = any(2 * poor < sites for poor, sites in values)
            high = any(2 * poor >= sites for poor, sites in values)
            if low and high:
                supported.append(key)
        support[str(size)] = {
            "formulas": len(supported),
            "rows": sum(len(by_formula[key]) for key in supported),
            "formula_element_counts": dict(sorted(Counter(len(key) for key in supported).items())),
        }
    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cache": str(CACHE),
        "manifest": json.loads((CACHE / "manifest.json").read_text()),
        "tag": args.tag,
        "seed": SEED,
        "train_sizes": list(map(int, train_sizes)),
        "development_rows": int(len(dev_rows)),
        "development_sites": int(len(development)),
        "threshold": threshold,
        "threshold_ties": int(np.count_nonzero(development == threshold)),
        "test_rows": int(len(test_rows)),
        "test_formulas": int(len({key for key, _, _ in records})),
        "support": support,
        "coverage_sha256": digest_bytes(output),
        "smoke": args.max_train is not None or args.max_test is not None,
    }
    summary_path = OUT / f"coverage-{args.tag}.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
