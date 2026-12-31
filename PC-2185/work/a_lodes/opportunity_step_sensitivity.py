#!/usr/bin/env python3
"""Explore the observed 2014–2015 opportunity change by workplace group."""

from datetime import datetime, timezone
import json
import os
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np

from annual_lodesmap_ny import geometry_models
from coarse_lodes_2019_2022 import WORK, file_sha256, opportunity_fit


def main():
    started = time.monotonic()
    path = WORK / 'annual_lodesmap_ny_matrices.npz'
    data = np.load(path, allow_pickle=False)
    years = data['years']
    group_flows = data['flows_64']
    resident = data['resident_jobs_64']
    mask, logd = geometry_models(data['centers_64'])['2_50_km']
    positions = [int(np.flatnonzero(years == year)[0]) for year in (2014, 2015)]
    y = group_flows[positions]
    exposures = resident[positions]
    baseline = [opportunity_fit(y[t], exposures[t], logd, mask)['gamma'] for t in range(2)]
    baseline_change = baseline[1] - baseline[0]
    totals = y.sum(axis=1)
    result = {'time_utc': datetime.now(timezone.utc).isoformat(),
              'matrix_sha256': file_sha256(path), 'years': [2014, 2015],
              'groups': 64, 'distance_km': [2, 50],
              'baseline_gamma': baseline, 'baseline_change': baseline_change,
              'single_workgroup_omissions': []}
    for k in range(64):
        reduced = y.copy()
        reduced[:, :, k] = 0
        fits = [opportunity_fit(reduced[t], exposures[t], logd, mask)['gamma'] for t in range(2)]
        change = fits[1] - fits[0]
        result['single_workgroup_omissions'].append({
            'workgroup': k, 'jobs_2014': int(totals[0, k]),
            'jobs_2015': int(totals[1, k]), 'gamma_2014': fits[0], 'gamma_2015': fits[1],
            'change': change, 'change_minus_baseline': change - baseline_change,
        })
    result['elapsed_seconds'] = time.monotonic() - started
    result['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (WORK / 'opportunity_step_sensitivity.json').write_text(json.dumps(result, indent=2) + '\n')
    ranked = sorted(result['single_workgroup_omissions'],
                    key=lambda row: abs(row['change_minus_baseline']), reverse=True)
    print(json.dumps({'baseline_change': baseline_change, 'most_influential': ranked[:5],
                      'elapsed_seconds': result['elapsed_seconds'],
                      'peak_rss_kib': result['peak_rss_kib']}, indent=2))


if __name__ == '__main__':
    main()
