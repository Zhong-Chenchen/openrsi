#!/usr/bin/env python3
"""Origin/destination fixed-effect gravity fits for NYC TLC trips.

For each January file, this script forms the complete set of taxi-zone pairs whose
static zone-centroid distance is 1--10 miles.  Observed trip counts are zero-filled
for pairs with no trips.  A Poisson gravity model

    E[Y_ij] = exp(alpha_i + delta_j - gamma log(distance_ij))

is fitted by iterative proportional fitting for the origin and destination margins,
then a one-dimensional profile score for gamma.  This is a conditional association
estimate for a mobility proxy.  It does not identify resident-to-resident contact
probabilities or an internet causal effect.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.optimize import brentq

RMIN_MILES = 1.0
RMAX_MILES = 10.0
EXCLUDED_ZONES = {1, 132, 138}


def zone_centroids(path: Path) -> tuple[np.ndarray, np.ndarray]:
    g = gpd.read_file(path).to_crs(2263)
    g = g[g["LocationID"].between(2, 263) & ~g["LocationID"].isin(EXCLUDED_ZONES)]
    # EPSG:2263 is US survey feet. Convert centroid distances to miles.
    c = g.geometry.centroid
    ids = g["LocationID"].astype(int).to_numpy()
    order = np.argsort(ids)
    x = c.x.to_numpy()[order] / 5280.0
    y = c.y.to_numpy()[order] / 5280.0
    return ids[order], np.column_stack([x, y])


def distance_grid(coords: np.ndarray) -> np.ndarray:
    dx = coords[:, None, 0] - coords[None, :, 0]
    dy = coords[:, None, 1] - coords[None, :, 1]
    return np.hypot(dx, dy)


def load_day_counts(path: Path, ids: np.ndarray, distances: np.ndarray, expected_year: int,
                    expected_month: int = 1, sample: str = "filtered") -> tuple[np.ndarray, np.ndarray]:
    cols = ["tpep_pickup_datetime", "passenger_count", "RatecodeID",
            "PULocationID", "DOLocationID", "payment_type"]
    tab = pq.read_table(path, columns=cols, use_threads=False)
    df = tab.to_pandas(date_as_object=False, use_threads=False)
    dt = pd.to_datetime(df["tpep_pickup_datetime"], errors="coerce")
    mask = (
        dt.dt.year.eq(expected_year) & dt.dt.month.eq(expected_month)
        & df["PULocationID"].isin(ids) & df["DOLocationID"].isin(ids)
    )
    if sample in {"filtered", "filtered_plus_flex", "flex_only"}:
        regular = (df["passenger_count"].between(1, 4, inclusive="both")
                   & df["RatecodeID"].eq(1) & df["payment_type"].isin([1, 2]))
        flex_missing = (df["passenger_count"].isna() & df["RatecodeID"].isna()
                        & df["payment_type"].eq(0))
        if sample == "filtered":
            mask &= regular
        elif sample == "filtered_plus_flex":
            mask &= regular | flex_missing
        else:
            mask &= flex_missing
    elif sample != "all_zone_trips":
        raise ValueError(f"unknown sample: {sample}")
    d = df.loc[mask, ["PULocationID", "DOLocationID"]].astype(int)
    if d.empty:
        return np.zeros((0, len(ids), len(ids)), dtype=np.int64), np.empty(0, dtype=object)
    pos = {int(z): i for i, z in enumerate(ids)}
    ii = d["PULocationID"].map(pos).to_numpy()
    jj = d["DOLocationID"].map(pos).to_numpy()
    keep = (distances[ii, jj] >= RMIN_MILES) & (distances[ii, jj] <= RMAX_MILES)
    d = d.loc[keep]
    days = dt.loc[d.index].dt.date.to_numpy()
    day_values, day_index = np.unique(days, return_inverse=True)
    arr = np.zeros((len(day_values), len(ids), len(ids)), dtype=np.int64)
    np.add.at(arr, (day_index, d["PULocationID"].map(pos).to_numpy(), d["DOLocationID"].map(pos).to_numpy()), 1)
    return arr, day_values


def ipf_expected(counts: np.ndarray, logd: np.ndarray, gamma: float, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    row = counts.sum(axis=1)
    col = counts.sum(axis=0)
    active_i = row > 0
    active_j = col > 0
    # Active submatrix still contains all zero-flow pairs between active margins.
    y = counts[np.ix_(active_i, active_j)]
    ld = logd[np.ix_(active_i, active_j)]
    m = mask[np.ix_(active_i, active_j)]
    w = np.exp(-gamma * ld) * m
    r = row[active_i].astype(float)
    c = col[active_j].astype(float)
    u = np.ones(len(r), dtype=float)
    v = np.ones(len(c), dtype=float)
    for _ in range(500):
        den_r = w @ v
        u_new = np.divide(r, den_r, out=np.zeros_like(r), where=den_r > 0)
        den_c = w.T @ u_new
        v_new = np.divide(c, den_c, out=np.zeros_like(c), where=den_c > 0)
        if np.max(np.abs(u_new - u) / (1 + u)) < 1e-9 and np.max(np.abs(v_new - v) / (1 + v)) < 1e-9:
            u, v = u_new, v_new
            break
        u, v = u_new, v_new
    lam = u[:, None] * w * v[None, :]
    out = np.zeros_like(ld, dtype=float)
    out[m] = lam[m]
    return out, y, ld, m


def fit_gamma(counts: np.ndarray, distances: np.ndarray) -> tuple[float, float]:
    mask = (distances >= RMIN_MILES) & (distances <= RMAX_MILES)
    logd = np.where(mask, np.log(np.maximum(distances, 1e-12)), 0.0)
    obs = counts[mask]
    if obs.sum() <= 0:
        raise ValueError("no OD trips in distance range")
    target = float(np.sum(obs * logd[mask]))

    def score(gamma: float) -> float:
        lam, _, ld, m = ipf_expected(counts, logd, gamma, mask)
        return float(np.sum(lam * ld) - target)

    lo, hi = -3.0, 8.0
    slo, shi = score(lo), score(hi)
    if slo * shi > 0:
        raise RuntimeError(f"profile score not bracketed: {slo} {shi}")
    g = float(brentq(score, lo, hi, xtol=1e-8))
    h = 1e-3
    curvature = (score(g + h) - score(g - h)) / (2 * h)
    # score = E_gamma[log d] - observed log d decreases with gamma.
    se = float(1.0 / math.sqrt(-curvature)) if curvature < 0 else float("nan")
    return g, se


def main() -> None:
    global RMIN_MILES, RMAX_MILES
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    ap.add_argument("--zones", type=Path, default=Path("data/geo/taxi_zones/taxi_zones.shp"))
    ap.add_argument("--out", type=Path, default=Path("results/od_gamma.json"))
    ap.add_argument("--rmin", type=float, default=RMIN_MILES)
    ap.add_argument("--rmax", type=float, default=RMAX_MILES)
    ap.add_argument("--months", nargs="+", type=int, default=[1], help="months to include, default 1")
    ap.add_argument("--years", nargs="+", type=int, default=list(range(2019, 2026)))
    ap.add_argument("--sample", choices=["filtered", "filtered_plus_flex", "flex_only",
                                         "all_zone_trips"], default="filtered")
    args = ap.parse_args()
    RMIN_MILES, RMAX_MILES = args.rmin, args.rmax
    ids, coords = zone_centroids(args.zones)
    dist = distance_grid(coords)
    all_records = []
    for year in sorted(set(args.years)):
        for month in sorted(set(args.months)):
            path = args.raw_dir / f"yellow_tripdata_{year}-{month:02d}.parquet"
            if not path.exists():
                raise FileNotFoundError(f"required input missing: {path}")
            pq.ParquetFile(path).metadata
            day_counts, days = load_day_counts(path, ids, dist, year, month, args.sample)
            counts = day_counts.sum(axis=0)
            gamma, se = fit_gamma(counts, dist)
            active_cells = ((dist >= RMIN_MILES) & (dist <= RMAX_MILES)
                            & (counts.sum(axis=1)[:, None] > 0)
                            & (counts.sum(axis=0)[None, :] > 0))
            rec = {"year": year, "month": month, "n_days": int(len(days)),
                   "n_trips_in_range": int(counts.sum()),
                   "n_active_origins": int((counts.sum(axis=1) > 0).sum()),
                   "n_active_destinations": int((counts.sum(axis=0) > 0).sum()),
                   "n_od_cells_in_range": int(active_cells.sum()),
                   "n_zero_flow_cells_in_range": int((active_cells & (counts == 0)).sum()),
                   "gamma_mle": gamma, "profile_se": se, "sample": args.sample,
                   "distance_miles": [RMIN_MILES, RMAX_MILES],
                   "zones": "TLC LocationID 2..263 excluding EWR(1), JFK(132), LGA(138)",
                   "model": "Poisson OD counts with origin and destination fixed effects; all active OD cells including zero counts"}
            all_records.append(rec)
            print(json.dumps(rec, sort_keys=True), flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"records": all_records, "source": "NYC TLC yellow trip records"}, indent=2) + "\n")


if __name__ == "__main__":
    main()
