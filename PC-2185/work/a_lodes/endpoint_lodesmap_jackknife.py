#!/usr/bin/env python3
"""Paired geographic deletions for the full 2002–2022 interval."""

from datetime import datetime, timezone
import json
import os
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
import numpy as np

from coarse_lodes_2019_2022 import WORK, file_sha256, fit_models


def main():
    started = time.monotonic()
    matrix_path = WORK / 'annual_lodesmap_ny_matrices.npz'
    data = np.load(matrix_path, allow_pickle=False)
    annual = json.loads((WORK / 'annual_lodesmap_ny.json').read_text())
    if list(data['years']) != list(range(2002, 2023)):
        raise ValueError('unexpected fixed-year series')
    output = {'started_utc': datetime.now(timezone.utc).isoformat(),
              'matrix_sha256': file_sha256(matrix_path), 'years': [2002, 2022],
              'groups': {}}
    for n in (64, 96):
        y = data[f'flows_{n}'][[0, -1]]
        resident = data[f'resident_jobs_{n}'][[0, -1]]
        centers = data[f'centers_{n}']
        group = {}
        for name, low, high, unit in (('2_50_km', 2, 50, 'km'),
                                       ('1_10_mile', 1, 10, 'mile')):
            result = fit_models(y, resident, centers, low, high, unit, True)
            estimate = result['estimate']
            previous = annual['groups'][str(n)]['summary'][name]
            checks = [estimate['gamma_change'] - previous['od_gamma_2002_to_2022'],
                      estimate['opportunity_gamma_change'] - previous['opportunity_gamma_2002_to_2022'],
                      estimate['directed_pair_model']['delta_gamma_later_minus_earlier']
                      - previous['directed_pair_change_2002_to_2022']]
            if max(abs(value) for value in checks) > 1e-8:
                raise ValueError(f'{n}, {name}: endpoint estimates disagree with annual series')
            result['difference_from_annual_full_fit'] = checks
            group[name] = result
            print('completed', n, name, 'seconds', round(time.monotonic() - started, 2), flush=True)
        output['groups'][str(n)] = group
    output['elapsed_seconds'] = time.monotonic() - started
    output['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    output['completed_utc'] = datetime.now(timezone.utc).isoformat()
    (WORK / 'endpoint_lodesmap_jackknife.json').write_text(json.dumps(output, indent=2) + '\n')
    print('complete', round(output['elapsed_seconds'], 2), 'peak_rss_kib', output['peak_rss_kib'])


if __name__ == '__main__':
    main()
