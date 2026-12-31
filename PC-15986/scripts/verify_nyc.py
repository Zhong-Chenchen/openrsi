#!/usr/bin/env python3
"""Re-read source records with Polars and check OLS via direct least squares."""
import csv
import datetime as dt
import json
from pathlib import Path
import geopandas as gpd
import numpy as np
import polars as pl
from scipy.optimize import minimize_scalar

ROOT = Path('.private/inputs')


def main():
    target = json.loads(Path('results/nyc_proxy.json').read_text())
    with open(ROOT / 'taxi_zone_lookup.csv', newline='') as f:
        valid = {int(r['LocationID']) for r in csv.DictReader(f)
                 if r['Borough'] in {'Bronx', 'Brooklyn', 'Manhattan', 'Queens', 'Staten Island'}}
    file = str((ROOT / 'taxi_zones.zip').resolve())
    shapes = gpd.read_file('zip://' + file + '!taxi_zones/taxi_zones.shp').to_crs(32618)
    points = {'centroid': shapes.geometry.centroid,
              'representative': shapes.geometry.representative_point()}
    n = max(266, max(valid)+1, int(shapes.LocationID.max())+1)
    pos = {}
    for key, gs in points.items():
        a = np.full((n, 2), np.nan)
        for location, geom in zip(shapes.LocationID, gs):
            a[int(location)] = [geom.x/1000, geom.y/1000]
        pos[key] = a
    frame = (pl.scan_parquet(str(ROOT / 'yellow_tripdata_2024-01.parquet'))
             .filter((pl.col('tpep_pickup_datetime') >= dt.datetime(2024, 1, 1)) &
                     (pl.col('tpep_pickup_datetime') < dt.datetime(2024, 2, 1)))
             .filter(pl.col('PULocationID').is_in(list(valid)) & pl.col('DOLocationID').is_in(list(valid)))
             .filter(pl.col('trip_distance').is_finite() & (pl.col('trip_distance') >= .5) &
                     (pl.col('trip_distance') <= 20.))
             .select('PULocationID', 'DOLocationID', 'trip_distance', 'tpep_pickup_datetime')
             .collect())
    pu = frame['PULocationID'].to_numpy().astype(int)
    do = frame['DOLocationID'].to_numpy().astype(int)
    miles = frame['trip_distance'].to_numpy()
    day = frame['tpep_pickup_datetime'].dt.day().to_numpy()
    assert len(frame) == target['audit']['baseline_rows']
    # Independent bounded-likelihood minimization, versus the main script's score root.
    logs = np.log(miles).sum()
    def nll(g):
        t = 1-g
        if abs(t) < 1e-9:
            z = np.log(40.)
        else:
            z = (20.**t - .5**t)/t
        return g*logs + len(miles)*np.log(z)
    gamma = float(minimize_scalar(nll, bounds=(-5, 8), method='bounded',
                                  options={'xatol': 2e-9}).x)
    assert abs(gamma-target['baseline_gamma_score_equation']) < 1e-6
    out = {'baseline_rows': len(frame), 'baseline_gamma_direct_likelihood': gamma, 'cases': {}}
    maxdiff = 0.
    for key in ('centroid', 'representative'):
        dxy = pos[key][pu] - pos[key][do]
        distance = np.sqrt(np.sum(dxy*dxy, axis=1))
        for lo in (2, 4):
            sel = (pu != do) & np.isfinite(distance) & (distance >= lo) & (distance <= 10.)
            saved = target['cases'][f'{key}_{lo}_to_10_km']
            info = {}
            for label, mask in [('development', day <= 21), ('holdout', day >= 22)]:
                use = sel & mask
                x = np.log(distance[use])
                y = np.log(miles[use]*1.609344)
                ab = np.linalg.lstsq(np.column_stack((np.ones(len(x)), x)), y, rcond=None)[0]
                assert len(x) == saved[label+'_records']
                delta = abs(float(ab[1])-saved[label+'_slope'])
                maxdiff = max(delta, maxdiff)
                info[label] = {'records': len(x), 'slope_direct_lstsq': float(ab[1]),
                               'absolute_difference': delta}
            out['cases'][f'{key}_{lo}_to_10_km'] = info
    assert maxdiff < 1e-9, maxdiff
    out['maximum_slope_difference'] = maxdiff
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
