"""Fit a locked, structure-aware ridge readout on the OQMD21 H-free panel.

The model is an independent cross-database diagnostic.  Training uses only the
at-most-four-element prefixes from the prepared OQMD arrays.  Test rows are
the repeated reduced formulas with five or more elements.  A composition ridge
uses element fractions.  A structure ridge appends the mean and within-crystal
standard deviation of the same two-channel local descriptors used for coverage.
Both use a fixed alpha, centered features and an unpenalized intercept.  No test
label is read until both fits and the predictions are frozen.
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
from math import gcd
from pathlib import Path
import csv
import hashlib
import json
import time

import numpy as np

from oqmd_coverage import CACHE, OUT, SEED, SIZES, DEV_SIZE, site_descriptors


ALPHA = 1.0
TAU = 0.10


def reduced_key(z):
    counts = Counter(map(int, z))
    divisor = 0
    for value in counts.values():
        divisor = gcd(divisor, value)
    return tuple((element, count // divisor) for element, count in sorted(counts.items()))


def key_text(key):
    return "Z" + "_".join(f"{z}x{n}" for z, n in key)


def composition_and_geometry(row, ptr, z, frac, cell, species, embed):
    lo, hi = int(ptr[row]), int(ptr[row + 1])
    atomic, local = site_descriptors(row, ptr, z, frac, cell, species, embed)
    fractions = np.bincount(np.searchsorted(species, atomic), minlength=len(species)).astype(np.float64)
    fractions /= len(atomic)
    geometry = np.concatenate((local.mean(axis=0), local.std(axis=0)))
    return fractions, geometry


def fit_ridge(x, y, alpha=ALPHA):
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-12] = 1.0
    centered = (x - mean) / scale
    target_mean = float(y.mean())
    gram = centered.T @ centered
    gram.flat[:: len(gram) + 1] += alpha
    coef = np.linalg.solve(gram, centered.T @ (y - target_mean))
    return mean, scale, target_mean, coef


def predict(x, fit):
    mean, scale, target_mean, coef = fit
    return ((x - mean) / scale) @ coef + target_mean


def pair_records(rows, y, pred20, pred55, comp20, comp55, p20, p55, sites):
    groups = defaultdict(list)
    for i, key in enumerate(rows["formula"]):
        groups[key].append(i)
    pairs = []
    formula_summaries = []
    for key in sorted(groups):
        members = groups[key]
        for size, poor, pred, comp in ((20000, p20, pred20, comp20), (55000, p55, pred55, comp55)):
            low = [i for i in members if 2 * poor[i] < sites[i]]
            high = [i for i in members if 2 * poor[i] >= sites[i]]
            if not low or not high:
                continue
            losses = []
            comp_losses = []
            certs = []
            for i in low:
                for j in high:
                    reference_gap = float(y[j] - y[i])
                    graph_gap = float(pred[j] - pred[i])
                    composition_gap = float(comp[j] - comp[i])
                    graph_loss = abs(graph_gap - reference_gap)
                    comp_loss = abs(composition_gap - reference_gap)
                    losses.append(graph_loss)
                    comp_losses.append(comp_loss)
                    pairs.append({
                        "size": size,
                        "formula": key,
                        "low_index": i,
                        "high_index": j,
                        "reference_gap": reference_gap,
                        "graph_gap": graph_gap,
                        "composition_gap": composition_gap,
                        "graph_loss": graph_loss,
                        "composition_loss": comp_loss,
                    })
                    certs.append((i, j, reference_gap, graph_loss, comp_loss))
            formula_summaries.append({
                "size": size,
                "formula": key,
                "low_rows": len(low),
                "high_rows": len(high),
                "pairs": len(losses),
                "graph_gap_mae": float(np.mean(losses)),
                "composition_gap_mae": float(np.mean(comp_losses)),
                "zero_gap_mae": float(np.mean([abs(p[2]) for p in certs])),
                "graph_success_pairs": int(sum(abs(pred[i] - y[i]) < TAU and abs(pred[j] - y[j]) < TAU for i, j, *_ in certs)),
                "composition_success_pairs": int(sum(abs(comp[i] - y[i]) < TAU and abs(comp[j] - y[j]) < TAU for i, j, *_ in certs)),
            })
    return pairs, formula_summaries


def write_csv(path, fieldnames, records):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    ids = np.load(CACHE / "ids.npy", mmap_mode="r")
    ptr = np.load(CACHE / "ptr.npy", mmap_mode="r")
    z = np.load(CACHE / "z.npy", mmap_mode="r")
    frac = np.load(CACHE / "frac.npy", mmap_mode="r")
    cell = np.load(CACHE / "cell.npy", mmap_mode="r")
    has_h = np.load(CACHE / "has_h.npy", mmap_mode="r")
    # Mapping the source target file does not read values.  Training and
    # development labels are indexed for fitting and calibration below.  Test
    # labels are deliberately indexed only after the no-label prediction lock.
    source_y = np.load(CACHE / "source_y.npy", mmap_mode="r")
    hfree = np.flatnonzero(~has_h)
    keys_all = [reduced_key(z[int(ptr[row]):int(ptr[row + 1])]) for row in hfree]
    multiplicity = Counter(keys_all)
    train_pool = np.asarray([int(row) for row, key in zip(hfree, keys_all) if len(key) < 5], dtype=np.int64)
    test_rows = np.asarray([int(row) for row, key in zip(hfree, keys_all) if len(key) >= 5 and multiplicity[key] > 1], dtype=np.int64)
    rng = np.random.default_rng(SEED)
    permutation = rng.permutation(train_pool)
    prefixes = {size: permutation[:size] for size in SIZES}
    dev_rows = permutation[SIZES[-1]:SIZES[-1] + DEV_SIZE]
    species = np.unique(z)
    species = species[species != 1]
    generator = np.random.default_rng(5963)
    embed = generator.normal(size=(len(species), 7))
    embed /= np.linalg.norm(embed, axis=1, keepdims=True)

    # Freeze test row order from the geometry lock and verify its IDs and formulas.
    coverage_path = OUT / "coverage-full.csv"
    coverage = []
    with coverage_path.open() as handle:
        for record in csv.DictReader(handle):
            row = int(record["row"])
            key = reduced_key(z[int(ptr[row]):int(ptr[row + 1])])
            if int(record["id"]) != int(ids[row]) or record["formula_key"] != key_text(key):
                raise ValueError(f"coverage lock mismatch at row {row}")
            coverage.append(record)
    locked_test_rows = np.asarray([int(record["row"]) for record in coverage], dtype=np.int64)
    if not np.array_equal(locked_test_rows, test_rows):
        raise ValueError("coverage test order mismatch")
    p20 = np.asarray([int(record["poor20000"]) for record in coverage], dtype=np.int64)
    p55 = np.asarray([int(record["poor55000"]) for record in coverage], dtype=np.int64)
    sites = np.asarray([int(record["sites"]) for record in coverage], dtype=np.int64)
    formulas = [reduced_key(z[int(ptr[row]):int(ptr[row + 1])]) for row in locked_test_rows]

    train_features = {}
    for size in SIZES:
        rows = prefixes[size]
        comp = np.empty((len(rows), len(species)), dtype=np.float64)
        geo = np.empty((len(rows), 28), dtype=np.float64)
        for i, row in enumerate(rows):
            comp[i], geo[i] = composition_and_geometry(int(row), ptr, z, frac, cell, species, embed)
            if (i + 1) % 5000 == 0:
                print(f"features train{size} {i + 1}/{len(rows)} elapsed {time.monotonic() - started:.1f}s", flush=True)
        train_features[size] = (comp, geo)

    test_comp = np.empty((len(locked_test_rows), len(species)), dtype=np.float64)
    test_geo = np.empty((len(locked_test_rows), 28), dtype=np.float64)
    for i, row in enumerate(locked_test_rows):
        test_comp[i], test_geo[i] = composition_and_geometry(int(row), ptr, z, frac, cell, species, embed)
        if (i + 1) % 1000 == 0:
            print(f"features test {i + 1}/{len(locked_test_rows)} elapsed {time.monotonic() - started:.1f}s", flush=True)

    predictions = {}
    development = {}
    for size in SIZES:
        comp_train, geo_train = train_features[size]
        y_train = np.asarray(source_y[prefixes[size]], dtype=np.float64)
        if not np.isfinite(y_train).all():
            raise ValueError("non-finite training target")
        comp_fit = fit_ridge(comp_train, y_train)
        full_train = np.concatenate((comp_train, geo_train), axis=1)
        full_test = np.concatenate((test_comp, test_geo), axis=1)
        full_fit = fit_ridge(full_train, y_train)
        comp_pred = predict(test_comp, comp_fit)
        struct_pred = predict(full_test, full_fit)
        dev_comp = np.empty((len(dev_rows), len(species)), dtype=np.float64)
        dev_geo = np.empty((len(dev_rows), 28), dtype=np.float64)
        for i, row in enumerate(dev_rows):
            dev_comp[i], dev_geo[i] = composition_and_geometry(int(row), ptr, z, frac, cell, species, embed)
        dev_y = np.asarray(source_y[dev_rows], dtype=np.float64)
        development[size] = {
            "composition_mae": float(np.mean(np.abs(predict(dev_comp, comp_fit) - dev_y))),
            "structure_mae": float(np.mean(np.abs(predict(np.concatenate((dev_comp, dev_geo), axis=1), full_fit) - dev_y))),
            "composition_p90_error": float(np.quantile(np.abs(predict(dev_comp, comp_fit) - dev_y), .90)),
            "structure_p90_error": float(np.quantile(np.abs(predict(np.concatenate((dev_comp, dev_geo), axis=1), full_fit) - dev_y), .90)),
        }
        predictions[size] = (comp_pred, struct_pred)
        print(f"fit {size} development {development[size]} elapsed {time.monotonic() - started:.1f}s", flush=True)

    comp20, struct20 = predictions[20000]
    comp55, struct55 = predictions[55000]

    # This file is written before indexing any test target.  It is the portable
    # prediction lock for the ridge comparison and contains geometry, IDs,
    # coverage counts and forecasts only.
    prediction_records = []
    for i, (record, key) in enumerate(zip(coverage, formulas)):
        prediction_records.append({
            "row": record["row"],
            "id": record["id"],
            "formula": key_text(key),
            "n_elements": len(key),
            "sites": int(sites[i]),
            "poor20000": int(p20[i]),
            "poor55000": int(p55[i]),
            "composition20000": float(comp20[i]),
            "structure20000": float(struct20[i]),
            "composition55000": float(comp55[i]),
            "structure55000": float(struct55[i]),
        })
    prediction_path = OUT / "ridge-predictions-unlabeled.csv"
    write_csv(prediction_path, list(prediction_records[0]), prediction_records)
    prediction_lock_time = datetime.now(timezone.utc).isoformat()
    prediction_hash = hashlib.sha256(prediction_path.read_bytes()).hexdigest()
    prediction_lock_path = OUT / "ridge-prediction-lock.json"
    prediction_lock_path.write_text(json.dumps({
        "timestamp_utc": prediction_lock_time,
        "csv": str(prediction_path),
        "csv_sha256": prediction_hash,
        "rows": len(prediction_records),
        "contains_test_targets": False,
        "test_target_indexed_before_lock": False,
    }, indent=2, sort_keys=True) + "\n")
    print(f"wrote unlabeled prediction lock {prediction_path} sha256 {prediction_hash}", flush=True)

    # Test targets are first indexed after the prediction lock is durable.
    test_target_read_time = datetime.now(timezone.utc).isoformat()
    y_test = np.asarray(source_y[locked_test_rows], dtype=np.float64)
    if not np.isfinite(y_test).all():
        raise ValueError("non-finite H-free test target")
    row_records = []
    for i, (record, key) in enumerate(zip(coverage, formulas)):
        row_records.append({
            "row": record["row"],
            "id": record["id"],
            "formula": key_text(key),
            "n_elements": len(key),
            "sites": int(sites[i]),
            "poor20000": int(p20[i]),
            "poor55000": int(p55[i]),
            "p20000": float(p20[i] / sites[i]),
            "p55000": float(p55[i] / sites[i]),
            "y": float(y_test[i]),
            "composition20000": float(comp20[i]),
            "structure20000": float(struct20[i]),
            "composition55000": float(comp55[i]),
            "structure55000": float(struct55[i]),
            "composition_error20000": float(abs(comp20[i] - y_test[i])),
            "structure_error20000": float(abs(struct20[i] - y_test[i])),
            "composition_error55000": float(abs(comp55[i] - y_test[i])),
            "structure_error55000": float(abs(struct55[i] - y_test[i])),
            "disagreement20000": float(abs(struct20[i] - comp20[i])),
            "disagreement55000": float(abs(struct55[i] - comp55[i])),
        })
    row_fields = list(row_records[0])
    row_path = OUT / "ridge-rows.csv"
    write_csv(row_path, row_fields, row_records)

    row_index = {"row": [r["row"] for r in row_records], "formula": formulas}
    pairs, formula_summaries = pair_records(
        row_index, y_test, struct20, struct55, comp20, comp55, p20, p55, sites
    )
    pair_fields = [
        "size", "formula", "low_index", "high_index", "reference_gap",
        "graph_gap", "composition_gap", "graph_loss", "composition_loss",
    ]
    pair_out = []
    for item in pairs:
        item = dict(item)
        item["formula"] = key_text(item["formula"])
        pair_out.append(item)
    pair_path = OUT / "ridge-pairs.csv"
    write_csv(pair_path, pair_fields, pair_out)
    summary_path = OUT / "ridge-formula-summary.csv"
    summary_fields = [
        "size", "formula", "low_rows", "high_rows", "pairs",
        "graph_gap_mae", "composition_gap_mae", "zero_gap_mae",
        "graph_success_pairs", "composition_success_pairs",
    ]
    summary_out = []
    for item in formula_summaries:
        item = dict(item)
        item["formula"] = key_text(item["formula"])
        summary_out.append(item)
    write_csv(summary_path, summary_fields, summary_out)

    # Explicit all-size certificates use a fixed 0.10 tolerance and the
    # structure ridge only.  Every pair is retained, including empty intervals.
    groups = defaultdict(list)
    for i, key in enumerate(formulas):
        groups[key].append(i)
    certificates = []
    for key in sorted(groups):
        members = groups[key]
        low = [i for i in members if 2 * p20[i] < sites[i] and 2 * p55[i] < sites[i]]
        high = [i for i in members if 2 * p20[i] >= sites[i] and 2 * p55[i] >= sites[i]]
        for i in low:
            for j in high:
                gap = abs(float(y_test[j] - y_test[i]))
                worst = max(abs(struct20[i] - y_test[i]), abs(struct20[j] - y_test[j]), abs(struct55[i] - y_test[i]), abs(struct55[j] - y_test[j]))
                certificates.append({
                    "formula": key_text(key),
                    "low_index": i,
                    "high_index": j,
                    "low_id": int(ids[locked_test_rows[i]]),
                    "high_id": int(ids[locked_test_rows[j]]),
                    "elements": len(key),
                    "gap": gap,
                    "half_gap": gap / 2.0,
                    "worst_structure_error": worst,
                    "nonempty_interval": bool(worst < gap / 2.0),
                    "strict_tau_010_both_sizes": bool(worst < TAU),
                })
    cert_path = OUT / "ridge-certificates.csv"
    write_csv(cert_path, list(certificates[0]) if certificates else ["formula"], certificates)
    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cache": str(CACHE),
        "manifest": json.loads((CACHE / "manifest.json").read_text()),
        "seed": SEED,
        "alpha": ALPHA,
        "tau": TAU,
        "species_order": "ascending atomic number from the OQMD z.npy source alphabet; MP/JARVIS scripts order symbols lexicographically",
        "prediction_lock_timestamp_utc": prediction_lock_time,
        "test_target_read_timestamp_utc": test_target_read_time,
        "feature_definition": "composition fractions; structure appends mean and population standard deviation of 14 local radial descriptors",
        "train_pool_rows": int(len(train_pool)),
        "test_rows": int(len(test_rows)),
        "test_formulas": int(len(set(formulas))),
        "development": development,
        "fixed_support": {
            str(size): {
                "formulas": int(sum(1 for item in formula_summaries if item["size"] == size)),
                "pairs": int(sum(item["pairs"] for item in formula_summaries if item["size"] == size)),
            } for size in SIZES
        },
        "persistent_poor_rows": int(np.count_nonzero((2 * p20 >= sites) & (2 * p55 >= sites))),
        "persistent_poor_structure_success_both_sizes": int(np.count_nonzero((2 * p20 >= sites) & (2 * p55 >= sites) & (np.abs(struct20 - y_test) < TAU) & (np.abs(struct55 - y_test) < TAU))),
        "certificates": {
            "pairs": len(certificates),
            "nonempty_intervals": int(sum(c["nonempty_interval"] for c in certificates)),
            "strict_tau_010_both_sizes": int(sum(c["strict_tau_010_both_sizes"] for c in certificates)),
        },
        "file_sha256": {
            "coverage": hashlib.sha256(coverage_path.read_bytes()).hexdigest(),
            "unlabeled_predictions": hashlib.sha256(prediction_path.read_bytes()).hexdigest(),
            "prediction_lock": hashlib.sha256(prediction_lock_path.read_bytes()).hexdigest(),
            "rows": hashlib.sha256(row_path.read_bytes()).hexdigest(),
            "pairs": hashlib.sha256(pair_path.read_bytes()).hexdigest(),
            "formula_summary": hashlib.sha256(summary_path.read_bytes()).hexdigest(),
            "certificates": hashlib.sha256(cert_path.read_bytes()).hexdigest(),
        },
    }
    (OUT / "ridge-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"elapsed {time.monotonic() - started:.1f}s")


if __name__ == "__main__":
    main()
