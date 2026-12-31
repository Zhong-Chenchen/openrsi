#!/usr/bin/env python3
"""Recount nested April taxi samples and fit them on one common OD support."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from independent_audit import fit_conditional, make_distance_grid


YEARS = (2023, 2024, 2025)
SAMPLES = ("filtered", "filtered_plus_flex", "all_zone_trips")
REFERENCE_FILES = {
    "filtered": "results/od_gamma_april.json",
    "filtered_plus_flex": "results/od_gamma_filtered_plus_flex.json",
    "all_zone_trips": "results/od_gamma_all_zone_trips.json",
}


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def count_year(path: Path, year: int, ids: np.ndarray, eligible: np.ndarray):
    """Count each row once per nested sample while retaining pickup day."""
    parquet = pq.ParquetFile(path)
    rows = parquet.metadata.num_rows
    if rows >= np.iinfo(np.uint32).max:
        raise ValueError("uint32 daily counts could overflow for this file")
    size = len(ids)
    daily = np.zeros((len(SAMPLES), 30, size, size), dtype=np.uint32)
    columns = ["tpep_pickup_datetime", "passenger_count", "RatecodeID",
               "PULocationID", "DOLocationID", "payment_type"]
    month_start = pd.Timestamp(year=year, month=4, day=1)
    month_end = pd.Timestamp(year=year, month=5, day=1)
    raw_seen = 0
    for batch in parquet.iter_batches(batch_size=262144, columns=columns, use_threads=False):
        frame = batch.to_pandas(use_threads=False)
        raw_seen += len(frame)
        times = pd.to_datetime(frame["tpep_pickup_datetime"], errors="coerce")
        base = (times.ge(month_start) & times.lt(month_end)
                & frame["PULocationID"].isin(ids) & frame["DOLocationID"].isin(ids))
        positions = np.flatnonzero(base.to_numpy())
        origins = np.searchsorted(ids, frame.iloc[positions]["PULocationID"].to_numpy(dtype=int))
        destinations = np.searchsorted(ids, frame.iloc[positions]["DOLocationID"].to_numpy(dtype=int))
        in_range = eligible[origins, destinations]
        positions = positions[in_range]
        origins = origins[in_range]
        destinations = destinations[in_range]
        selected = frame.iloc[positions]
        days = times.iloc[positions].dt.day.to_numpy(dtype=int)
        regular = (selected["passenger_count"].between(1, 4, inclusive="both")
                   & selected["RatecodeID"].eq(1) & selected["payment_type"].isin([1, 2]))
        flex = (selected["passenger_count"].isna() & selected["RatecodeID"].isna()
                & selected["payment_type"].eq(0))
        regular = regular.fillna(False).to_numpy(dtype=bool)
        flex = flex.fillna(False).to_numpy(dtype=bool)
        if np.any(regular & flex):
            raise ValueError(f"overlapping strict and added Flex Fare rows in {year}")
        expanded = regular | flex
        all_zone = np.ones(len(selected), dtype=bool)
        index = ((days - 1) * size + origins) * size + destinations
        for sample_index, mask in enumerate((regular, expanded, all_zone)):
            np.add.at(daily[sample_index].ravel(), index[mask], 1)
    if raw_seen != rows:
        raise ValueError(f"Parquet metadata and observed row counts differ in {year}")
    if np.any(daily[0] > daily[1]) or np.any(daily[1] > daily[2]):
        raise ValueError(f"sample nesting failed for daily OD cells in {year}")
    return daily, rows


def common_margin_support(monthly: np.ndarray, eligible: np.ndarray):
    """Keep fixed geometric cells whose margins are positive in every sample."""
    size = eligible.shape[0]
    original = np.empty(monthly.shape, dtype=bool)
    for year_index in range(monthly.shape[0]):
        for sample_index in range(monthly.shape[1]):
            matrix = monthly[year_index, sample_index]
            original[year_index, sample_index] = (
                eligible & (matrix.sum(axis=1)[:, None] > 0)
                & (matrix.sum(axis=0)[None, :] > 0)
            )
    common = np.logical_and.reduce(original.reshape(-1, size, size), axis=0)
    pruning_rounds = 0
    while True:
        restricted = np.where(common[None, None, :, :], monthly, 0)
        active_origins = np.all(restricted.sum(axis=3) > 0, axis=(0, 1))
        active_destinations = np.all(restricted.sum(axis=2) > 0, axis=(0, 1))
        updated = common & active_origins[:, None] & active_destinations[None, :]
        if np.array_equal(updated, common):
            break
        common = updated
        pruning_rounds += 1
    if not common.any():
        raise ValueError("nine-way common support is empty")
    return original, common, pruning_rounds


def write_output(path: Path, output: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(output, indent=2) + "\n")
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, default=Path(".cache"))
    parser.add_argument("--zones", type=Path, default=Path("data/geo/taxi_zones/taxi_zones.shp"))
    parser.add_argument("--daily-cache", type=Path,
                        default=Path(".cache/selection_common_support/daily_counts.npz"))
    parser.add_argument("--out", type=Path, default=Path("results/selection_common_support.json"))
    args = parser.parse_args()

    ids, log_distance, eligible = make_distance_grid(args.zones)
    input_paths = [args.raw_dir / f"yellow_tripdata_{year}-04.parquet" for year in YEARS]
    zone_files = [args.zones.with_suffix(suffix) for suffix in (".shp", ".shx", ".dbf", ".prj")]
    provenance = {
        "schema_version": 1,
        "years": list(YEARS),
        "month": 4,
        "samples": list(SAMPLES),
        "input_sha256": {str(path): sha256(path) for path in input_paths + zone_files},
    }
    reference = {}
    for sample, name in REFERENCE_FILES.items():
        data = json.loads(Path(name).read_text())
        reference[sample] = {row["year"]: row for row in data["records"]
                             if row["year"] in YEARS and row.get("month") == 4}
        if set(reference[sample]) != set(YEARS):
            raise ValueError(f"missing reference years for {sample}")

    if args.daily_cache.exists():
        with np.load(args.daily_cache, allow_pickle=False) as cached:
            if json.loads(str(cached["provenance"].item())) != provenance:
                raise ValueError("existing daily cache input hashes or definitions differ")
            if not np.array_equal(cached["ids"], ids):
                raise ValueError("existing daily cache zone IDs differ")
            daily = cached["daily"]
            raw_rows = cached["raw_rows"].tolist()
        print(json.dumps({"event": "cache_loaded", "path": str(args.daily_cache),
                          "timestamp_utc": timestamp()}), flush=True)
    else:
        daily_years = []
        raw_rows = []
        for year, path in zip(YEARS, input_paths):
            counts, rows = count_year(path, year, ids, eligible)
            daily_years.append(counts)
            raw_rows.append(rows)
            print(json.dumps({"event": "counted", "year": year, "raw_rows": rows,
                              "sample_trips": counts.sum(axis=(1, 2, 3)).tolist(),
                              "timestamp_utc": timestamp()}), flush=True)
        daily = np.stack(daily_years)
        del daily_years
        args.daily_cache.parent.mkdir(parents=True, exist_ok=True)
        temporary_cache = args.daily_cache.with_name(
            f"{args.daily_cache.stem}.{os.getpid()}.partial.npz"
        )
        np.savez_compressed(temporary_cache, daily=daily, ids=ids, raw_rows=raw_rows,
                            provenance=json.dumps(provenance, sort_keys=True))
        temporary_cache.replace(args.daily_cache)
        print(json.dumps({"event": "cache_saved", "path": str(args.daily_cache),
                          "timestamp_utc": timestamp()}), flush=True)

    if daily.shape != (len(YEARS), len(SAMPLES), 30, len(ids), len(ids)):
        raise ValueError("daily cache has an unexpected shape")
    if np.any(daily[:, 0] > daily[:, 1]) or np.any(daily[:, 1] > daily[:, 2]):
        raise ValueError("sample nesting does not hold")
    monthly = daily.sum(axis=2, dtype=np.int64)
    original, common, pruning_rounds = common_margin_support(monthly, eligible)
    frequency = np.bincount((monthly[:, :, common] > 0).sum(axis=(0, 1)),
                            minlength=len(YEARS) * len(SAMPLES) + 1)
    output = {
        "status": "fitting",
        "created_utc": timestamp(),
        "provenance": provenance,
        "sample_definitions": {
            "filtered": "passenger_count 1..4, RatecodeID 1, payment_type 1 or 2",
            "filtered_plus_flex": "filtered plus passenger_count null, RatecodeID null and payment_type 0",
            "all_zone_trips": "all records satisfying the common date, zone and distance conditions",
        },
        "method": "independently streamed daily OD counts and origin-conditioned multinomial Newton fits",
        "implementation_sha256": {
            "src/selection_common_support.py": sha256(Path(__file__)),
            "src/independent_audit.py": sha256(Path("src/independent_audit.py")),
        },
        "date_and_geometry": "April pickup timestamps; LocationIDs 2..263 excluding 132 and 138; EPSG:2263 centroids; directed 1..10 survey miles inclusive",
        "daily_cache": str(args.daily_cache),
        "daily_cache_sha256": sha256(args.daily_cache),
        "raw_rows_by_year": dict(zip(map(str, YEARS), raw_rows)),
        "sample_nesting_per_daily_OD_cell": True,
        "geometry_cell_count": int(eligible.sum()),
        "common_support": {
            "definition": "intersection of positive origin and destination margins across all nine year-samples, iterated after restriction; all geometrically eligible cells including observed zero counts",
            "n_origins": int(common.any(axis=1).sum()),
            "n_destinations": int(common.any(axis=0).sum()),
            "n_cells": int(common.sum()),
            "origin_location_ids": ids[common.any(axis=1)].tolist(),
            "destination_location_ids": ids[common.any(axis=0)].tolist(),
            "pruning_rounds": pruning_rounds,
            "positive_year_sample_count_histogram": {str(i): int(n) for i, n in enumerate(frequency)},
        },
        "records": [],
        "failures": [],
    }
    write_output(args.out, output)
    for year_index, year in enumerate(YEARS):
        for sample_index, sample in enumerate(SAMPLES):
            matrix = monthly[year_index, sample_index]
            counts_by_day = daily[year_index, sample_index].sum(axis=(1, 2), dtype=np.int64)
            common_by_day = daily[year_index, sample_index][:, common].sum(axis=1, dtype=np.int64)
            expected = reference[sample][year]
            record = {
                "year": year, "month": 4, "sample": sample,
                "selected_by_day": counts_by_day.tolist(),
                "common_support_by_day": common_by_day.tolist(),
                "observed_days": (np.flatnonzero(counts_by_day) + 1).tolist(),
                "common_support_observed_days": (np.flatnonzero(common_by_day) + 1).tolist(),
                "reference_gamma": expected["gamma_mle"],
                "reference_selected_trips": expected["n_trips_in_range"],
            }
            output["records"].append(record)
            try:
                record["original_support"] = fit_conditional(matrix, log_distance, original[year_index, sample_index])
                record["common_support"] = fit_conditional(matrix, log_distance, common)
                observed = record["original_support"]
                common_fit = record["common_support"]
                record["original_minus_reference_gamma"] = observed["gamma"] - expected["gamma_mle"]
                record["excluded_trips_by_common_support"] = observed["n_trips"] - common_fit["n_trips"]
                comparisons = {
                    "n_trips": "n_trips_in_range",
                    "n_origins": "n_active_origins",
                    "n_destinations": "n_active_destinations",
                    "n_cells": "n_od_cells_in_range",
                    "n_zero_cells": "n_zero_flow_cells_in_range",
                }
                record["reference_count_checks"] = {actual: observed[actual] == expected[old]
                                                    for actual, old in comparisons.items()}
                record["reference_days_match"] = len(record["observed_days"]) == expected["n_days"]
                if (not observed["converged"] or not common_fit["converged"]
                        or not all(record["reference_count_checks"].values())
                        or not record["reference_days_match"]
                        or abs(record["original_minus_reference_gamma"]) > 1e-7):
                    raise RuntimeError("fit, reference count, day or gamma check failed")
            except Exception as exc:
                record["error"] = f"{type(exc).__name__}: {exc}"
                output["failures"].append({"year": year, "sample": sample, "error": record["error"]})
                output["status"] = "failed"
                write_output(args.out, output)
                raise
            write_output(args.out, output)
            print(json.dumps({"event": "fit", "year": year, "sample": sample,
                              "original_gamma": observed["gamma"],
                              "common_gamma": common_fit["gamma"],
                              "trips": observed["n_trips"],
                              "trips_excluded": record["excluded_trips_by_common_support"],
                              "timestamp_utc": timestamp()}), flush=True)
    output["changes"] = {}
    for sample in SAMPLES:
        rows = {row["year"]: row for row in output["records"] if row["sample"] == sample}
        output["changes"][sample] = {}
        for model in ("original_support", "common_support"):
            gammas = {year: rows[year][model]["gamma"] for year in YEARS}
            output["changes"][sample][model] = {
                "2024_minus_2023": gammas[2024] - gammas[2023],
                "2025_minus_2024": gammas[2025] - gammas[2024],
                "2025_minus_2023": gammas[2025] - gammas[2023],
            }
    output["status"] = "complete"
    output["completed_utc"] = timestamp()
    write_output(args.out, output)
    print(json.dumps({"event": "complete", "changes": output["changes"],
                      "timestamp_utc": timestamp()}), flush=True)


if __name__ == "__main__":
    main()
