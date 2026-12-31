#!/usr/bin/env python3
"""Record the failed 2010 fixed-effects fit and its active margins."""

import json
import os
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
import numpy as np
from scipy.optimize import brentq

from annual_lodesmap_ny import geometry_models
from coarse_lodes_2019_2022 import (WORK, conditional_destination_fit, group_centers,
                                   grouped_flows, make_groups, prepare_geography)
from independent_audit import fit_conditional
from od_gravity import ipf_expected


def main():
    started = time.monotonic()
    ids, coords, area = prepare_geography()
    labels = {n: make_groups(coords, n) for n in (64, 96)}
    exclusions = {}
    flows, resident = grouped_flows(WORK / 'lodes-2010-tract-h_geo-ny.parquet',
                                    ids, labels, allow_unmapped=True,
                                    exclusion_report=exclusions)
    output = {'year': 2010, 'exclusions': exclusions, 'models': []}
    for n in labels:
        centers = group_centers(labels[n], coords, area)
        for name, (mask, logd) in geometry_models(centers).items():
            counts = np.where(mask, flows[n], 0)
            rows, cols = counts.sum(axis=1), counts.sum(axis=0)
            result = {'groups': n, 'band': name, 'jobs_in_band': int(counts.sum()),
                      'resident_jobs': int(resident[n].sum()),
                      'zero_origin_indices': np.flatnonzero(rows == 0).tolist(),
                      'zero_destination_indices': np.flatnonzero(cols == 0).tolist(),
                      'min_origin': int(rows.min()), 'max_origin': int(rows.max()),
                      'min_destination': int(cols.min()), 'max_destination': int(cols.max()),
                      'zero_cells': int(np.count_nonzero(flows[n][mask] == 0))}
            try:
                gamma, gradient, success = conditional_destination_fit(flows[n], logd, mask)
                result.update(gamma=gamma, gradient=gradient, solver_success=success)
            except (RuntimeError, ValueError) as exc:
                result['error'] = str(exc)
                alternate = fit_conditional(flows[n], logd, mask)
                result['conditional_newton'] = alternate

                def score(gamma):
                    expected, _, ld, eligible = ipf_expected(counts, logd, gamma, mask)
                    return float(np.sum(expected[eligible] * ld[eligible]) - np.sum(counts * logd))

                gamma_ipf = float(brentq(score, -5, 8, xtol=1e-10))
                expected, _, _, _ = ipf_expected(counts, logd, gamma_ipf, mask)
                result['ipf'] = {'gamma': gamma_ipf, 'score': score(gamma_ipf),
                                 'max_row_margin_abs_error': float(np.max(np.abs(expected.sum(axis=1) - rows))),
                                 'max_col_margin_abs_error': float(np.max(np.abs(expected.sum(axis=0) - cols))),
                                 'difference_from_newton': gamma_ipf - alternate['gamma']}
            output['models'].append(result)
            print(json.dumps(result), flush=True)
    output['elapsed_seconds'] = time.monotonic() - started
    (WORK / 'diagnose_2010.json').write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    main()
