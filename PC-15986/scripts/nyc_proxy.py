#!/usr/bin/env python3
"""Metered taxi trip length versus two independently defined zone-point proxies."""
import csv
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.optimize import brentq

ROOT = Path('.private/inputs')
COLS = ['tpep_pickup_datetime', 'trip_distance', 'PULocationID', 'DOLocationID']
BOROUGHS = {'Bronx', 'Brooklyn', 'Manhattan', 'Queens', 'Staten Island'}
SEED = 1598602
CASES = [('centroid', 2.), ('centroid', 4.), ('representative', 2.), ('representative', 4.)]
FIELDS = ['n', 'sx', 'sy', 'sxx', 'sxy', 'syy']


def point_tables():
    path = (ROOT / 'taxi_zones.zip').resolve()
    shapes = gpd.read_file('zip://' + str(path) + '!taxi_zones/taxi_zones.shp').to_crs(32618)
    lookup = pd.read_csv(ROOT / 'taxi_zone_lookup.csv')
    allowed = set(lookup.loc[lookup.Borough.isin(BOROUGHS), 'LocationID'].astype(int))
    size = max(int(lookup.LocationID.max()), int(shapes.LocationID.max())) + 1
    output = {}
    for method in ('centroid', 'representative'):
        points = shapes.geometry.centroid if method == 'centroid' else shapes.geometry.representative_point()
        xy = np.full((size, 2), np.nan)
        xy[shapes.LocationID.to_numpy(dtype=int), :] = np.column_stack((points.x, points.y)) / 1000.
        output[method] = xy
    mask = np.array([i in allowed for i in range(size)])
    return output, mask


def group_moments(day, x, y):
    a = np.zeros((31, 6), dtype=float)
    for j, values in enumerate([np.ones(len(x)), x, y, x*x, x*y, y*y]):
        a[:, j] = np.bincount(day-1, weights=values, minlength=31)[:31]
    return a


def fit(m):
    n, sx, sy, sxx, sxy, syy = np.asarray(m, float).sum(axis=0)
    b = (sxy-sx*sy/n)/(sxx-sx*sx/n)
    a = (sy-b*sx)/n
    return float(a), float(b)


def error(m, a, b):
    n, sx, sy, sxx, sxy, syy = np.asarray(m, float).sum(axis=0)
    mean = (sy-a*n-b*sx)/n
    sse = syy - 2*a*sy - 2*b*sxy + a*a*n + 2*a*b*sx + b*b*sxx
    return float(mean), float(np.sqrt(max(0., sse/n)))


def gamma_from_mean_log(observed):
    # E_gamma[log R] for density proportional to R^-gamma on [0.5,20].
    a, b = 0.5, 20.
    def expected(g):
        t = 1-g
        if abs(t) < 1e-7:
            return (np.log(a)+np.log(b))/2
        aa, bb = a**t, b**t
        return (bb*np.log(b)-aa*np.log(a))/(bb-aa)-1/t
    return float(brentq(lambda g: expected(g)-observed, -5, 8))


def main():
    tables, borough_ok = point_tables()
    cases = {case: np.zeros((31, 6), dtype=float) for case in CASES}
    daily_base = np.zeros((31, 3), float)  # count, sum(log(miles)), sum(miles)
    audit = {'rows': 0, 'in_month': 0, 'five_borough_od': 0, 'baseline_rows': 0}
    pf = pq.ParquetFile(ROOT / 'yellow_tripdata_2024-01.parquet')
    for batch in pf.iter_batches(columns=COLS, batch_size=250000, use_threads=False):
        f = batch.to_pandas(use_threads=False)
        audit['rows'] += len(f)
        t = f.tpep_pickup_datetime
        month = (t >= pd.Timestamp('2024-01-01')) & (t < pd.Timestamp('2024-02-01'))
        audit['in_month'] += int(month.sum())
        pu = f.PULocationID.fillna(-1).to_numpy(dtype=int)
        do = f.DOLocationID.fillna(-1).to_numpy(dtype=int)
        okid = (pu >= 0) & (pu < len(borough_ok)) & (do >= 0) & (do < len(borough_ok))
        safe_pu = np.where(okid, pu, 0)
        safe_do = np.where(okid, do, 0)
        od = month.to_numpy() & okid & borough_ok[safe_pu] & borough_ok[safe_do]
        audit['five_borough_od'] += int(od.sum())
        miles = f.trip_distance.to_numpy(dtype=float)
        base = od & np.isfinite(miles) & (miles >= .5) & (miles <= 20.)
        audit['baseline_rows'] += int(base.sum())
        day = t.dt.day.fillna(0).to_numpy(dtype=int)
        for k, vals in enumerate([np.ones(base.sum()), np.log(miles[base]), miles[base]]):
            daily_base[:, k] += np.bincount(day[base]-1, weights=vals, minlength=31)[:31]
        for method, lo in CASES:
            xy = tables[method]
            delta = xy[safe_pu] - xy[safe_do]
            d = np.hypot(delta[:, 0], delta[:, 1])
            keep = base & (pu != do) & np.isfinite(d) & (d >= lo) & (d <= 10.)
            x = np.log(d[keep])
            y = np.log(miles[keep] * 1.609344)
            cases[(method, lo)] += group_moments(day[keep], x, y)
    rng = np.random.default_rng(SEED)
    result = {'seed': SEED, 'bootstrap_replicates': 2000, 'audit': audit,
              'baseline_gamma_score_equation': gamma_from_mean_log(daily_base[:, 1].sum()/daily_base[:, 0].sum()),
              'baseline_mean_trip_miles': float(daily_base[:, 2].sum()/daily_base[:, 0].sum()),
              'cases': {}}
    with open('results/nyc_day_moments.csv', 'w', newline='') as out:
        w = csv.writer(out)
        w.writerow(['method', 'lower_km', 'day'] + FIELDS)
        for (method, lo), rows in cases.items():
            for i, row in enumerate(rows):
                w.writerow([method, lo, i+1] + list(row))
    for case, rows in cases.items():
        train, test = rows[:21], rows[21:]
        a, b = fit(train)
        at, bt = fit(test)
        bias, rmse = error(test, a, b)
        boot = np.empty((2000, 3))
        for i in range(len(boot)):
            tr = train[rng.integers(0, len(train), len(train))]
            te = test[rng.integers(0, len(test), len(test))]
            _, boot[i, 0] = fit(tr)
            _, boot[i, 1] = fit(te)
            boot[i, 2] = boot[i, 1]-boot[i, 0]
        q = np.quantile(boot, [.025, .975], axis=0)
        result['cases'][f'{case[0]}_{int(case[1])}_to_10_km'] = {
            'development_records': int(train[:, 0].sum()), 'holdout_records': int(test[:, 0].sum()),
            'development_log_intercept': a, 'development_slope': b,
            'holdout_log_intercept': at, 'holdout_slope': bt,
            'holdout_minus_development_slope': bt-b,
            'development_day_bootstrap_95': q[:, 0].tolist(),
            'holdout_day_bootstrap_95': q[:, 1].tolist(),
            'difference_day_bootstrap_95': q[:, 2].tolist(),
            'holdout_prediction_mean_log_error': bias, 'holdout_prediction_log_rmse': rmse}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
