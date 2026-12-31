#!/usr/bin/env python3
"""Explore fixed NYC tract groups in two LODESMap JT00 cross-sections."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import sys
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import geopandas as gpd
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from scipy.optimize import brentq
from scipy.special import logsumexp

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work/a_lodes'
GEOMETRY = ROOT / '.cache/opportunity_nyc_tracts_2020_simplified.geojson'
sys.path.insert(0, str(ROOT / 'src'))
from pair_effects import fit_pair
from independent_audit import fit_conditional
from verify_london_independent import conditional_destination_fit

pa.set_cpu_count(1)
pa.set_io_thread_count(1)
COUNTIES = pa.array(['36005', '36047', '36061', '36081', '36085'])
YEARS = (2019, 2022)
US_SURVEY_FOOT_METERS = 1200 / 3937


def file_sha256(path):
    digest = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def split_group(group, coordinates):
    axis = int(np.argmax(np.ptp(coordinates[group], axis=0)))
    order = group[np.argsort(coordinates[group, axis], kind='stable')]
    return np.array_split(order, 2)


def make_groups(coordinates, count):
    groups = [np.arange(len(coordinates))]
    for _ in range(6):
        groups = [piece for group in groups for piece in split_group(group, coordinates)]
    if count == 96:
        spatial_extent = [float(np.max(np.ptp(coordinates[group], axis=0))) for group in groups]
        selected = set(np.argsort(-np.asarray(spatial_extent), kind='stable')[:32])
        groups = [piece for index, group in enumerate(groups)
                  for piece in (split_group(group, coordinates) if index in selected else [group])]
    labels = np.empty(len(coordinates), dtype=np.int16)
    for index, group in enumerate(groups):
        labels[group] = index
    if len(groups) != count or any(len(group) == 0 for group in groups):
        raise ValueError('invalid geographic grouping')
    return labels


def prepare_geography():
    frame = gpd.read_file(GEOMETRY).sort_values('geoid').reset_index(drop=True)
    if frame.crs is None or not frame['geoid'].is_unique:
        raise ValueError('geography needs a unique tract ID and CRS')
    frame = frame.to_crs(2263)
    if (frame.geometry.is_empty | ~frame.geometry.is_valid).any():
        raise ValueError('invalid NYC geometry')
    centroids = frame.geometry.centroid
    coordinates = np.column_stack((centroids.x.to_numpy(), centroids.y.to_numpy()))
    area = frame.geometry.area.to_numpy()
    if np.any(area <= 0):
        raise ValueError('nonpositive tract area')
    ids = frame['geoid'].astype(str).tolist()
    return ids, coordinates, area


def group_centers(labels, coordinates, area):
    size = int(labels.max()) + 1
    denominator = np.bincount(labels, weights=area, minlength=size)
    return np.column_stack([
        np.bincount(labels, weights=area * coordinates[:, axis], minlength=size) / denominator
        for axis in (0, 1)
    ])


def grouped_flows(path, tract_ids, labels_by_count, *, allow_unmapped=False, exclusion_report=None):
    index = pa.array(tract_ids)
    matrix = {n: np.zeros((n, n), dtype=np.int64) for n in labels_by_count}
    resident_jobs = {n: np.zeros(n, dtype=np.int64) for n in labels_by_count}
    unknown_home_jobs = 0
    unknown_city_pair_jobs = 0
    unknown_home_tracts = Counter()
    unknown_work_tracts = Counter()
    for batch in pq.ParquetFile(path).iter_batches(batch_size=50_000,
                                                  columns=['h_geo', 'w_geo', 'S000'],
                                                  use_threads=False):
        data = {name: batch.column(i) for i, name in enumerate(batch.schema.names)}
        home, work, jobs = data['h_geo'], data['w_geo'], data['S000']
        if home.null_count or work.null_count or jobs.null_count:
            raise ValueError('null core field in residence-state OD file')
        if pc.any(pc.not_equal(pc.utf8_slice_codeunits(home, 0, 2), '36')).as_py():
            raise ValueError('non-NY residence in NY residence-state OD file')
        if pc.any(pc.less_equal(jobs, 0)).as_py():
            raise ValueError('nonpositive S000 in OD file')
        h_city = pc.is_in(pc.utf8_slice_codeunits(home, 0, 5), value_set=COUNTIES)
        w_city = pc.is_in(pc.utf8_slice_codeunits(work, 0, 5), value_set=COUNTIES)
        h_index = pc.index_in(pc.filter(home, h_city), value_set=index)
        h_jobs = pc.filter(jobs, h_city)
        h_names = pc.filter(home, h_city)
        known_h = pc.is_valid(h_index)
        unknown_home_jobs += int(pc.sum(pc.filter(h_jobs, pc.invert(known_h))).as_py() or 0)
        if h_index.null_count:
            for tract, value in zip(pc.filter(h_names, pc.invert(known_h)).to_pylist(),
                                    pc.filter(h_jobs, pc.invert(known_h)).to_pylist()):
                unknown_home_tracts[tract] += value
        h_indices = pc.filter(h_index, known_h).to_numpy(zero_copy_only=False)
        h_counts = pc.filter(h_jobs, known_h).to_numpy(zero_copy_only=False)
        for n, labels in labels_by_count.items():
            np.add.at(resident_jobs[n], labels[h_indices], h_counts)

        internal = pc.and_(h_city, w_city)
        h_index = pc.index_in(pc.filter(home, internal), value_set=index)
        w_index = pc.index_in(pc.filter(work, internal), value_set=index)
        internal_jobs = pc.filter(jobs, internal)
        known = pc.and_(pc.is_valid(h_index), pc.is_valid(w_index))
        unknown_city_pair_jobs += int(pc.sum(pc.filter(internal_jobs, pc.invert(known))).as_py() or 0)
        if w_index.null_count:
            work_names = pc.filter(work, internal)
            for tract, value in zip(pc.filter(work_names, pc.is_null(w_index)).to_pylist(),
                                    pc.filter(internal_jobs, pc.is_null(w_index)).to_pylist()):
                unknown_work_tracts[tract] += value
        hi = pc.filter(h_index, known).to_numpy(zero_copy_only=False)
        wi = pc.filter(w_index, known).to_numpy(zero_copy_only=False)
        values = pc.filter(internal_jobs, known).to_numpy(zero_copy_only=False)
        for n, labels in labels_by_count.items():
            np.add.at(matrix[n], (labels[hi], labels[wi]), values)
    if (unknown_home_jobs or unknown_city_pair_jobs) and not allow_unmapped:
        raise ValueError(f'unmapped jobs: home={unknown_home_jobs} city pairs={unknown_city_pair_jobs}')
    if exclusion_report is not None:
        exclusion_report.update({'resident_jobs_without_geometry': unknown_home_jobs,
                                 'city_internal_jobs_without_either_geometry': unknown_city_pair_jobs,
                                 'resident_jobs_by_missing_tract': dict(unknown_home_tracts),
                                 'internal_work_jobs_by_missing_tract': dict(unknown_work_tracts)})
    return matrix, resident_jobs


def opportunity_fit(matrix, exposures, log_distance, mask):
    i, j = np.where(np.triu(mask, k=1))
    observed = (matrix @ matrix.T)[i, j].astype(float)
    exposure = exposures[i].astype(float) * exposures[j].astype(float)
    if np.any(exposure <= 0) or observed.sum() <= 0:
        raise ValueError('zero opportunity exposure or outcome')
    x = log_distance[i, j]
    observed_mean = float(np.dot(observed, x) / observed.sum())
    log_exposure = np.log(exposure)

    def score(gamma):
        w = log_exposure - gamma * x
        return float(np.dot(np.exp(w - logsumexp(w)), x) - observed_mean)

    gamma = float(brentq(score, -25, 25, xtol=1e-11))
    return {'gamma': gamma, 'pairs': len(i),
            'observed_combinations': int(observed.sum()),
            'exposure_combinations': float(exposure.sum()),
            'outcome_zero_pairs': int(np.count_nonzero(observed == 0))}


def deletion_blocks(centers):
    blocks = [np.arange(len(centers))]
    for axis in (0, 1, 0):
        blocks = [piece for block in blocks
                  for piece in np.array_split(block[np.argsort(centers[block, axis], kind='stable')], 2)]
    return blocks


def fit_models(y, resident_jobs, centers, low, high, metric, jackknife):
    distances_ft = np.linalg.norm(centers[:, None, :] - centers[None, :, :], axis=2)
    distances = distances_ft * US_SURVEY_FOOT_METERS / 1000 if metric == 'km' else distances_ft / 5280
    mask = (distances >= low) & (distances <= high)
    log_distance = np.log(np.where(distances > 0, distances, 1))
    if not np.all(mask.any(axis=0)) or not np.all(mask.any(axis=1)):
        raise ValueError('geographic support leaves a group without an eligible partner')

    def estimate(indices):
        selected_mask = mask[np.ix_(indices, indices)]
        selected_x = log_distance[np.ix_(indices, indices)]
        selected_y = y[:, indices][:, :, indices]
        gamma = []
        diagnostics = []
        for counts in selected_y:
            method = 'conditional root'
            try:
                value, gradient, success = conditional_destination_fit(counts, selected_x, selected_mask)
            except RuntimeError as exc:
                alternate = fit_conditional(counts, selected_x, selected_mask)
                if (not alternate['converged'] or alternate['n_origins'] != len(indices)
                        or alternate['n_destinations'] != len(indices)):
                    raise RuntimeError('conditional root and fixed-support Newton fit failed') from exc
                value, gradient, success = (alternate['gamma'],
                                            alternate['max_absolute_gradient_per_trip'],
                                            alternate['converged'])
                method = 'conditional Newton fallback'
            gamma.append(value)
            diagnostics.append({'normalized_gradient': gradient, 'optimizer_success': success,
                                'solver_method': method})
        pair = fit_pair(selected_y[0], selected_y[1], selected_x, selected_mask)
        if not pair['converged']:
            raise RuntimeError('directed-pair model did not converge')
        opportunity = [opportunity_fit(selected_y[t], resident_jobs[t][indices], selected_x, selected_mask)
                       for t in range(2)]
        return {'gamma_by_year': gamma, 'gamma_change': gamma[1] - gamma[0],
                'gamma_diagnostics': diagnostics, 'directed_pair_model': pair,
                'opportunity_by_year': opportunity,
                'opportunity_gamma_change': opportunity[1]['gamma'] - opportunity[0]['gamma']}

    indices = np.arange(y.shape[1])
    result = {'range': [low, high], 'unit': metric, 'eligible_directed_cells': int(mask.sum()),
              'jobs_in_band': [int(y[t][mask].sum()) for t in range(2)],
              'zero_cells': [int(np.count_nonzero(y[t][mask] == 0)) for t in range(2)],
              'estimate': estimate(indices)}
    if jackknife:
        blocks = deletion_blocks(centers)
        replicates = [estimate(np.setdiff1d(indices, block)) for block in blocks]
        out = {}
        fields = {
            'doubly_constrained_change': lambda r: r['gamma_change'],
            'directed_pair_change': lambda r: r['directed_pair_model']['delta_gamma_later_minus_earlier'],
            'opportunity_change': lambda r: r['opportunity_gamma_change'],
        }
        for name, get_value in fields.items():
            values = np.array([get_value(record) for record in replicates])
            out[name] = {'paired_delete_block_estimates': values.tolist(),
                         'jackknife_se': float(np.sqrt((len(values) - 1) * np.mean((values - values.mean()) ** 2)))}
        result['deletion_blocks'] = [block.tolist() for block in blocks]
        result['paired_spatial_deletion'] = out
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--jackknife', action='store_true')
    args = parser.parse_args()
    started = time.monotonic()
    ids, coordinates, area = prepare_geography()
    labels = {n: make_groups(coordinates, n) for n in (64, 96)}
    flows = {}
    weights = {}
    inputs = {}
    for year in YEARS:
        path = WORK / f'lodes-{year}-tract-h_geo-ny.parquet'
        flows[year], weights[year] = grouped_flows(path, ids, labels)
        baseline = json.loads((WORK / f'validate_lodesmap_{year}.json').read_text())['results']['ny_home']
        for n in labels:
            if (int(flows[year][n].sum()) != baseline['nyc_internal_jobs'] or
                    int(weights[year][n].sum()) != baseline['nyc_home_jobs']):
                raise ValueError(f'{year}, {n} groups: aggregation lost jobs')
        inputs[str(year)] = {'file': str(path), 'bytes': path.stat().st_size,
                             'sha256': file_sha256(path)}

    output = {'time_utc': datetime.now(timezone.utc).isoformat(),
              'years': YEARS, 'input': inputs, 'geometry': str(GEOMETRY),
              'geometry_sha256': file_sha256(GEOMETRY),
              'source': 'LODESMap, JT00 all jobs, NY resident state files, 2020 tracts',
              'groups': {}, 'jackknife_requested': args.jackknife}
    for n in labels:
        centers = group_centers(labels[n], coordinates, area)
        y = np.stack([flows[year][n] for year in YEARS])
        resident = np.stack([weights[year][n] for year in YEARS])
        record = {'tract_ids': ids, 'tract_group': labels[n].tolist(),
                  'center_us_survey_feet': centers.tolist(),
                  'tracts_per_group': np.bincount(labels[n], minlength=n).tolist(),
                  'city_internal_jobs': [int(q.sum()) for q in y],
                  'resident_jobs_all_represented_work_states': [int(q.sum()) for q in resident],
                  'within_group_jobs': [int(np.trace(q)) for q in y], 'models': []}
        for low, high, metric in ((2, 50, 'km'), (1, 10, 'mile')):
            record['models'].append(fit_models(y, resident, centers, low, high, metric, args.jackknife))
            print('completed', n, metric, 'elapsed', round(time.monotonic() - started, 2), flush=True)
        output['groups'][str(n)] = record
    output['elapsed_seconds'] = time.monotonic() - started
    output['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    suffix = 'jackknife' if args.jackknife else 'point'
    (WORK / f'coarse_lodes_2019_2022_{suffix}.json').write_text(json.dumps(output, indent=2) + '\n')
    print('elapsed_seconds', output['elapsed_seconds'], 'peak_rss_kib', output['peak_rss_kib'])


if __name__ == '__main__':
    main()
