#!/usr/bin/env python3
"""Paired spatial-block bootstrap of two locally aggregated NYC years."""

import argparse
from datetime import datetime, timezone
import json
import os
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np
from scipy.sparse.linalg import MatrixRankWarning

from coarse_lodes_2019_2022 import WORK, deletion_blocks, file_sha256, fit_models


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--replicates', type=int, required=True)
    parser.add_argument('--seed', type=int, default=2185)
    parser.add_argument('--band', choices=['km', 'mile'], default='km')
    parser.add_argument('--early', type=int, default=2002)
    parser.add_argument('--late', type=int, default=2022)
    args = parser.parse_args()
    if args.replicates < 1:
        raise ValueError('replicate count must be positive')
    started = time.monotonic()
    path = WORK / 'annual_lodesmap_ny_matrices.npz'
    data = np.load(path, allow_pickle=False)
    years = data['years']
    if args.early >= args.late or args.early not in years or args.late not in years:
        raise ValueError('requested years must be present and in chronological order')
    selected = [int(np.flatnonzero(years == year)[0]) for year in (args.early, args.late)]
    original = data['flows_64'][selected]
    resident = data['resident_jobs_64'][selected]
    centers = data['centers_64']
    blocks = deletion_blocks(centers)
    if len(blocks) != 8 or any(len(block) != 8 for block in blocks):
        raise ValueError('bootstrap expects eight fixed blocks of eight groups')
    bounds = (2, 50) if args.band == 'km' else (1, 10)
    rng = np.random.default_rng(args.seed)
    output = {
        'time_started_utc': datetime.now(timezone.utc).isoformat(),
        'matrix_file': str(path), 'matrix_sha256': file_sha256(path),
        'years': [args.early, args.late], 'groups': 64, 'distance_band': list(bounds),
        'distance_unit': args.band, 'seed': args.seed,
        'requested_successful_replicates': args.replicates,
        'method': 'eight spatial blocks sampled with replacement in both years; '
                  'replicate groups on both residential and workplace axes',
        'blocks': [x.tolist() for x in blocks], 'replicates': [], 'failures': [],
    }
    target = WORK / f'bootstrap_{args.early}_{args.late}_{args.band}_{args.replicates}.json'
    attempts = 0
    while len(output['replicates']) < args.replicates:
        attempts += 1
        if attempts > 2 * args.replicates + 20:
            raise RuntimeError('too many failed bootstrap fits')
        draw = rng.integers(0, len(blocks), size=len(blocks))
        indices = np.concatenate([blocks[x] for x in draw])
        sample_y = original[:, indices][:, :, indices]
        sample_resident = resident[:, indices]
        sample_centers = centers[indices]
        try:
            fit = fit_models(sample_y, sample_resident, sample_centers,
                             bounds[0], bounds[1], args.band, False)['estimate']
            output['replicates'].append({
                'attempt': attempts, 'block_draw': draw.tolist(),
                'od_change': fit['gamma_change'],
                'pair_change': fit['directed_pair_model']['delta_gamma_later_minus_earlier'],
                'opportunity_change': fit['opportunity_gamma_change'],
                'pair_separated_cells': len(fit['directed_pair_model']['separated_cells_excluded']),
                'pair_margin_pruning_rounds': fit['directed_pair_model']['margin_pruning_rounds'],
            })
        except (ArithmeticError, RuntimeError, ValueError, np.linalg.LinAlgError, MatrixRankWarning) as exc:
            output['failures'].append({'attempt': attempts, 'block_draw': draw.tolist(),
                                       'error': str(exc)})
        if attempts % 10 == 0 or len(output['replicates']) == args.replicates:
            output['attempts'] = attempts
            output['elapsed_seconds'] = time.monotonic() - started
            output['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            target.write_text(json.dumps(output, indent=2) + '\n')
            print('successful', len(output['replicates']), 'failed', len(output['failures']),
                  'elapsed_seconds', round(output['elapsed_seconds'], 2), flush=True)
    summaries = {}
    for key in ('od_change', 'pair_change', 'opportunity_change'):
        values = np.asarray([record[key] for record in output['replicates']])
        summaries[key] = {'mean': float(values.mean()), 'std': float(values.std(ddof=1)),
                          'percentile_2_5_50_97_5': np.percentile(values, [2.5, 50, 97.5]).tolist()}
    output['summaries'] = summaries
    output['completed_utc'] = datetime.now(timezone.utc).isoformat()
    target.write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    main()
