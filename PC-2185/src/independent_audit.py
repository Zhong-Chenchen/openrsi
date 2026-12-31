#!/usr/bin/env python3
"""Independently audit the January TLC gravity estimates and common OD support.

This file does not import the production estimator. It streams the source rows and
fits the equivalent origin-conditioned multinomial likelihood by Newton's method.
The common-support fit includes eligible zero-count pairs in every year.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.special import logsumexp


def make_distance_grid(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    zones = gpd.read_file(path).to_crs(2263)
    zones = zones[zones["LocationID"].between(2, 263) & ~zones["LocationID"].isin([132, 138])]
    zones = zones.sort_values("LocationID")
    ids = zones["LocationID"].astype(int).to_numpy()
    centroids = zones.geometry.centroid
    x = centroids.x.to_numpy() / 5280.0
    y = centroids.y.to_numpy() / 5280.0
    distance = np.sqrt((x[:, None] - x[None, :]) ** 2 + (y[:, None] - y[None, :]) ** 2)
    eligible = (distance >= 1.0) & (distance <= 10.0)
    log_distance = np.zeros_like(distance)
    log_distance[eligible] = np.log(distance[eligible])
    return ids, log_distance, eligible


def stream_counts(path: Path, year: int, ids: np.ndarray, eligible: np.ndarray) -> tuple[np.ndarray, list[int]]:
    columns = ["tpep_pickup_datetime", "passenger_count", "RatecodeID",
               "PULocationID", "DOLocationID", "payment_type"]
    grid_size = len(ids)
    flat_counts = np.zeros(grid_size * grid_size, dtype=np.int64)
    observed_days: set[int] = set()
    parquet = pq.ParquetFile(path)
    for batch in parquet.iter_batches(batch_size=262144, columns=columns, use_threads=False):
        frame = batch.to_pandas()
        timestamp = pd.to_datetime(frame["tpep_pickup_datetime"], errors="coerce")
        keep = (timestamp.ge(pd.Timestamp(year=year, month=1, day=1))
                & timestamp.lt(pd.Timestamp(year=year, month=2, day=1))
                & frame["PULocationID"].isin(ids) & frame["DOLocationID"].isin(ids)
                & frame["passenger_count"].between(1, 4, inclusive="both")
                & frame["RatecodeID"].eq(1) & frame["payment_type"].isin([1, 2]))
        origin = np.searchsorted(ids, frame.loc[keep, "PULocationID"].to_numpy(dtype=int))
        destination = np.searchsorted(ids, frame.loc[keep, "DOLocationID"].to_numpy(dtype=int))
        in_range = eligible[origin, destination]
        index = origin[in_range] * grid_size + destination[in_range]
        flat_counts += np.bincount(index, minlength=grid_size * grid_size)
        days = timestamp.loc[keep].dt.day.to_numpy()[in_range]
        observed_days.update(int(day) for day in np.unique(days))
    return flat_counts.reshape(grid_size, grid_size), sorted(observed_days)


def fit_conditional(counts: np.ndarray, log_distance: np.ndarray, support: np.ndarray) -> dict:
    masked = np.where(support, counts, 0)
    row_index = np.flatnonzero(masked.sum(axis=1))
    col_index = np.flatnonzero(masked.sum(axis=0))
    y = masked[np.ix_(row_index, col_index)].astype(float)
    ld = log_distance[np.ix_(row_index, col_index)]
    mask = support[np.ix_(row_index, col_index)]
    row = y.sum(axis=1)
    col = y.sum(axis=0)
    total = float(row.sum())
    observed_distance_sum = float((y * ld).sum())
    # Each connected component of the bipartite support has its own arbitrary
    # destination intercept. Fix one destination per component.
    n_rows, n_cols = mask.shape
    graph = np.zeros((n_rows + n_cols, n_rows + n_cols), dtype=bool)
    graph[:n_rows, n_rows:] = mask
    graph[n_rows:, :n_rows] = mask.T
    component_count, labels = connected_components(csr_matrix(graph), directed=False)
    destination_labels = labels[n_rows:]
    references = [int(np.flatnonzero(destination_labels == component)[
        np.argmax(col[destination_labels == component])]) for component in range(component_count)]
    free = np.setdiff1d(np.arange(len(col)), references)
    theta = np.empty(len(free) + 1, dtype=float)
    theta[0] = 1.4
    for component, reference in enumerate(references):
        selected = destination_labels[free] == component
        theta[1:][selected] = np.log(col[free[selected]] / col[reference])

    def evaluate(params: np.ndarray, hessian: bool = False):
        delta = np.zeros(len(col), dtype=float)
        delta[free] = params[1:]
        linear = np.where(mask, delta[None, :] - params[0] * ld, -np.inf)
        log_denominator = logsumexp(linear, axis=1)
        probability = np.exp(linear - log_denominator[:, None])
        expected = row[:, None] * probability
        expected_col = expected.sum(axis=0)
        row_mean_distance = (probability * ld).sum(axis=1)
        objective = (row @ log_denominator - col @ delta + params[0] * observed_distance_sum) / total
        gradient = np.empty_like(params)
        gradient[0] = (observed_distance_sum - (expected * ld).sum()) / total
        gradient[1:] = (expected_col[free] - col[free]) / total
        relative_margin_error = float(np.max(np.abs(expected_col - col) / np.maximum(col, 1)))
        if not hessian:
            return objective, gradient, relative_margin_error
        second = np.empty((len(params), len(params)), dtype=float)
        second[0, 0] = ((expected * ld * ld).sum() - (row * row_mean_distance ** 2).sum()) / total
        cross = (expected * (row_mean_distance[:, None] - ld)).sum(axis=0) / total
        second[0, 1:] = cross[free]
        second[1:, 0] = cross[free]
        covariance = np.diag(expected_col) - probability.T @ expected
        second[1:, 1:] = covariance[np.ix_(free, free)] / total
        return objective, gradient, relative_margin_error, second

    converged = False
    message = "maximum iterations reached"
    iterations = 0
    for iteration in range(100):
        iterations = iteration + 1
        objective, gradient, margin_error, hessian = evaluate(theta, hessian=True)
        if np.max(np.abs(gradient)) < 1e-11 and margin_error < 1e-7:
            converged = True
            message = "gradient and destination margins converged"
            break
        step = np.linalg.solve(hessian, gradient)
        decrement = float(gradient @ step)
        if decrement <= 0 or not np.isfinite(decrement):
            message = "Newton direction is not a finite descent direction"
            break
        # Rare margins can otherwise produce an enormous first Newton step.
        scale = min(1.0, 3.0 / np.max(np.abs(step)))
        accepted = False
        for _ in range(40):
            candidate = theta - scale * step
            new_objective, _, _ = evaluate(candidate)
            if new_objective <= objective - 1e-4 * scale * decrement + 1e-15:
                theta = candidate
                accepted = True
                break
            scale *= 0.5
        if not accepted:
            message = "line search stalled"
            break
    objective, gradient, margin_error = evaluate(theta)
    used_support = support[np.ix_(row_index, col_index)]
    return {
        "gamma": float(theta[0]),
        "n_trips": int(total),
        "n_origins": int(len(row_index)),
        "n_destinations": int(len(col_index)),
        "n_cells": int(used_support.sum()),
        "n_zero_cells": int(((y == 0) & used_support).sum()),
        "support_connected_components": int(component_count),
        "iterations": iterations,
        "converged": converged,
        "message": message,
        "max_absolute_gradient_per_trip": float(np.max(np.abs(gradient))),
        "max_relative_destination_margin_error": margin_error,
        "conditional_objective_per_trip": float(objective),
    }


def summarize_trend(records: list[dict], model_name: str) -> dict:
    years = np.array([record["year"] for record in records], dtype=float)
    gamma = np.array([record[model_name]["gamma"] for record in records])
    centered = years - years.mean()
    return {
        "first_year": int(years[0]),
        "last_year": int(years[-1]),
        "last_minus_first": float(gamma[-1] - gamma[0]),
        "ols_slope_per_year": float(centered @ gamma / (centered @ centered)),
        "successive_changes": [float(value) for value in np.diff(gamma)],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, default=Path(".cache"))
    parser.add_argument("--zones", type=Path, default=Path("data/geo/taxi_zones/taxi_zones.shp"))
    parser.add_argument("--reference", type=Path, default=Path("results/od_gamma.json"))
    parser.add_argument("--out", type=Path, default=Path("results/independent_audit.json"))
    parser.add_argument("--years", nargs="+", type=int, default=list(range(2019, 2026)))
    args = parser.parse_args()
    years = sorted(args.years)
    ids, log_distance, eligible = make_distance_grid(args.zones)
    counts = []
    days = []
    for year in years:
        path = args.raw_dir / f"yellow_tripdata_{year}-01.parquet"
        matrix, observed_days = stream_counts(path, year, ids, eligible)
        counts.append(matrix)
        days.append(observed_days)
        print(json.dumps({"event": "loaded", "year": year, "trips": int(matrix.sum()),
                          "days": observed_days}), flush=True)
    counts = np.stack(counts)
    original_support = [eligible & (matrix.sum(axis=1)[:, None] > 0)
                        & (matrix.sum(axis=0)[None, :] > 0) for matrix in counts]
    common = np.logical_and.reduce(original_support)
    while True:
        restricted = np.where(common[None, :, :], counts, 0)
        common_rows = np.all(restricted.sum(axis=2) > 0, axis=0)
        common_cols = np.all(restricted.sum(axis=1) > 0, axis=0)
        updated = common & common_rows[:, None] & common_cols[None, :]
        if np.array_equal(common, updated):
            break
        common = updated
    all_positive = common & np.all(counts > 0, axis=0)
    common_frequency = np.bincount((counts[:, common] > 0).sum(axis=0), minlength=len(years) + 1)
    reference = {int(rec["year"]): rec for rec in json.loads(args.reference.read_text())["records"]}
    output = {
        "years": years,
        "method": "Independent PyArrow batches and origin-conditioned multinomial Newton likelihood; full destination fixed effects",
        "distance_miles_inclusive": [1.0, 10.0],
        "zone_count": int(len(ids)),
        "eligible_geometry_cells": int(eligible.sum()),
        "common_support": {
            "definition": "intersection of annual active-origin and active-destination supports, iteratively removing any margins that become zero in any year after restriction",
            "n_cells": int(common.sum()),
            "n_origins": int(common.any(axis=1).sum()),
            "n_destinations": int(common.any(axis=0).sum()),
            "positive_year_count_histogram": {str(i): int(v) for i, v in enumerate(common_frequency)},
            "n_positive_in_all_years": int(all_positive.sum()),
        },
        "records": [],
    }
    for index, year in enumerate(years):
        rec = {"year": year, "days": days[index],
               "original_support": fit_conditional(counts[index], log_distance, original_support[index]),
               "common_support": fit_conditional(counts[index], log_distance, common),
               "positive_all_years_support": fit_conditional(counts[index], log_distance, all_positive)}
        rec["reference_gamma"] = reference[year]["gamma_mle"]
        rec["original_minus_reference_gamma"] = rec["original_support"]["gamma"] - rec["reference_gamma"]
        output["records"].append(rec)
        args.out.write_text(json.dumps(output, indent=2) + "\n")
        print(json.dumps({"event": "fit", **rec}), flush=True)
        if not all(rec[name]["converged"] for name in ["original_support", "common_support", "positive_all_years_support"]):
            raise RuntimeError(f"non-converged model in {year}; partial output retained")
    output["trends"] = {name: summarize_trend(output["records"], name)
                        for name in ["original_support", "common_support", "positive_all_years_support"]}
    args.out.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"event": "complete", "trends": output["trends"]}), flush=True)


if __name__ == "__main__":
    main()
