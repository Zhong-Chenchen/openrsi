#!/usr/bin/env python3
"""Check the saved April sample counts and common-support output."""

import hashlib
import json
from pathlib import Path

import numpy as np

from independent_audit import make_distance_grid


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def main():
    result = json.loads(Path("results/selection_common_support.json").read_text())
    manifest = json.loads(Path("results/tlc_input_manifest.json").read_text())
    cache = Path(result["daily_cache"])
    assert digest(cache) == result["daily_cache_sha256"]
    with np.load(cache, allow_pickle=False) as archive:
        daily = archive["daily"]
        ids = archive["ids"]
        assert json.loads(str(archive["provenance"].item())) == result["provenance"]

    independent_ids, _, geometry = make_distance_grid(Path("data/geo/taxi_zones/taxi_zones.shp"))
    assert np.array_equal(ids, independent_ids)
    assert daily.shape == (3, 3, 30, 260, 260)
    assert np.all(daily[:, 0] <= daily[:, 1]) and np.all(daily[:, 1] <= daily[:, 2])
    monthly = daily.sum(axis=2, dtype=np.int64)

    origins = np.ones(len(ids), dtype=bool)
    destinations = np.ones(len(ids), dtype=bool)
    while True:
        support = geometry & origins[:, None] & destinations[None, :]
        restricted = np.where(support[None, None, :, :], monthly, 0)
        next_origins = np.all(restricted.sum(axis=3) > 0, axis=(0, 1))
        next_destinations = np.all(restricted.sum(axis=2) > 0, axis=(0, 1))
        if np.array_equal(origins, next_origins) and np.array_equal(destinations, next_destinations):
            break
        origins, destinations = next_origins, next_destinations
    common = geometry & origins[:, None] & destinations[None, :]
    reported = result["common_support"]
    assert ids[origins].tolist() == reported["origin_location_ids"]
    assert ids[destinations].tolist() == reported["destination_location_ids"]
    assert int(common.sum()) == reported["n_cells"]
    histogram = np.bincount((monthly[:, :, common] > 0).sum(axis=(0, 1)), minlength=10)
    assert histogram.tolist() == [reported["positive_year_sample_count_histogram"][str(i)]
                                  for i in range(10)]

    years = (2023, 2024, 2025)
    samples = ("filtered", "filtered_plus_flex", "all_zone_trips")
    reference_files = {
        "filtered": "results/od_gamma_april.json",
        "filtered_plus_flex": "results/od_gamma_filtered_plus_flex.json",
        "all_zone_trips": "results/od_gamma_all_zone_trips.json",
    }
    references = {sample: {row["year"]: row for row in json.loads(Path(path).read_text())["records"]
                           if row["year"] in years and row.get("month") == 4}
                  for sample, path in reference_files.items()}
    fields = {"n_trips": "n_trips_in_range", "n_origins": "n_active_origins",
              "n_destinations": "n_active_destinations", "n_cells": "n_od_cells_in_range",
              "n_zero_cells": "n_zero_flow_cells_in_range"}
    for year_index, year in enumerate(years):
        manifest_row = next(row for row in manifest["files"] if row["year"] == year and row["month"] == 4)
        input_path = f".cache/yellow_tripdata_{year}-04.parquet"
        assert result["provenance"]["input_sha256"][input_path] == manifest_row["sha256"]
        assert result["raw_rows_by_year"][str(year)] == manifest_row["rows"]
        for sample_index, sample in enumerate(samples):
            record = next(row for row in result["records"]
                          if row["year"] == year and row["sample"] == sample)
            original = record["original_support"]
            fitted = record["common_support"]
            reference = references[sample][year]
            actual_days = daily[year_index, sample_index].sum(axis=(1, 2), dtype=np.int64)
            common_days = daily[year_index, sample_index][:, common].sum(axis=1, dtype=np.int64)
            assert actual_days.tolist() == record["selected_by_day"]
            assert common_days.tolist() == record["common_support_by_day"]
            assert np.all(actual_days > 0) and np.all(common_days > 0)
            assert int(actual_days.sum()) == original["n_trips"]
            assert int(common_days.sum()) == fitted["n_trips"]
            assert int((common & (monthly[year_index, sample_index] == 0)).sum()) == fitted["n_zero_cells"]
            assert all(original[key] == reference[old] for key, old in fields.items())
            assert abs(original["gamma"] - reference["gamma_mle"]) < 1e-7
            for fit in (original, fitted):
                assert fit["converged"]
                assert fit["max_absolute_gradient_per_trip"] < 1e-11
                assert fit["max_relative_destination_margin_error"] < 1e-7
    for sample, changes in result["changes"].items():
        for model, values in changes.items():
            gamma = {row["year"]: row[model]["gamma"] for row in result["records"]
                     if row["sample"] == sample}
            for label, later, earlier in (("2024_minus_2023", 2024, 2023),
                                          ("2025_minus_2024", 2025, 2024),
                                          ("2025_minus_2023", 2025, 2023)):
                assert abs(values[label] - (gamma[later] - gamma[earlier])) < 1e-14
    assert result["status"] == "complete" and not result["failures"]
    summary = {
        "status": "passed",
        "year_sample_count": len(result["records"]),
        "fit_count": 2 * len(result["records"]),
        "common_origin_count": int(origins.sum()),
        "common_destination_count": int(destinations.sum()),
        "common_cell_count": int(common.sum()),
        "positive_count_histogram": histogram.tolist(),
        "all_30_days_present_in_each_sample_and_support": True,
        "daily_od_sample_nesting": True,
        "raw_parquet_hashes_and_row_counts_match_manifest": True,
        "max_reference_gamma_difference": max(abs(row["original_minus_reference_gamma"])
                                               for row in result["records"]),
        "max_normalized_absolute_score": max(row[model]["max_absolute_gradient_per_trip"]
                                             for row in result["records"]
                                             for model in ("original_support", "common_support")),
        "max_relative_destination_margin_error": max(row[model]["max_relative_destination_margin_error"]
                                                     for row in result["records"]
                                                     for model in ("original_support", "common_support")),
    }
    Path("results/selection_common_support_check.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
