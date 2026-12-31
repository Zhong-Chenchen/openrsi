"""Stream untruncated, airport-excluded daily grids for a verified NYC TLC panel."""
from __future__ import annotations

import argparse
from calendar import monthrange
from datetime import datetime, timezone
import json
from pathlib import Path
import resource

import numpy as np
import pyarrow.parquet as pq

from od_gravity import distance_grid, zone_centroids
from validate_tlc_inputs import digest_file

ROOT = Path(".cache/tlc_panel")
GEOMETRY = Path("data/geo/taxi_zones/taxi_zones.shp")
MANIFEST = Path("results/tlc_input_manifest.json")
SAMPLES = ("filtered", "filtered_plus_flex", "all_zone_trips")
COLUMNS = ["tpep_pickup_datetime", "PULocationID", "DOLocationID",
           "passenger_count", "RatecodeID", "payment_type"]


def grid_path(year, month):
    return ROOT / f"{year}-{month:02d}.npz"


def count(path, ids, year, month):
    """One index-add for disjoint categories, then a cumulative sum over categories."""
    raw = pq.ParquetFile(path)
    if raw.metadata.num_rows >= 2**32:
        raise ValueError("A file could exceed uint32 cell capacity")
    n = len(ids)
    days = monthrange(year, month)[1]
    daily = np.zeros((3, days, n, n), dtype=np.uint32)
    start = np.datetime64(f"{year}-{month:02d}-01", "D")
    seen = 0
    for chunk in raw.iter_batches(columns=COLUMNS, batch_size=131072, use_threads=False):
        seen += chunk.num_rows
        time, pu, do, passenger, rate, payment = [
            chunk.column(chunk.schema.get_field_index(key)).to_numpy(zero_copy_only=False)
            for key in COLUMNS
        ]
        date = time.astype("datetime64[D]")
        keep = ((date >= start) & (date < start + days)
                & np.isin(pu, ids) & np.isin(do, ids))
        day = (date[keep] - start).astype(np.int64)
        i = np.searchsorted(ids, pu[keep])
        j = np.searchsorted(ids, do[keep])
        main = ((passenger >= 1) & (passenger <= 4) & (rate == 1)
                & ((payment == 1) | (payment == 2)))
        added = np.isnan(passenger) & np.isnan(rate) & (payment == 0)
        category = np.where(main[keep], 0, np.where(added[keep], 1, 2))
        np.add.at(daily, (category, day, i, j), 1)
    if seen != raw.metadata.num_rows:
        raise ValueError("Parquet row total mismatch")
    np.cumsum(daily, axis=0, dtype=np.uint32, out=daily)
    return daily, seen


def read_panel(year, month, ids):
    with np.load(grid_path(year, month), allow_pickle=False) as data:
        if not np.array_equal(data["ids"], ids) or tuple(data["samples"]) != SAMPLES:
            raise ValueError("Zone or sample mismatch")
        counts = data["daily"]
        if counts.shape != (len(SAMPLES), monthrange(year, month)[1], len(ids), len(ids)):
            raise ValueError("Daily array shape mismatch")
        if np.any(counts[:-1] > counts[1:]):
            raise ValueError("Daily samples are not nested")
        return counts


def run(year, month, ids, eligible, entry, references):
    path = Path(".cache") / f"yellow_tripdata_{year}-{month:02d}.parquet"
    if path.stat().st_size != entry["bytes"] or digest_file(path) != entry["sha256"]:
        raise ValueError(f"Unexpected input for {year}-{month:02d}")
    archive = grid_path(year, month)
    spec = json.dumps({"year": year, "month": month, "source": entry["sha256"],
                       "algorithm": "disjoint-arrow-v1"}, sort_keys=True)
    if archive.exists():
        with np.load(archive, allow_pickle=False) as data:
            if str(data["provenance"]) != spec:
                raise ValueError("Conflicting cached file, preserve for investigation")
    else:
        grid, seen = count(path, ids, year, month)
        if seen != entry["rows"]:
            raise ValueError("Manifest row total differs")
        tmp = archive.with_suffix(".partial.npz")
        np.savez_compressed(tmp, ids=ids, daily=grid, samples=SAMPLES, provenance=spec)
        tmp.replace(archive)
        del grid
    grid = read_panel(year, month, ids)
    totals = grid.sum(axis=1, dtype=np.int64)
    totals[:, ~eligible] = 0
    checked = []
    for sample, matrix in zip(SAMPLES, totals):
        ref = references.get((year, month, sample))
        if ref is not None:
            active = eligible & (matrix.sum(1) > 0)[:, None] & (matrix.sum(0) > 0)[None, :]
            assert int(matrix.sum()) == ref["n_trips_in_range"]
            assert int(active.sum()) == ref["n_od_cells_in_range"]
            assert int((active & (matrix == 0)).sum()) == ref["n_zero_flow_cells_in_range"]
            checked.append(sample)
    matched_prior = None
    if month == 4 and year in (2023, 2024, 2025):
        prior = Path(".cache/selection_common_support/daily_counts.npz")
        with np.load(prior, allow_pickle=False) as data:
            assert np.array_equal(data["ids"], ids)
            old = data["daily"][year - 2023]
            grid[:, :, ~eligible] = 0
            matched_prior = bool(np.array_equal(grid, old))
            if not matched_prior:
                raise ValueError("Independent daily grid disagrees with April benchmark")
    return dict(year=year, month=month, raw_rows=entry["rows"], raw_sha256=entry["sha256"],
                panel_sha256=digest_file(archive), checked=checked, april_exact_match=matched_prior,
                counts_1_10=totals.sum(axis=(1, 2)).tolist())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", nargs="+", type=int, default=range(2019, 2026))
    parser.add_argument("--months", nargs="+", type=int, default=[1, 4])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    ids, coordinates = zone_centroids(GEOMETRY)
    distances = distance_grid(coordinates)
    eligible = (distances >= 1) & (distances <= 10)
    assert len(np.unique(ids)) == 260
    ROOT.mkdir(exist_ok=True)
    manifest = {(r["year"], r["month"]): r for r in json.loads(MANIFEST.read_text())["files"]}
    references = {}
    for file in ("od_gamma", "od_gamma_april", "od_gamma_all_zone_trips", "od_gamma_filtered_plus_flex"):
        for row in json.loads(Path(f"results/{file}.json").read_text())["records"]:
            references[row["year"], row.get("month", 1), row.get("sample", "filtered")] = row
    output = {"samples": SAMPLES, "implementation_sha256": digest_file(Path(__file__)),
              "records": [], "complete": False}
    periods = [(y, m) for y in sorted(set(args.years)) for m in sorted(set(args.months))]
    for year, month in periods:
        rec = run(year, month, ids, eligible, manifest[year, month], references)
        output["records"].append(rec)
        output["complete"] = len(output["records"]) == len(periods)
        tmp = args.out.with_suffix(".partial.json")
        tmp.write_text(json.dumps(output, indent=2) + "\n")
        tmp.replace(args.out)
        print(datetime.now(timezone.utc).isoformat(), year, month, rec["counts_1_10"],
              rec["checked"], rec["april_exact_match"], resource.getrusage(0).ru_maxrss, flush=True)


if __name__ == "__main__":
    main()
