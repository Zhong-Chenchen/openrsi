#!/usr/bin/env python3
"""Condition out persistent directed-pair effects in two-year taxi OD counts.

The likelihood conditions on each pair's two-period total.  The coefficient
on -log(distance) is the later-minus-earlier distance exponent.  Numerical
diagnostics and each completed comparison are saved to a JSON file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from pyproj import Transformer
import scipy
from scipy.optimize import linprog, minimize
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import MatrixRankWarning, spsolve
from scipy.special import expit
from scipy.stats import t
import warnings

import od_gravity
from independent_audit import fit_conditional


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def save(path: Path, result: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def relaxed_counts(path: Path, ids: np.ndarray, eligible: np.ndarray, year: int, month: int,
                   include_all_zone: bool = False):
    """Count records also allowing documented unknowns and Flex Fare trips."""
    names = ["tpep_pickup_datetime", "passenger_count", "RatecodeID",
             "PULocationID", "DOLocationID", "payment_type"]
    size = len(ids)
    counts = np.zeros(size * size, dtype=np.int64)
    all_counts = np.zeros(size * size, dtype=np.int64) if include_all_zone else None
    days = set()
    for batch in pq.ParquetFile(path).iter_batches(batch_size=262144, columns=names, use_threads=False):
        frame = batch.to_pandas()
        pickup = pd.to_datetime(frame["tpep_pickup_datetime"], errors="coerce")
        people = frame["passenger_count"]
        rate = frame["RatecodeID"]
        payment = frame["payment_type"]
        in_zone = (pickup.dt.year.eq(year) & pickup.dt.month.eq(month)
                   & frame["PULocationID"].isin(ids) & frame["DOLocationID"].isin(ids))
        selected = (in_zone & (people.between(1, 4, inclusive="both") | people.isna())
                    & (rate.isin([1, 99]) | rate.isna())
                    & (payment.isin([0, 1, 2, 5]) | payment.isna()))
        if include_all_zone:
            all_origin = np.searchsorted(ids, frame.loc[in_zone, "PULocationID"].to_numpy(dtype=int))
            all_dest = np.searchsorted(ids, frame.loc[in_zone, "DOLocationID"].to_numpy(dtype=int))
            all_within = eligible[all_origin, all_dest]
            all_counts += np.bincount(all_origin[all_within] * size + all_dest[all_within],
                                      minlength=size * size)
        origin = np.searchsorted(ids, frame.loc[selected, "PULocationID"].to_numpy(dtype=int))
        destination = np.searchsorted(ids, frame.loc[selected, "DOLocationID"].to_numpy(dtype=int))
        within = eligible[origin, destination]
        counts += np.bincount(origin[within] * size + destination[within], minlength=size * size)
        days.update(str(day) for day in pickup.loc[selected].dt.date.to_numpy()[within])
    all_zone = all_counts.reshape(size, size) if include_all_zone else None
    return counts.reshape(size, size), sorted(days), all_zone


def restrict_margins(y0: np.ndarray, y1: np.ndarray, support: np.ndarray) -> tuple[np.ndarray, int]:
    """Remove margins with no observed flow in either period, iteratively."""
    support = support.copy()
    rounds = 0
    while True:
        early = np.where(support, y0, 0)
        late = np.where(support, y1, 0)
        origins = (early.sum(axis=1) > 0) & (late.sum(axis=1) > 0)
        destinations = (early.sum(axis=0) > 0) & (late.sum(axis=0) > 0)
        updated = support & origins[:, None] & destinations[None, :]
        if np.array_equal(updated, support):
            return support, rounds
        support = updated
        rounds += 1


def make_design(y0: np.ndarray, y1: np.ndarray, log_distance: np.ndarray, support: np.ndarray):
    informative = support & ((y0 + y1) > 0)
    oi, dj = np.nonzero(informative)
    origins, oi_inverse = np.unique(oi, return_inverse=True)
    destinations, dj_inverse = np.unique(dj, return_inverse=True)
    n_o, n_d, n = len(origins), len(destinations), len(oi)
    if n == 0:
        raise ValueError("No informative pairs after restriction")
    bipartite = coo_matrix((np.ones(2 * n),
                            (np.r_[oi_inverse, n_o + dj_inverse],
                             np.r_[n_o + dj_inverse, oi_inverse])),
                           shape=(n_o + n_d, n_o + n_d)).tocsr()
    component_count, labels = connected_components(bipartite, directed=False)
    volume = np.bincount(dj_inverse, weights=(y0 + y1)[oi, dj], minlength=n_d)
    references = []
    for component in range(component_count):
        members = np.flatnonzero(labels[n_o:] == component)
        references.append(int(members[np.argmax(volume[members])]))
    free = np.setdiff1d(np.arange(n_d), references)
    dest_column = np.full(n_d, -1, dtype=int)
    dest_column[free] = n_o + np.arange(len(free))
    has_destination_column = dest_column[dj_inverse] >= 0
    obs = np.arange(n)
    row = np.r_[obs, obs[has_destination_column], obs]
    column = np.r_[oi_inverse, dest_column[dj_inverse[has_destination_column]],
                   np.full(n, n_o + len(free))]
    values = np.r_[np.ones(n + int(has_destination_column.sum())), -log_distance[oi, dj]]
    design = coo_matrix((values, (row, column)), shape=(n, n_o + len(free) + 1)).tocsr()
    return design, oi, dj, origins, destinations, component_count


def no_separation_certificate(y0: np.ndarray, y1: np.ndarray, log_distance: np.ndarray,
                              support: np.ndarray, origins: np.ndarray, destinations: np.ndarray) -> dict:
    """Certify a finite solution if both-positive edges connect all active nodes.

    A nonadditive rectangle in those edges fixes the distance direction.  Their
    connected bipartite graph then fixes every fitted direction at zero.
    """
    both = support & (y0 > 0) & (y1 > 0)
    sub = both[np.ix_(origins, destinations)]
    nr, nc = sub.shape
    left, right = np.nonzero(sub)
    graph = coo_matrix((np.ones(2 * len(left)),
                        (np.r_[left, nr + right], np.r_[nr + right, left])),
                       shape=(nr + nc, nr + nc)).tocsr()
    components, _ = connected_components(graph, directed=False)
    witness = None
    if components == 1:
        order = np.argsort(-sub.sum(axis=1))
        for first in order:
            for second in order:
                if first == second:
                    continue
                common = np.flatnonzero(sub[first] & sub[second])
                if len(common) < 2:
                    continue
                diff = (log_distance[origins[first], destinations[common]]
                        - log_distance[origins[second], destinations[common]])
                lo, hi = int(np.argmin(diff)), int(np.argmax(diff))
                if diff[hi] - diff[lo] > 1e-7:
                    witness = {"origins_index": [int(origins[first]), int(origins[second])],
                               "destinations_index": [int(destinations[common[lo]]), int(destinations[common[hi]])],
                               "log_distance_cross_difference": float(diff[hi] - diff[lo])}
                    break
            if witness is not None:
                break
    return {"both_positive_graph_components_including_isolates": int(components),
            "both_positive_edges": int(both.sum()),
            "nonadditive_rectangle": witness,
            "certified": components == 1 and witness is not None}


def separation_check(design, a: np.ndarray, b: np.ndarray, certificate: dict) -> dict:
    if certificate["certified"]:
        return {"method": "connected both-positive graph and nonadditive distance rectangle",
                "detected": False, "certificate": certificate}
    mixed = (a > 0) & (b > 0)
    one = ~mixed
    direction = np.where(b[one] > 0, 1.0, -1.0)
    signed = diags(direction) @ design[one]
    objective = -np.asarray(signed.sum(axis=0)).ravel()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected.*")
        result = linprog(objective, A_ub=-signed, b_ub=np.zeros(int(one.sum())),
                         A_eq=design[mixed], b_eq=np.zeros(int(mixed.sum())),
                         bounds=(-1, 1), method="highs", options={"threads": 1})
    if not result.success:
        raise RuntimeError(f"separation LP failed: {result.message}")
    margins = np.asarray(signed @ result.x).ravel()
    largest = float(np.max(margins, initial=0))
    total = float(np.sum(margins))
    selected = np.flatnonzero(one)[margins > 1e-7]
    return {"method": "linear program for complete or quasi-complete separation",
            "detected": bool(len(selected)), "max_margin": largest,
            "sum_margin": total, "selected_rows": selected.tolist(),
            "status": result.message, "certificate": certificate}


def fit_pair(y0: np.ndarray, y1: np.ndarray, log_distance: np.ndarray, initial_support: np.ndarray,
             *, return_means: bool = False) -> dict | tuple[dict, np.ndarray, np.ndarray]:
    """Fit the conditional change and optionally expose fitted means on the final support."""
    support, pruning_rounds = restrict_margins(y0, y1, initial_support)
    before_separation = support.copy()
    excluded = []
    checks = []
    for _ in range(20):
        design, oi, dj, origins, destinations, components = make_design(y0, y1, log_distance, support)
        a = y0[oi, dj].astype(float)
        b = y1[oi, dj].astype(float)
        certificate = no_separation_certificate(y0, y1, log_distance, support, origins, destinations)
        check = separation_check(design, a, b, certificate)
        selected = np.array(check.pop("selected_rows", []), dtype=int)
        checks.append(check)
        if not len(selected):
            break
        excluded.extend([{"origin_index": int(oi[k]), "destination_index": int(dj[k]),
                          "early_count": int(a[k]), "late_count": int(b[k])} for k in selected])
        support[oi[selected], dj[selected]] = False
        support, additional_rounds = restrict_margins(y0, y1, support)
        pruning_rounds += additional_rounds
    else:
        raise RuntimeError("separation removal did not finish in 20 iterations")
    n = a + b
    total = float(n.sum())
    n_origins = len(origins)
    parameters = np.zeros(design.shape[1])
    early_origin = np.bincount(np.searchsorted(origins, oi), weights=a, minlength=n_origins)
    late_origin = np.bincount(np.searchsorted(origins, oi), weights=b, minlength=n_origins)
    parameters[:n_origins] = np.log(late_origin / early_origin)

    def evaluate(theta, hessian=False):
        eta = np.asarray(design @ theta).ravel()
        probability = expit(eta)
        expected = n * probability
        loss = float((n @ np.logaddexp(0, eta) - b @ eta) / total)
        residual = expected - b
        gradient = np.asarray(design.T @ residual).ravel() / total
        # The reverse-reference destination in each component is covered by the
        # origin scores and all non-reference destination scores.
        expected_d = np.bincount(dj, weights=expected, minlength=y0.shape[1])
        actual_d = np.bincount(dj, weights=b, minlength=y0.shape[1])
        marginal_n = np.bincount(dj, weights=n, minlength=y0.shape[1])
        margin_error = float(np.max(np.abs(expected_d - actual_d) / np.maximum(marginal_n, 1)))
        if not hessian:
            return loss, gradient, margin_error
        weights = n * probability * (1 - probability) / total
        curvature = (design.T @ diags(weights) @ design).tocsc()
        return loss, gradient, margin_error, curvature

    converged = False
    reason = "maximum Newton iterations reached"
    for iteration in range(100):
        loss, gradient, margin_error, hessian = evaluate(parameters, hessian=True)
        max_gradient = float(np.max(np.abs(gradient)))
        if max_gradient < 1e-11 and margin_error < 1e-7:
            converged = True
            reason = "normalized gradient and destination margins converged"
            break
        with warnings.catch_warnings():
            warnings.simplefilter("error", MatrixRankWarning)
            step = spsolve(hessian, gradient)
        descent = float(gradient @ step)
        if not np.all(np.isfinite(step)) or not math.isfinite(descent) or descent <= 0:
            reason = "nonfinite or nondescending Newton step"
            break
        scale = min(1.0, 3.0 / float(np.max(np.abs(step))))
        for _ in range(50):
            candidate = parameters - scale * step
            new_loss, _, _ = evaluate(candidate)
            if new_loss <= loss - 1e-4 * scale * descent + 1e-15:
                parameters = candidate
                break
            scale *= 0.5
        else:
            reason = "line search stalled"
            break
    loss, gradient, margin_error = evaluate(parameters)
    early = np.where(support, y0, 0)
    late = np.where(support, y1, 0)
    report = {
        "delta_gamma_later_minus_earlier": float(parameters[-1]),
        "converged": converged, "reason": reason, "iterations": iteration + 1,
        "max_absolute_normalized_gradient": float(np.max(np.abs(gradient))),
        "max_absolute_destination_residual_over_total_margin": margin_error,
        "objective_per_trip": loss, "max_absolute_parameter": float(np.max(np.abs(parameters))),
        "active_origins": int(len(origins)), "active_destinations": int(len(destinations)),
        "informative_graph_components": int(components),
        "geometrically_eligible_cells_after_zero_margin_pruning": int(before_separation.sum()),
        "zero_both_periods_cells": int((before_separation & (y0 == 0) & (y1 == 0)).sum()),
        "positive_both_periods_cells": int((before_separation & (y0 > 0) & (y1 > 0)).sum()),
        "early_only_cells": int((before_separation & (y0 > 0) & (y1 == 0)).sum()),
        "late_only_cells": int((before_separation & (y0 == 0) & (y1 > 0)).sum()),
        "informative_cells_used": int(len(oi)), "early_trips_used": int(early.sum()),
        "late_trips_used": int(late.sum()), "margin_pruning_rounds": int(pruning_rounds),
        "separation_checks": checks, "separated_cells_excluded": excluded,
    }
    if return_means:
        fitted = np.zeros((2, *support.shape), dtype=float)
        eta = np.asarray(design @ parameters).ravel()
        fitted[0, oi, dj] = n * expit(-eta)
        fitted[1, oi, dj] = n * expit(eta)
        return report, fitted, support
    return report


def blocks(coords: np.ndarray) -> np.ndarray:
    assignment = np.empty(len(coords), dtype=int)
    for x_bin, x_members in enumerate(np.array_split(np.argsort(coords[:, 0], kind="stable"), 4)):
        by_y = x_members[np.argsort(coords[x_members, 1], kind="stable")]
        for y_bin, members in enumerate(np.array_split(by_y, 2)):
            assignment[members] = 2 * x_bin + y_bin
    return assignment


def weighted_blocks(coords: np.ndarray, weights: np.ndarray) -> tuple[np.ndarray, list]:
    """Recursively split at weighted coordinate medians along x, y, then x."""
    if len(coords) != len(weights) or np.any(weights < 0):
        raise ValueError("spatial weights must be nonnegative and match the zones")
    assignment = np.empty(len(coords), dtype=int)
    nodes = [(0, np.arange(len(coords)))]
    cuts = []
    for depth, axis in enumerate((0, 1, 0)):
        next_nodes = []
        for node_id, members in nodes:
            if len(members) < 2:
                raise ValueError("not enough zones to split a geographic block")
            order = members[np.argsort(coords[members, axis], kind="stable")]
            cumulative = np.cumsum(weights[order])
            if cumulative[-1] > 0:
                split = int(np.argmin(np.abs(cumulative[:-1] - cumulative[-1] / 2))) + 1
            else:
                split = len(order) // 2
            left, right = order[:split], order[split:]
            cuts.append({"depth": depth, "node": node_id, "axis": "x" if axis == 0 else "y",
                         "left_max_miles": float(coords[left, axis].max()),
                         "right_min_miles": float(coords[right, axis].min()),
                         "left_weight": int(weights[left].sum()), "right_weight": int(weights[right].sum())})
            next_nodes.extend([(node_id * 2, left), (node_id * 2 + 1, right)])
        nodes = next_nodes
    for group, members in nodes:
        assignment[members] = group
    return assignment, cuts


def self_test() -> None:
    rng = np.random.default_rng(2185)
    size = 7
    raw = rng.uniform(1, 5, size=(size, size))
    log_distance = np.log(raw)
    support = ~np.eye(size, dtype=bool)
    origin = rng.normal(0, 0.25, size)
    dest = rng.normal(0, 0.25, size)
    eta = origin[:, None] + dest[None, :] - 0.37 * log_distance
    n = np.where(support, rng.integers(200, 500, size=(size, size)), 0)
    late = rng.binomial(n, expit(eta))
    early = n - late
    result = fit_pair(early, late, log_distance, support)
    reverse = fit_pair(late, early, log_distance, support)
    design, oi, dj, _, _, _ = make_design(early, late, log_distance, support)
    a, b = early[oi, dj], late[oi, dj]
    pair_count = len(oi)

    # Direct, unprofiled Poisson likelihood with one nuisance intercept per pair.
    def objective(theta):
        pair_intercept = theta[:pair_count]
        changes = theta[pair_count:]
        eta1 = pair_intercept + design @ changes
        mu0, mu1 = np.exp(pair_intercept), np.exp(eta1)
        value = float(np.sum(mu0 - a * pair_intercept + mu1 - b * eta1))
        gradient = np.r_[mu0 + mu1 - a - b, np.asarray(design.T @ (mu1 - b)).ravel()]
        return value, gradient

    initial = np.r_[np.log((a + b) / 2), np.zeros(design.shape[1])]
    direct = minimize(objective, initial, jac=True, method="L-BFGS-B",
                      options={"maxiter": 10000, "gtol": 1e-10, "ftol": 1e-15, "maxcor": 50})
    direct_delta = float(direct.x[-1])
    error = abs(result["delta_gamma_later_minus_earlier"] - direct_delta)
    reversal_error = abs(result["delta_gamma_later_minus_earlier"] + reverse["delta_gamma_later_minus_earlier"])
    synthetic_groups, _ = weighted_blocks(rng.uniform(0, 10, size=(64, 2)), rng.integers(0, 10, size=64))
    assert set(synthetic_groups) == set(range(8))
    if not result["converged"] or not reverse["converged"] or error > 1e-5 or reversal_error > 1e-9:
        raise AssertionError(f"synthetic verification failed: {error=}, {reversal_error=}, {direct.message}")
    print(json.dumps({"conditional_delta_gamma": result["delta_gamma_later_minus_earlier"],
                      "direct_unprofiled_poisson_delta_gamma": direct_delta,
                      "absolute_difference": error, "reverse_time_absolute_error": reversal_error,
                      "direct_optimizer_success": bool(direct.success),
                      "direct_optimizer_message": str(direct.message)}, indent=2))


def paired_filter_differences(source: Path, out: Path) -> None:
    """Compare sample definitions within each identical origin-block deletion."""
    data = json.loads(source.read_text())
    if data["status"] != "complete":
        raise ValueError("source result is incomplete")
    output = {"status": "complete", "source_path": str(source), "source_sha256": sha256(source),
              "method": "Subtract the primary fixed-pair delta from each alternative on the same primary informative-pair support; calculate jackknife SE from the eight within-block paired differences",
              "comparisons": []}
    for record in data["comparisons"]:
        common = record["same_primary_informative_pairs"]
        primary = common["primary"]["delta_gamma_later_minus_earlier"]
        original = record["pair_effects"]["delta_gamma_later_minus_earlier"]
        if abs(primary - original) > 1e-8:
            raise ValueError("primary full-support and informative-support fits disagree")
        primary_blocks = {item["block"]: item for item in record["blocks"]}
        if sorted(primary_blocks) != list(range(8)):
            raise ValueError("missing or duplicate primary geographic blocks")
        comparison = {"years": record["years"], "month": record["month"],
                      "common_informative_pair_candidates": common["candidate_cells"], "alternatives": {}}
        for name in ("relaxed", "all_zone"):
            alternative = common[name]["delta_gamma_later_minus_earlier"]
            alt_blocks = {item["block"]: item for item in common[name + "_blocks"]}
            if sorted(alt_blocks) != list(range(8)):
                raise ValueError(f"missing or duplicate {name} geographic blocks")
            if not all(item["converged"] for item in [*primary_blocks.values(), *alt_blocks.values()]):
                raise ValueError(f"nonconverged {name} geographic block")
            differences = np.array([alt_blocks[block]["delta_gamma_later_minus_earlier"]
                                    - primary_blocks[block]["delta_gamma_later_minus_earlier"]
                                    for block in range(8)])
            estimate = float(alternative - primary)
            se = float(np.sqrt(7 / 8 * np.sum((differences - differences.mean()) ** 2)))
            critical = float(t.ppf(0.975, 7))
            comparison["alternatives"][name] = {"delta_gamma_primary": primary,
                "delta_gamma_alternative": alternative, "selection_difference_alternative_minus_primary": estimate,
                "paired_geographic_jackknife_se": se, "t_critical_df_7": critical,
                "t_interval_95": [estimate - critical * se, estimate + critical * se],
                "within_block_selection_differences": differences.tolist()}
        output["comparisons"].append(comparison)
    save(out, output)
    print(json.dumps(output, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, default=Path(".cache"))
    parser.add_argument("--zones", type=Path, default=Path("data/geo/taxi_zones/taxi_zones.shp"))
    parser.add_argument("--out", type=Path, default=Path("results/pair_effects.json"))
    parser.add_argument("--months", nargs="+", type=int, default=[1, 4])
    parser.add_argument("--comparisons", nargs="+", default=["2019:2023", "2023:2025", "2019:2025"])
    parser.add_argument("--all-zone", action="store_true", help="also analyze all trips with eligible pickup date, zones and distance")
    parser.add_argument("--block-rule", choices=["equal-zone", "2019-january-volume"], default="equal-zone")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--derive-did", type=Path, help="derive paired filter differences from a completed all-zone result")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.derive_did is not None:
        paired_filter_differences(args.derive_did, args.out)
        return
    comparisons = []
    for pair in args.comparisons:
        first, last = map(int, pair.split(":"))
        if first >= last:
            raise ValueError(f"comparison must be early:late, got {pair}")
        comparisons.append((first, last))
    years = sorted({year for pair in comparisons for year in pair})
    ids, coords = od_gravity.zone_centroids(args.zones)
    distance = od_gravity.distance_grid(coords)
    eligible = (distance >= 1) & (distance <= 10)
    log_distance = np.zeros_like(distance)
    log_distance[eligible] = np.log(distance[eligible])
    weight_info = None
    cuts = []
    reference_counts = None
    if args.block_rule == "2019-january-volume":
        weight_path = args.raw_dir / "yellow_tripdata_2019-01.parquet"
        reference_days, dates = od_gravity.load_day_counts(weight_path, ids, distance, 2019, 1)
        reference_counts = reference_days.sum(axis=0)
        weights = reference_counts.sum(axis=1)
        groups, cuts = weighted_blocks(coords, weights)
        weight_info = {"path": str(weight_path), "sha256": sha256(weight_path),
                       "selected_trips": int(weights.sum()), "observed_days": [str(day) for day in dates],
                       "weight_definition": "2019 January primary-filter selected trips by pickup zone"}
    else:
        groups = blocks(coords)
        weights = np.zeros(len(ids), dtype=int)
    lon, lat = Transformer.from_crs(2263, 4326, always_xy=True).transform(coords[:, 0] * 5280, coords[:, 1] * 5280)
    zone_blocks = []
    for k in range(8):
        members = groups == k
        zone_blocks.append({"block": k, "zone_ids": ids[members].tolist(),
                            "centroid_longitude_range": [float(np.min(lon[members])), float(np.max(lon[members]))],
                            "centroid_latitude_range": [float(np.min(lat[members])), float(np.max(lat[members]))],
                            "centroid_easting_miles_range_epsg2263": [float(np.min(coords[members, 0])), float(np.max(coords[members, 0]))],
                            "centroid_northing_miles_range_epsg2263": [float(np.min(coords[members, 1])), float(np.max(coords[members, 1]))],
                            "reference_origin_trips": int(weights[members].sum()) if weight_info else None})
    result = {
        "status": "running", "source": "NYC TLC public yellow taxi trip records and taxi zone shapefile",
        "source_url_pattern": "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_YYYY-MM.parquet",
        "zones_url": "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip",
        "filter": "pickup year and month match file; LocationID 2..263 excluding JFK 132 and LGA 138; passenger_count 1..4; RatecodeID 1; payment_type 1 or 2; centroid distance 1..10 statute miles inclusive",
        "method": "Conditional binomial likelihood for each directed pair's two-year total, with year-difference origin and destination fixed effects and coefficient -delta_gamma * log(centroid distance)",
        "uncertainty": ("eight spatial origin blocks; paired delete-one-origin-block jackknife and t(7) reference interval; exploratory geographic sensitivity, not a strict sampling interval"),
        "block_rule": args.block_rule, "block_weight_reference": weight_info, "weighted_block_cuts": cuts,
        "zone_count": int(len(ids)), "zone_ids_in_matrix_order": ids.tolist(),
        "geometry_cells": int(eligible.sum()),
        "relaxed_filter": "same dates, locations and distance; passenger_count 1..4 or null; RatecodeID 1, 99 (unknown) or null; payment_type 0 (Flex Fare), 1, 2, 5 (unknown) or null",
        "all_zone_filter": "same dates, locations and distance; no passenger count, rate, or payment restrictions" if args.all_zone else None,
        "zone_shapefile_sha256": sha256(args.zones), "python": platform.python_version(),
        "numpy": np.__version__, "scipy": scipy.__version__,
        "zone_blocks": zone_blocks,
        "inputs": [], "comparisons": [], "failures": []}
    save(args.out, result)
    counts = {}
    expanded_counts = {}
    all_counts = {}
    for month in sorted(set(args.months)):
        for year in years:
            path = args.raw_dir / f"yellow_tripdata_{year}-{month:02d}.parquet"
            try:
                day_counts, days = od_gravity.load_day_counts(path, ids, distance, year, month)
                matrix = day_counts.sum(axis=0)
                counts[year, month] = matrix
                expanded, expanded_days, all_zone = relaxed_counts(path, ids, eligible, year, month, args.all_zone)
                if np.any(expanded < matrix):
                    raise ValueError("relaxed selection does not contain all primary records")
                expanded_counts[year, month] = expanded
                if args.all_zone:
                    if np.any(all_zone < expanded):
                        raise ValueError("all-zone selection does not contain all relaxed records")
                    all_counts[year, month] = all_zone
                info = {"year": year, "month": month, "path": str(path), "sha256": sha256(path),
                        "raw_rows": int(pq.ParquetFile(path).metadata.num_rows),
                        "selected_trips": int(matrix.sum()), "observed_days": [str(d) for d in days],
                        "relaxed_selected_trips": int(expanded.sum()), "relaxed_observed_days": expanded_days}
                if args.all_zone:
                    info["all_zone_selected_trips"] = int(all_zone.sum())
                result["inputs"].append(info)
                print(json.dumps({"event": "input", **info}), flush=True)
                save(args.out, result)
            except Exception as exc:
                failure = {"stage": "input", "year": year, "month": month, "error": repr(exc)}
                result["failures"].append(failure)
                print(json.dumps(failure), file=sys.stderr, flush=True)
                save(args.out, result)
    for month in sorted(set(args.months)):
        for first, last in comparisons:
            if (first, month) not in counts or (last, month) not in counts:
                result["failures"].append({"stage": "comparison", "years": [first, last], "month": month, "error": "input unavailable"})
                save(args.out, result)
                continue
            y0, y1 = counts[first, month], counts[last, month]
            comparison = {"years": [first, last], "month": month, "status": "running", "blocks": []}
            result["comparisons"].append(comparison)
            save(args.out, result)
            try:
                full = fit_pair(y0, y1, log_distance, eligible)
                comparison["pair_effects"] = full
                if not full["converged"]:
                    raise RuntimeError(f"full model did not converge: {full['reason']}")
                support, _ = restrict_margins(y0, y1, eligible)
                separate_early = fit_conditional(y0, log_distance, support)
                separate_late = fit_conditional(y1, log_distance, support)
                comparison["separate_year_common_support"] = {"early": separate_early, "late": separate_late,
                    "delta_gamma_later_minus_earlier": separate_late["gamma"] - separate_early["gamma"]}
                if not separate_early["converged"] or not separate_late["converged"]:
                    raise RuntimeError("separate-year comparator did not converge")
                positive_support = eligible & (y0 > 0) & (y1 > 0)
                positive = fit_pair(y0, y1, log_distance, positive_support)
                comparison["outcome_selected_both_positive_sensitivity"] = positive
                if not positive["converged"]:
                    raise RuntimeError("both-positive sensitivity did not converge")
                relaxed = fit_pair(expanded_counts[first, month], expanded_counts[last, month], log_distance, eligible)
                comparison["relaxed_missing_and_flex_sensitivity"] = relaxed
                if not relaxed["converged"]:
                    raise RuntimeError("relaxed-filter sensitivity did not converge")
                if args.all_zone:
                    all_early, all_late = all_counts[first, month], all_counts[last, month]
                    all_full = fit_pair(all_early, all_late, log_distance, eligible)
                    if not all_full["converged"]:
                        raise RuntimeError("all-zone sensitivity did not converge")
                    comparison["all_zone_sensitivity"] = all_full
                    # This outcome-defined support matches the strict sample's
                    # informative candidate pairs and is the same for every filter.
                    common_pairs = support & ((y0 + y1) > 0)
                    common_primary = fit_pair(y0, y1, log_distance, common_pairs)
                    common_relaxed = fit_pair(expanded_counts[first, month], expanded_counts[last, month],
                                              log_distance, common_pairs)
                    common_all = fit_pair(all_early, all_late, log_distance, common_pairs)
                    if not all(item["converged"] for item in (common_primary, common_relaxed, common_all)):
                        raise RuntimeError("common-pair selection sensitivity did not converge")
                    if abs(common_primary["delta_gamma_later_minus_earlier"] - full["delta_gamma_later_minus_earlier"]) > 1e-8:
                        raise RuntimeError("full and common-pair primary results disagree")
                    comparison["same_primary_informative_pairs"] = {"candidate_cells": int(common_pairs.sum()),
                        "definition": "primary common-margin support with positive primary flow in at least one year; selected from observed primary outcomes",
                        "primary": common_primary, "relaxed": common_relaxed, "all_zone": common_all}
                for block in range(8):
                    kept = eligible & (groups[:, None] != block)
                    fit = fit_pair(y0, y1, log_distance, kept)
                    fit_record = {"block": block, **fit,
                        "early_fraction_of_full_fit_trips_removed_including_margin_pruning": 1 - fit["early_trips_used"] / full["early_trips_used"],
                        "late_fraction_of_full_fit_trips_removed_including_margin_pruning": 1 - fit["late_trips_used"] / full["late_trips_used"]}
                    comparison["blocks"].append(fit_record)
                    save(args.out, result)
                    print(json.dumps({"event": "block", "years": [first, last], "month": month,
                                      "block": block, "delta": fit["delta_gamma_later_minus_earlier"],
                                      "converged": fit["converged"],
                                      "separation_checks": len(fit["separation_checks"]),
                                      "excluded": len(fit["separated_cells_excluded"])}), flush=True)
                    if not fit["converged"]:
                        raise RuntimeError(f"block {block} did not converge: {fit['reason']}")
                values = np.array([block["delta_gamma_later_minus_earlier"] for block in comparison["blocks"]])
                standard_error = float(np.sqrt(7 / 8 * np.sum((values - values.mean()) ** 2)))
                center = full["delta_gamma_later_minus_earlier"]
                critical = float(t.ppf(0.975, 7))
                comparison["jackknife"] = {"groups": 8, "se": standard_error, "t_critical_df_7": critical,
                    "t_interval_95": [center - critical * standard_error, center + critical * standard_error],
                    "minimum_leave_one_out": float(values.min()), "maximum_leave_one_out": float(values.max())}
                if args.all_zone:
                    sensitivities = [("relaxed", expanded_counts[first, month], expanded_counts[last, month], common_relaxed),
                                     ("all_zone", all_early, all_late, common_all)]
                    for name, early, late, model in sensitivities:
                        block_values = []
                        for block in range(8):
                            fit = fit_pair(early, late, log_distance, common_pairs & (groups[:, None] != block))
                            block_values.append({"block": block, **fit,
                                "early_fraction_of_full_fit_trips_removed_including_margin_pruning": 1 - fit["early_trips_used"] / model["early_trips_used"],
                                "late_fraction_of_full_fit_trips_removed_including_margin_pruning": 1 - fit["late_trips_used"] / model["late_trips_used"]})
                            comparison["same_primary_informative_pairs"][name + "_blocks"] = block_values
                            save(args.out, result)
                            if not fit["converged"]:
                                raise RuntimeError(f"{name} common-pair block {block} did not converge")
                        values = np.array([fit["delta_gamma_later_minus_earlier"] for fit in block_values])
                        error = float(np.sqrt(7 / 8 * np.sum((values - values.mean()) ** 2)))
                        estimate = model["delta_gamma_later_minus_earlier"]
                        comparison["same_primary_informative_pairs"][name + "_jackknife"] = {"groups": 8, "se": error,
                            "t_critical_df_7": critical, "t_interval_95": [estimate - critical * error, estimate + critical * error],
                            "minimum_leave_one_out": float(values.min()), "maximum_leave_one_out": float(values.max())}
                        print(json.dumps({"event": "same_pair_sensitivity", "name": name, "years": [first, last],
                                          "month": month, "delta": estimate, "jackknife_se": error}), flush=True)
                comparison["status"] = "complete"
                print(json.dumps({"event": "comparison", "years": [first, last], "month": month,
                                  "pair_delta": center, "separate_delta": comparison["separate_year_common_support"]["delta_gamma_later_minus_earlier"],
                                  "both_positive_delta": positive["delta_gamma_later_minus_earlier"],
                                  "relaxed_delta": relaxed["delta_gamma_later_minus_earlier"],
                                  "all_zone_delta": all_full["delta_gamma_later_minus_earlier"] if args.all_zone else None,
                                  "jackknife": comparison["jackknife"]}), flush=True)
            except Exception as exc:
                comparison["status"] = "failed"
                comparison["error"] = repr(exc)
                result["failures"].append({"stage": "comparison", "years": [first, last], "month": month, "error": repr(exc)})
                print(json.dumps({"event": "failure", "years": [first, last], "month": month, "error": repr(exc)}), file=sys.stderr, flush=True)
            save(args.out, result)
    result["status"] = "complete" if not result["failures"] else "completed_with_failures"
    save(args.out, result)
    if result["failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
