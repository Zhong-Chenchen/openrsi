#!/usr/bin/env python3
"""Identify NYC tract codes missing from the fixed geometry."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

pa.set_cpu_count(1)
pa.set_io_thread_count(1)
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work/a_lodes'
CITY = pa.array(['36005', '36047', '36061', '36081', '36085'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('year', type=int)
    year = parser.parse_args().year
    geo = json.loads((ROOT / '.cache/opportunity_nyc_tracts_2020_simplified.geojson').read_text())
    ids = pa.array([f['properties']['geoid'] for f in geo['features']])
    source = pq.ParquetFile(WORK / f'lodes-{year}-tract-h_geo-ny.parquet')
    total_h = Counter()
    internal_h = Counter()
    internal_w = Counter()
    examples = []
    for batch in source.iter_batches(batch_size=50_000, columns=['h_geo', 'w_geo', 'S000'], use_threads=False):
        d = {name: batch.column(i) for i, name in enumerate(batch.schema.names)}
        home, work, jobs = d['h_geo'], d['w_geo'], d['S000']
        home_city = pc.is_in(pc.utf8_slice_codeunits(home, 0, 5), value_set=CITY)
        work_city = pc.is_in(pc.utf8_slice_codeunits(work, 0, 5), value_set=CITY)
        missing_h = pc.and_(home_city, pc.invert(pc.is_in(home, value_set=ids)))
        missing_w = pc.and_(work_city, pc.invert(pc.is_in(work, value_set=ids)))
        selected = pc.or_(missing_h, pc.and_(home_city, missing_w))
        chunk = pa.record_batch([pc.filter(home, selected), pc.filter(work, selected),
                                 pc.filter(jobs, selected), pc.filter(missing_h, selected),
                                 pc.filter(missing_w, selected), pc.filter(work_city, selected)],
                                names=['home', 'work', 'jobs', 'missing_home',
                                       'missing_work', 'work_in_city'])
        for row in chunk.to_pylist():
            if row['missing_home']:
                total_h[row['home']] += row['jobs']
                if row['work_in_city']:
                    internal_h[row['home']] += row['jobs']
            if row['missing_work']:
                internal_w[row['work']] += row['jobs']
            if len(examples) < 10:
                examples.append(row)
    result = {'year': year, 'home_jobs_by_missing_tract': dict(total_h),
              'internal_jobs_by_missing_home_tract': dict(internal_h),
              'internal_jobs_by_missing_work_tract': dict(internal_w), 'examples': examples}
    (WORK / f'unmapped_tracts_{year}.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
