"""Audit OQMD21 formula support without opening the forbidden source CSV.

This stage uses only the prepared OQMD arrays in ../PC-6824/local/oqmd.  It
derives reduced formulas from atomic-number arrays, applies the PC-1910
at-most-four-element training / repeated-five-plus-element test rule, and
records support counts before any geometric descriptor or model is built.
Target values are used only to verify that the cached H-free mask agrees with
finite ``source_y`` entries.  No target value is printed.
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import gcd
from pathlib import Path
import csv
import hashlib
import json

import numpy as np


CACHE = Path("../PC-6824/local/oqmd")
OUT = Path("evidence/oqmd")
SEED = 93254
TRAIN_SIZES = (20_000, 55_000)
DEV_SIZE = 2_500


def reduced_key(z):
    counts = Counter(map(int, z))
    divisor = 0
    for value in counts.values():
        divisor = gcd(divisor, value)
    return tuple((element, count // divisor) for element, count in sorted(counts.items()))


def key_text(key):
    return "Z" + "_".join(f"{z}x{n}" for z, n in key)


def digest_ints(values):
    return hashlib.sha256(np.asarray(values, dtype="<i8").tobytes()).hexdigest()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    ptr = np.load(CACHE / "ptr.npy", mmap_mode="r")
    z = np.load(CACHE / "z.npy", mmap_mode="r")
    has_h = np.load(CACHE / "has_h.npy", mmap_mode="r")
    source_y = np.load(CACHE / "source_y.npy", mmap_mode="r")
    if len(ptr) != len(ids) + 1 or ptr[-1] != len(z):
        raise ValueError("OQMD pointer shape mismatch")
    finite = np.isfinite(source_y)
    if not np.array_equal(finite, ~has_h):
        raise ValueError("cached target finiteness and H mask disagree")
    if len(set(map(int, ids))) != len(ids):
        raise ValueError("duplicate OQMD IDs")

    keys = []
    sites = np.empty(len(ids), dtype=np.int32)
    for row in range(len(ids)):
        lo, hi = int(ptr[row]), int(ptr[row + 1])
        keys.append(reduced_key(z[lo:hi]))
        sites[row] = hi - lo
    hfree = np.flatnonzero(finite)
    if not np.array_equal(hfree, np.flatnonzero(~has_h)):
        raise ValueError("H-free index mismatch")
    counts = Counter(keys[i] for i in hfree)
    train_pool = np.asarray([i for i in hfree if len(keys[i]) < 5], dtype=np.int64)
    test_rows = np.asarray([i for i in hfree if len(keys[i]) >= 5 and counts[keys[i]] > 1], dtype=np.int64)
    if len(train_pool) < max(TRAIN_SIZES) + DEV_SIZE:
        raise ValueError("insufficient at-most-four-element training pool")
    rng = np.random.default_rng(SEED)
    permutation = rng.permutation(train_pool)
    prefixes = {}
    for size in TRAIN_SIZES:
        prefixes[size] = permutation[:size]
    test_formulas = {keys[i] for i in test_rows}
    rows_by_formula = defaultdict(list)
    for i in test_rows:
        rows_by_formula[keys[i]].append(int(i))

    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cache": str(CACHE),
        "cache_manifest": json.loads((CACHE / "manifest.json").read_text()),
        "rows_total": int(len(ids)),
        "rows_h_free": int(len(hfree)),
        "rows_h": int(np.count_nonzero(has_h)),
        "finite_source_y": int(np.count_nonzero(finite)),
        "ids_sha256": hashlib.sha256(np.asarray(ids, dtype="<i8").tobytes()).hexdigest(),
        "hfree_index_sha256": digest_ints(hfree),
        "train_pool_rows": int(len(train_pool)),
        "test_rows_5plus_repeated": int(len(test_rows)),
        "test_formulas_5plus_repeated": int(len(test_formulas)),
        "formula_count_distribution_5plus": dict(sorted(Counter(len(k) for k in test_formulas).items())),
        "train_sizes": list(TRAIN_SIZES),
        "dev_size": DEV_SIZE,
        "seed": SEED,
        "prefix_formula_overlap_with_test": {},
    }
    for size, prefix in prefixes.items():
        summary["prefix_formula_overlap_with_test"][str(size)] = int(
            len({keys[i] for i in prefix} & test_formulas)
        )

    formula_path = OUT / "formula-support.csv"
    with formula_path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["formula_key", "n_elements", "test_rows", "min_sites", "max_sites", "row_ids"])
        for key in sorted(test_formulas):
            rows = rows_by_formula[key]
            writer.writerow([key_text(key), len(key), len(rows), min(sites[rows]), max(sites[rows]), ";".join(map(str, ids[rows]))])
    (OUT / "support-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print("formula-support.csv", formula_path)


if __name__ == "__main__":
    main()
