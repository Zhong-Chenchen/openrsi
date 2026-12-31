#!/usr/bin/env python3
"""Compare two completed NYC LODESMap builds and a ten-draw bootstrap trial."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np


def read(directory, name):
    return json.loads((directory / name).read_text())


def digest(path):
    checksum = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            checksum.update(chunk)
    return checksum.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    baseline, candidate = args.baseline, args.candidate

    annual = [read(path, 'annual_lodesmap_ny.json') for path in (baseline, candidate)]
    annual_differences = []
    for group in ('64', '96'):
        old = annual[0]['groups'][group]['annual']
        new = annual[1]['groups'][group]['annual']
        if len(old) != 21 or len(new) != 21:
            raise ValueError('annual outputs must each contain 21 years')
        for first, second in zip(old, new):
            if first['year'] != second['year']:
                raise ValueError('annual years differ')
            for band in ('2_50_km', '1_10_mile'):
                x, y = first['bands'][band], second['bands'][band]
                annual_differences.extend((abs(x['gamma'] - y['gamma']),
                    abs(x['opportunity']['gamma'] - y['opportunity']['gamma'])))
                if first['year'] > 2002:
                    annual_differences.append(abs(x['directed_pair_change_vs_2002']
                                                  - y['directed_pair_change_vs_2002']))

    matrix_name = 'annual_lodesmap_ny_matrices.npz'
    with np.load(baseline / matrix_name, allow_pickle=False) as old, \
         np.load(candidate / matrix_name, allow_pickle=False) as new:
        if old.files != new.files:
            raise ValueError('matrix fields differ')
        matrix_differences = {key: float(np.max(np.abs(old[key] - new[key]))) for key in old.files}

    jack = [read(path, 'endpoint_lodesmap_jackknife.json') for path in (baseline, candidate)]
    jack_differences = []
    for group in ('64', '96'):
        for band in ('2_50_km', '1_10_mile'):
            for field in ('doubly_constrained_change', 'directed_pair_change', 'opportunity_change'):
                first = jack[0]['groups'][group][band]['paired_spatial_deletion'][field]
                second = jack[1]['groups'][group][band]['paired_spatial_deletion'][field]
                jack_differences.append(abs(first['jackknife_se'] - second['jackknife_se']))
                old = first['paired_delete_block_estimates']
                new = second['paired_delete_block_estimates']
                if len(old) != 8 or len(new) != 8:
                    raise ValueError('expected eight spatial deletion estimates')
                jack_differences.extend(abs(x - y) for x, y in zip(old, new))

    original = read(baseline, 'bootstrap_2002_2022_km_500.json')
    trial = read(candidate, 'bootstrap_2002_2022_km_10.json')
    if original['seed'] != trial['seed'] or len(trial['replicates']) != 10:
        raise ValueError('bootstrap seed or trial size differs')
    bootstrap_differences = []
    for first, second in zip(original['replicates'][:10], trial['replicates']):
        if first['block_draw'] != second['block_draw']:
            raise ValueError('bootstrap block draws differ')
        bootstrap_differences.extend(abs(first[key] - second[key])
                                     for key in ('od_change', 'pair_change', 'opportunity_change'))

    step = [read(path, 'opportunity_step_sensitivity.json') for path in (baseline, candidate)]
    old, new = [item['single_workgroup_omissions'] for item in step]
    if len(old) != 64 or len(new) != 64:
        raise ValueError('expected 64 workplace-group omissions')
    omission_differences = [abs(x['change'] - y['change']) for x, y in zip(old, new)]
    tract = [read(path, 'opportunity_step_group7.json') for path in (baseline, candidate)]
    if tract[0]['tracts'] != tract[1]['tracts'] or \
       tract[0]['target_home_group_jobs'] != tract[1]['target_home_group_jobs']:
        raise ValueError('target-tract counts differ')
    offset = [read(path, 'verify_offset_equivalence.json') for path in (baseline, candidate)]
    if len(offset[0]['records']) != 4 or len(offset[1]['records']) != 4:
        raise ValueError('expected four offset comparisons')
    offset_differences = [abs(x['offset_gamma'] - y['offset_gamma'])
                          for x, y in zip(offset[0]['records'], offset[1]['records'])]

    result = {'annual_comparisons': len(annual_differences),
              'annual_max_abs_difference': max(annual_differences),
              'matrix_original_sha256': digest(baseline / matrix_name),
              'matrix_rebuilt_sha256': digest(candidate / matrix_name),
              'matrix_array_max_abs_differences': matrix_differences,
              'jackknife_values_compared': len(jack_differences),
              'jackknife_max_abs_difference': max(jack_differences),
              'bootstrap_trial_draws': len(trial['replicates']),
              'bootstrap_trial_max_abs_difference': max(bootstrap_differences),
              'workgroup_omissions_compared': len(omission_differences),
              'omission_max_abs_difference': max(omission_differences),
              'target_tract_counts_identical': True,
              'offset_max_abs_difference': max(offset_differences)}
    differences = (annual_differences + jack_differences + bootstrap_differences
                   + omission_differences + offset_differences + list(matrix_differences.values()))
    if max(differences) > 1e-9:
        raise ValueError('reconstructed values differ by more than 1e-9')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
