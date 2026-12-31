#!/usr/bin/env python3
"""Fixed-support annual NYC JT00 models on locally saved LODESMap files."""

from datetime import datetime, timezone
import json
import os
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np

from coarse_lodes_2019_2022 import (
    GEOMETRY, WORK, US_SURVEY_FOOT_METERS, conditional_destination_fit,
    file_sha256, fit_pair, group_centers, grouped_flows, make_groups,
    opportunity_fit, prepare_geography,
)
from independent_audit import fit_conditional

YEARS = tuple(range(2002, 2023))
BANDS = (('2_50_km', 2, 50, 'km'), ('1_10_mile', 1, 10, 'mile'))


def geometry_models(centers):
    feet = np.linalg.norm(centers[:, None, :] - centers[None, :, :], axis=2)
    models = {}
    for name, low, high, unit in BANDS:
        distances = feet * US_SURVEY_FOOT_METERS / 1000 if unit == 'km' else feet / 5280
        mask = (distances >= low) & (distances <= high)
        if not np.all(mask.any(axis=0)) or not np.all(mask.any(axis=1)):
            raise ValueError('distance support leaves a group without an eligible partner')
        models[name] = (mask, np.log(np.where(distances > 0, distances, 1)))
    return models


def save_progress(result):
    temporary = WORK / 'annual_lodesmap_ny.partial.json'
    temporary.write_text(json.dumps(result, indent=2) + '\n')
    temporary.replace(WORK / 'annual_lodesmap_ny.json')


def main():
    started = time.monotonic()
    manifest = json.loads((WORK / 'lodesmap_inputs.json').read_text())
    ny_home = [record for record in manifest if record['state'] == 'ny'
               and record['origin'] == 'h_geo']
    manifest_by_year = {record['year']: record for record in ny_home}
    if len(ny_home) != len(YEARS) or set(manifest_by_year) != set(YEARS):
        raise ValueError('incomplete or duplicated NY residence-state series')
    pilot = json.loads((WORK / 'coarse_lodes_2019_2022_point.json').read_text())
    tract_ids, coordinates, area = prepare_geography()
    labels = {n: make_groups(coordinates, n) for n in (64, 96)}
    centers = {n: group_centers(labels[n], coordinates, area) for n in labels}
    windows = {n: geometry_models(centers[n]) for n in labels}
    for n in labels:
        previous = pilot['groups'][str(n)]
        if tract_ids != previous['tract_ids'] or labels[n].tolist() != previous['tract_group']:
            raise ValueError(f'{n} groups do not match the fixed pilot grouping')
        if not np.allclose(centers[n], previous['center_us_survey_feet'], rtol=0, atol=1e-7):
            raise ValueError(f'{n} group centers do not match the fixed pilot grouping')

    output = {
        'time_started_utc': datetime.now(timezone.utc).isoformat(),
        'source': 'LODESMap 2020-tract NY resident-state JT00 all covered jobs',
        'years_requested': YEARS, 'baseline_for_pair_model': 2002,
        'fixed_tract_geometry': str(GEOMETRY), 'geometry_sha256': file_sha256(GEOMETRY),
        'groups': {str(n): {'annual': []} for n in labels},
        'file_manifest': [],
    }
    all_flows = {n: [] for n in labels}
    all_exposures = {n: [] for n in labels}
    first_year = {}
    for year in YEARS:
        path = WORK / f'lodes-{year}-tract-h_geo-ny.parquet'
        if file_sha256(path) != manifest_by_year[year]['sha256']:
            raise ValueError(f'{year} local input hash differs from the saved download manifest')
        exclusion = {}
        matrices, resident = grouped_flows(path, tract_ids, labels,
                                           allow_unmapped=True, exclusion_report=exclusion)
        output['file_manifest'].append({'year': year, 'bytes': path.stat().st_size,
                                        'sha256': manifest_by_year[year]['sha256']})
        for n in labels:
            matrix, exposure = matrices[n], resident[n]
            all_flows[n].append(matrix)
            all_exposures[n].append(exposure)
            if year == 2002:
                first_year[n] = matrix
            record = {'year': year, 'city_internal_jobs': int(matrix.sum()),
                      'resident_jobs_all_represented_work_states': int(exposure.sum()),
                      'within_group_jobs': int(np.trace(matrix)),
                      'unmapped_geometry_exclusions': exclusion, 'bands': {}}
            for name, _, _, _ in BANDS:
                mask, x = windows[n][name]
                method = 'conditional root'
                try:
                    g, gradient, solver_success = conditional_destination_fit(matrix, x, mask)
                except RuntimeError as exc:
                    alternate = fit_conditional(matrix, x, mask)
                    if not alternate['converged']:
                        raise RuntimeError(f'{year}, {n}, {name}: both solvers failed') from exc
                    g = alternate['gamma']
                    gradient = alternate['max_absolute_gradient_per_trip']
                    solver_success = alternate['converged']
                    method = 'conditional Newton fallback'
                opportunity = opportunity_fit(matrix, exposure, x, mask)
                entry = {'eligible_directed_cells': int(mask.sum()),
                         'positive_directed_cells': int(np.count_nonzero(matrix[mask])),
                         'jobs_in_band': int(matrix[mask].sum()),
                         'gamma': g, 'normalized_gradient': gradient,
                         'solver_success': solver_success, 'solver_method': method,
                         'opportunity': opportunity}
                if year > 2002:
                    pair = fit_pair(first_year[n], matrix, x, mask)
                    if not pair['converged']:
                        raise RuntimeError(f'{n}, {year}, {name}: pair fit did not converge')
                    entry['directed_pair_change_vs_2002'] = pair['delta_gamma_later_minus_earlier']
                    entry['directed_pair_diagnostics'] = {
                        'converged': pair['converged'],
                        'gradient': pair['max_absolute_normalized_gradient'],
                        'zero_both': pair['zero_both_periods_cells'],
                        'separated_cells_excluded': len(pair['separated_cells_excluded']),
                        'margin_pruning_rounds': pair['margin_pruning_rounds'],
                    }
                if year in (2019, 2022):
                    index = 0 if year == 2019 else 1
                    position = 0 if name == '2_50_km' else 1
                    existing = pilot['groups'][str(n)]['models'][position]['estimate']
                    if abs(g - existing['gamma_by_year'][index]) > 1e-9:
                        raise ValueError(f'{n}, {year}, {name}: pilot OD fit differs')
                    if abs(opportunity['gamma'] - existing['opportunity_by_year'][index]['gamma']) > 1e-9:
                        raise ValueError(f'{n}, {year}, {name}: pilot opportunity fit differs')
                record['bands'][name] = entry
            output['groups'][str(n)]['annual'].append(record)
        output['elapsed_seconds_so_far'] = time.monotonic() - started
        save_progress(output)
        print(year, 'completed', 'elapsed_seconds', round(time.monotonic() - started, 2), flush=True)

    for n in labels:
        records = output['groups'][str(n)]['annual']
        summaries = {}
        for name, _, _, _ in BANDS:
            x = np.asarray(YEARS, dtype=float)
            gamma = np.array([r['bands'][name]['gamma'] for r in records])
            opp = np.array([r['bands'][name]['opportunity']['gamma'] for r in records])
            summaries[name] = {
                'od_gamma_2002_to_2022': float(gamma[-1] - gamma[0]),
                'od_gamma_ols_slope_per_year': float(np.polyfit(x, gamma, 1)[0]),
                'opportunity_gamma_2002_to_2022': float(opp[-1] - opp[0]),
                'opportunity_gamma_ols_slope_per_year': float(np.polyfit(x, opp, 1)[0]),
                'directed_pair_change_2002_to_2022': records[-1]['bands'][name]['directed_pair_change_vs_2002'],
            }
        output['groups'][str(n)]['summary'] = summaries
    arrays = {}
    for n in labels:
        arrays[f'flows_{n}'] = np.stack(all_flows[n])
        arrays[f'resident_jobs_{n}'] = np.stack(all_exposures[n])
        arrays[f'centers_{n}'] = centers[n]
        arrays[f'tract_group_{n}'] = labels[n]
    np.savez_compressed(WORK / 'annual_lodesmap_ny_matrices.npz', years=np.array(YEARS), **arrays)
    output['grouped_matrices_sha256'] = file_sha256(WORK / 'annual_lodesmap_ny_matrices.npz')
    output['elapsed_seconds'] = time.monotonic() - started
    output['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    output['completed_utc'] = datetime.now(timezone.utc).isoformat()
    save_progress(output)
    print('complete', output['elapsed_seconds'], 'peak_rss_kib', output['peak_rss_kib'], flush=True)


if __name__ == '__main__':
    main()
