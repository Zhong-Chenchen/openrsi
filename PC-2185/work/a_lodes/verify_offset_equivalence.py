#!/usr/bin/env python3
"""Check separable exposure-offset invariance in a doubly constrained fit."""

from datetime import datetime, timezone
import json
import os
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np
from scipy.optimize import root
from scipy.special import logsumexp

from annual_lodesmap_ny import geometry_models
from coarse_lodes_2019_2022 import WORK, conditional_destination_fit, file_sha256


def offset_fit(counts, exposure, log_distance, mask):
    n = counts.shape[0]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), n))
    free = destination < n - 1
    design[np.arange(len(origin))[free], destination[free]] = 1
    design[:, -1] = -log_distance[mask]
    fixed_offset = np.log(exposure[origin]) + np.log(exposure[destination])
    observed = counts[mask].astype(float)
    total = observed.sum()
    locations = [np.flatnonzero(origin == i) for i in range(n)]

    def evaluate(theta):
        gradient = np.zeros(n)
        hessian = np.zeros((n, n))
        for indices in locations:
            z = design[indices]
            y = observed[indices]
            eta = z @ theta + fixed_offset[indices]
            probability = np.exp(eta - logsumexp(eta))
            mean = probability @ z
            gradient += y.sum() * mean - y @ z
            hessian += y.sum() * ((z.T * probability) @ z - np.outer(mean, mean))
        return gradient / total, hessian / total

    initial = np.zeros(n)
    initial[:-1] = -np.log(exposure[:-1] / exposure[-1])
    result = root(lambda theta: evaluate(theta)[0], initial,
                  jac=lambda theta: evaluate(theta)[1], method='hybr',
                  options={'xtol': 1e-11, 'maxfev': 500})
    gradient = float(np.max(np.abs(evaluate(result.x)[0])))
    if gradient > 1e-9:
        raise RuntimeError(f'offset fit gradient too large: {gradient}')
    return float(result.x[-1]), gradient, bool(result.success)


def main():
    started = time.monotonic()
    path = WORK / 'annual_lodesmap_ny_matrices.npz'
    data = np.load(path, allow_pickle=False)
    windows = geometry_models(data['centers_64'])
    records = []
    for year in (2002, 2022):
        pos = int(np.flatnonzero(data['years'] == year)[0])
        counts = data['flows_64'][pos]
        exposure = data['resident_jobs_64'][pos].astype(float)
        if np.any(exposure <= 0):
            raise ValueError('positive exposure is required')
        for name, (mask, log_distance) in windows.items():
            baseline, g0, ok0 = conditional_destination_fit(counts, log_distance, mask)
            offset, g1, ok1 = offset_fit(counts, exposure, log_distance, mask)
            difference = offset - baseline
            if abs(difference) > 1e-8:
                raise ArithmeticError(f'offset changed the fitted exponent: {difference}')
            records.append({'year': year, 'band': name, 'baseline_gamma': baseline,
                            'offset_gamma': offset, 'difference': difference,
                            'gradients': [g0, g1], 'solver_success': [ok0, ok1]})
    result = {'time_utc': datetime.now(timezone.utc).isoformat(),
              'matrix_sha256': file_sha256(path), 'records': records,
              'elapsed_seconds': time.monotonic() - started,
              'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (WORK / 'verify_offset_equivalence.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
