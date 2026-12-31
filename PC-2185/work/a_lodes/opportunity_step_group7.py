#!/usr/bin/env python3
"""Locate the workplace tracts behind the largest omission sensitivity."""

from collections import Counter
from datetime import datetime, timezone
import json
import os
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from pyproj import Transformer

from annual_lodesmap_ny import geometry_models
from coarse_lodes_2019_2022 import WORK, file_sha256, opportunity_fit, prepare_geography

pa.set_cpu_count(1)
pa.set_io_thread_count(1)


def main():
    started = time.monotonic()
    path = WORK / 'annual_lodesmap_ny_matrices.npz'
    matrices = np.load(path, allow_pickle=False)
    tract_ids, _, _ = prepare_geography()
    labels = matrices['tract_group_64']
    home_group = dict(zip(tract_ids, labels))
    work_ids = [tract for tract, label in zip(tract_ids, labels) if label == 7]
    target_tract = '36047000900'
    homes = pa.array(tract_ids)
    workplaces = pa.array(work_ids)
    counts = {}
    target_home_groups = {}
    for year in (2014, 2015):
        totals = Counter()
        target_groups = np.zeros(64, dtype=np.int64)
        parquet = pq.ParquetFile(WORK / f'lodes-{year}-tract-h_geo-ny.parquet')
        for batch in parquet.iter_batches(batch_size=50_000,
                                          columns=['h_geo', 'w_geo', 'S000'],
                                          use_threads=False):
            home = batch.column('h_geo')
            work = batch.column('w_geo')
            jobs = batch.column('S000')
            keep = pc.and_(pc.is_in(home, value_set=homes),
                           pc.is_in(work, value_set=workplaces))
            for tract, count in zip(pc.filter(work, keep).to_pylist(),
                                    pc.filter(jobs, keep).to_pylist()):
                totals[tract] += count
            target = pc.and_(keep, pc.equal(work, target_tract))
            for tract, count in zip(pc.filter(home, target).to_pylist(),
                                    pc.filter(jobs, target).to_pylist()):
                target_groups[home_group[tract]] += count
        position = int(np.flatnonzero(matrices['years'] == year)[0])
        expected = int(matrices['flows_64'][position, :, 7].sum())
        if sum(totals.values()) != expected:
            raise ValueError(f'{year}: group total does not match the saved matrix')
        if target_groups.sum() != totals[target_tract]:
            raise ValueError(f'{year}: target tract total does not match the home groups')
        counts[year] = totals
        target_home_groups[year] = target_groups

    tracts = [{'geoid': tract, 'jobs_2014': counts[2014][tract],
               'jobs_2015': counts[2015][tract],
               'change': counts[2015][tract] - counts[2014][tract]}
              for tract in work_ids]
    tracts.sort(key=lambda row: row['change'])
    center = matrices['centers_64'][7]
    lon, lat = Transformer.from_crs(2263, 4326, always_xy=True).transform(*center)
    mask, log_distance = geometry_models(matrices['centers_64'])['2_50_km']
    original_gamma = []
    omitted_gamma = []
    for year in (2014, 2015):
        position = int(np.flatnonzero(matrices['years'] == year)[0])
        flows = matrices['flows_64'][position].copy()
        exposure = matrices['resident_jobs_64'][position]
        original_gamma.append(opportunity_fit(flows, exposure, log_distance, mask)['gamma'])
        flows[:, 7] -= target_home_groups[year]
        if np.any(flows < 0):
            raise ValueError(f'{year}: tract jobs exceed workplace-group jobs')
        omitted_gamma.append(opportunity_fit(flows, exposure, log_distance, mask)['gamma'])
    result = {'time_utc': datetime.now(timezone.utc).isoformat(), 'workgroup': 7,
              'matrix_sha256': file_sha256(path), 'tracts': tracts,
              'group_center_lon_lat': [lon, lat],
              'county_tract_counts': dict(Counter(x[:5] for x in work_ids)),
              'jobs_2014': sum(counts[2014].values()),
              'jobs_2015': sum(counts[2015].values()),
              'target_tract': target_tract,
              'target_home_group_jobs': {str(y): a.tolist() for y, a in target_home_groups.items()},
              'gamma_before_omission': original_gamma,
              'gamma_after_target_omission': omitted_gamma,
              'change_before_omission': original_gamma[1] - original_gamma[0],
              'change_after_target_omission': omitted_gamma[1] - omitted_gamma[0],
              'elapsed_seconds': time.monotonic() - started,
              'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (WORK / 'opportunity_step_group7.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in ('workgroup', 'group_center_lon_lat',
                     'county_tract_counts', 'jobs_2014', 'jobs_2015',
                     'change_before_omission', 'change_after_target_omission',
                     'elapsed_seconds', 'peak_rss_kib')}, indent=2))
    print('largest tract decreases', json.dumps(tracts[:5], indent=2))


if __name__ == '__main__':
    main()
