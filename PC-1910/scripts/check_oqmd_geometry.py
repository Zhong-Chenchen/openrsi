"""Independent periodic-image spot check for the OQMD coverage lock."""

from collections import Counter
from datetime import datetime, timezone
from math import gcd
from pathlib import Path
import csv
import json
import time

import numpy as np
from scipy.spatial import cKDTree

from oqmd_coverage import CACHE, SEED, SIZES, CUTOFF, site_descriptors


OUT = Path("evidence/oqmd")


def reduced_key(z):
    counts = Counter(map(int, z))
    divisor = 0
    for value in counts.values():
        divisor = gcd(divisor, value)
    return tuple((element, count // divisor) for element, count in sorted(counts.items()))


def direct_descriptor(row, ptr, z, frac, cell, species, embed):
    """Recompute the two radial sums by explicit image enumeration."""
    lo, hi = int(ptr[row]), int(ptr[row + 1])
    atomic = np.asarray(z[lo:hi], dtype=np.int16)
    lattice = np.asarray(cell[row], dtype=np.float64)
    positions = np.asarray(frac[lo:hi], dtype=np.float64) @ lattice
    inverse = np.linalg.inv(lattice)
    positions = (positions @ inverse % 1.0) @ lattice
    limits = np.ceil(CUTOFF * np.linalg.norm(inverse, axis=0)).astype(int)
    sums = np.zeros((len(atomic), len(species), 2), dtype=np.float64)
    lookup = np.searchsorted(species, atomic)
    for image in np.stack(np.meshgrid(*(np.arange(-bound, bound + 1) for bound in limits), indexing="ij"), axis=-1).reshape(-1, 3):
        shift = image @ lattice
        displacement = positions[None, :, :] + shift[None, None, :] - positions[:, None, :]
        distance = np.linalg.norm(displacement, axis=2)
        source, target = np.nonzero((distance > 1e-6) & (distance <= CUTOFF))
        weight1 = np.exp(-0.5 * ((distance[source, target] - 1.9) / 0.46) ** 2)
        weight1 *= np.minimum(1.0, (CUTOFF - distance[source, target]) * 2.0) / 3.0
        weight2 = np.exp(-0.5 * ((distance[source, target] - 3.0) / 0.46) ** 2)
        weight2 *= np.minimum(1.0, (CUTOFF - distance[source, target]) * 2.0) / 3.0
        np.add.at(sums[:, :, 0], (source, lookup[target]), weight1)
        np.add.at(sums[:, :, 1], (source, lookup[target]), weight2)
    return atomic, np.concatenate((sums[:, :, 0] @ embed, sums[:, :, 1] @ embed), axis=1)


def main():
    started = time.monotonic()
    ptr = np.load(CACHE / "ptr.npy", mmap_mode="r")
    z = np.load(CACHE / "z.npy", mmap_mode="r")
    frac = np.load(CACHE / "frac.npy", mmap_mode="r")
    cell = np.load(CACHE / "cell.npy", mmap_mode="r")
    has_h = np.load(CACHE / "has_h.npy", mmap_mode="r")
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    hfree = np.flatnonzero(~has_h)
    keys = [reduced_key(z[int(ptr[row]):int(ptr[row + 1])]) for row in hfree]
    multiplicity = Counter(keys)
    train_pool = np.asarray([int(row) for row, key in zip(hfree, keys) if len(key) < 5], dtype=np.int64)
    test_rows = np.asarray([int(row) for row, key in zip(hfree, keys) if len(key) >= 5 and multiplicity[key] > 1], dtype=np.int64)
    permutation = np.random.default_rng(SEED).permutation(train_pool)
    species = np.unique(z)
    species = species[species != 1]
    generator = np.random.default_rng(5963)
    embed = generator.normal(size=(len(species), 7))
    embed /= np.linalg.norm(embed, axis=1, keepdims=True)

    rng = np.random.default_rng(19101231)
    chosen = np.unique(np.concatenate((
        test_rows[:16], test_rows[-16:], rng.choice(test_rows, 32, replace=False),
    )))
    descriptor_max = 0.0
    descriptor_rows = []
    for row in chosen:
        _, expected = site_descriptors(int(row), ptr, z, frac, cell, species, embed)
        _, actual = direct_descriptor(int(row), ptr, z, frac, cell, species, embed)
        delta = float(np.max(np.abs(expected - actual)))
        descriptor_max = max(descriptor_max, delta)
        descriptor_rows.append({"row": int(row), "id": int(ids[row]), "max_abs_descriptor_delta": delta})

    # Build the production nearest trees independently in this checker, then
    # query them with the explicitly enumerated descriptors above.
    trees_by_size = {}
    for size in SIZES:
        central_parts = []
        descriptor_parts = []
        for row in permutation[:size]:
            central, descriptor = site_descriptors(int(row), ptr, z, frac, cell, species, embed)
            central_parts.append(central)
            descriptor_parts.append(descriptor)
        central = np.concatenate(central_parts)
        descriptor = np.concatenate(descriptor_parts)
        trees_by_size[size] = {
            int(element): cKDTree(descriptor[central == element])
            for element in species if np.any(central == element)
        }

    coverage = {}
    with (OUT / "coverage-full.csv").open() as handle:
        for record in csv.DictReader(handle):
            coverage[int(record["row"])] = record
    count_mismatches = []
    for row in chosen:
        central, descriptor = direct_descriptor(int(row), ptr, z, frac, cell, species, embed)
        for size in SIZES:
            distances = np.full(len(central), np.inf)
            for element in np.unique(central):
                mask = central == element
                distances[mask] = trees_by_size[size][int(element)].query(descriptor[mask], workers=1)[0]
            poor = int(np.count_nonzero(distances > float(json.loads((OUT / "coverage-full.json").read_text())["threshold"])))
            expected = int(coverage[int(row)][f"poor{size}"])
            if poor != expected:
                count_mismatches.append({"row": int(row), "size": size, "expected": expected, "actual": poor})

    result = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "rows_checked": len(chosen),
        "descriptor_max_abs_delta": descriptor_max,
        "coverage_count_mismatches": count_mismatches,
        "elapsed_seconds": time.monotonic() - started,
        "note": "Descriptors were independently recomputed by explicit periodic-image enumeration. Nearest trees are rebuilt in this checker and queried with those descriptors.",
    }
    (OUT / "geometry-check.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    if descriptor_max > 1e-10 or count_mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
