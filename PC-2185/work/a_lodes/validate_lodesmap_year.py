#!/usr/bin/env python3
"""Single-threaded checks on static LODESMap state Parquet files."""

import argparse
from datetime import datetime, timezone
from hashlib import md5, sha256
import json
import os
from pathlib import Path
import re
import resource
import time

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'work/a_lodes'
GEOMETRY = ROOT / '.cache/opportunity_nyc_tracts_2020_simplified.geojson'
CITY_COUNTIES = pa.array(['36005', '36047', '36061', '36081', '36085'])
SEGMENTS = {'age': ('SA01', 'SA02', 'SA03'),
            'earnings': ('SE01', 'SE02', 'SE03'),
            'industry': ('SI01', 'SI02', 'SI03')}
FILES = [('ny_home', 'ny', 'h_geo'), ('ny_work', 'ny', 'w_geo'),
         ('il_home', 'il', 'h_geo')]
STATE_FIPS = {'ny': '36', 'il': '17'}


def hashes(path):
    digest_sha256 = sha256()
    digest_md5 = md5()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest_sha256.update(chunk)
            digest_md5.update(chunk)
    return digest_sha256.hexdigest(), digest_md5.hexdigest()


def count(mask):
    return int(pc.sum(pc.cast(mask, pa.int64())).as_py() or 0)


def sum_where(values, mask):
    return int(pc.sum(pc.filter(values, mask)).as_py() or 0)


def inspect(name, state, origin, year, tract_ids):
    path = WORK / f'lodes-{year}-tract-{origin}-{state}.parquet'
    header_suffix = {'ny_home': 'home', 'ny_work': 'work', 'il_home': 'home'}[name]
    header = WORK / f'lodesmap_{state}_{year}_{header_suffix}_head.txt'
    if year == 2019 and header_suffix == 'home':
        header = WORK / f'lodesmap_{state}_{year}_head.txt'
    header_text = header.read_text()
    expected_etag = re.search(r'(?im)^etag:\s*"([^"]+)"', header_text).group(1)
    expected_bytes = int(re.search(r'(?im)^content-length:\s*(\d+)', header_text).group(1))
    digest_sha256, digest_md5 = hashes(path)
    if path.stat().st_size != expected_bytes:
        raise ValueError(f'{name}: file size does not match observed HTTP Content-Length')
    etag_is_md5 = '-' not in expected_etag
    if etag_is_md5 and digest_md5 != expected_etag:
        raise ValueError(f'{name}: file MD5 does not match the observed server ETag')
    source = pq.ParquetFile(path)
    columns = ['h_geo', 'w_geo', 'S000'] + [column for group in SEGMENTS.values() for column in group]
    missing_columns = set(columns) - set(source.schema_arrow.names)
    if missing_columns:
        raise ValueError(f'{name}: missing columns {sorted(missing_columns)}')

    output = {
        'file': str(path), 'bytes': path.stat().st_size, 'sha256': digest_sha256,
        'md5': digest_md5, 'head_etag': expected_etag, 'etag_is_md5': etag_is_md5,
        'parquet_rows': source.metadata.num_rows,
        'parquet_row_groups': source.metadata.num_row_groups,
        'year_from_file_path': year, 'source_type': 'JT00 all jobs',
        'null_rows': 0, 'negative_s000_rows': 0, 'zero_s000_rows': 0,
        'wrong_state_prefix_rows': 0, 'cross_state_rows': 0,
        'cross_state_jobs': 0, 'all_jobs': 0,
        'segment_mismatch_rows': {key: 0 for key in SEGMENTS},
    }
    matrix = None
    if state == 'ny':
        output.update(nyc_home_rows=0, nyc_home_jobs=0,
                      nyc_internal_rows=0, nyc_internal_jobs=0,
                      nyc_internal_unmapped_rows=0, nyc_internal_unmapped_jobs=0,
                      sample_nyc_internal=[])
        matrix = np.zeros((len(tract_ids), len(tract_ids)), dtype=np.int64)

    for batch in source.iter_batches(batch_size=50_000, columns=columns, use_threads=False):
        data = {name: batch.column(i) for i, name in enumerate(batch.schema.names)}
        home, work, jobs = data['h_geo'], data['w_geo'], data['S000']
        null_mask = pc.or_kleene(pc.or_kleene(pc.is_null(home), pc.is_null(work)), pc.is_null(jobs))
        output['null_rows'] += count(null_mask)
        if count(null_mask):
            raise ValueError(f'{name}: nulls in core columns')
        output['all_jobs'] += int(pc.sum(jobs).as_py() or 0)
        output['negative_s000_rows'] += count(pc.less(jobs, 0))
        output['zero_s000_rows'] += count(pc.equal(jobs, 0))
        expected_geo = data[origin]
        output['wrong_state_prefix_rows'] += count(pc.not_equal(pc.utf8_slice_codeunits(expected_geo, 0, 2), STATE_FIPS[state]))
        cross_state = pc.not_equal(pc.utf8_slice_codeunits(home, 0, 2), pc.utf8_slice_codeunits(work, 0, 2))
        output['cross_state_rows'] += count(cross_state)
        output['cross_state_jobs'] += sum_where(jobs, cross_state)
        for category, segment in SEGMENTS.items():
            a, b, c = [pc.cast(data[col], pa.int64()) for col in segment]
            total = pc.add(pc.add(a, b), c)
            output['segment_mismatch_rows'][category] += count(pc.not_equal(total, jobs))

        if state != 'ny':
            continue
        home_city = pc.is_in(pc.utf8_slice_codeunits(home, 0, 5), value_set=CITY_COUNTIES)
        work_city = pc.is_in(pc.utf8_slice_codeunits(work, 0, 5), value_set=CITY_COUNTIES)
        internal = pc.and_(home_city, work_city)
        output['nyc_home_rows'] += count(home_city)
        output['nyc_home_jobs'] += sum_where(jobs, home_city)
        output['nyc_internal_rows'] += count(internal)
        output['nyc_internal_jobs'] += sum_where(jobs, internal)

        city_home = pc.filter(home, internal)
        city_work = pc.filter(work, internal)
        city_jobs = pc.filter(jobs, internal)
        home_index = pc.index_in(city_home, value_set=tract_ids)
        work_index = pc.index_in(city_work, value_set=tract_ids)
        mapped = pc.and_(pc.is_valid(home_index), pc.is_valid(work_index))
        unmapped = pc.invert(mapped)
        output['nyc_internal_unmapped_rows'] += count(unmapped)
        output['nyc_internal_unmapped_jobs'] += sum_where(city_jobs, unmapped)
        hi = pc.filter(home_index, mapped).to_numpy(zero_copy_only=False)
        wi = pc.filter(work_index, mapped).to_numpy(zero_copy_only=False)
        values = pc.filter(city_jobs, mapped).to_numpy(zero_copy_only=False)
        np.add.at(matrix, (hi, wi), values)
        if len(output['sample_nyc_internal']) < 5:
            sample = pa.record_batch([city_home, city_work, city_jobs], names=['home', 'work', 'jobs']).to_pylist()
            output['sample_nyc_internal'].extend(sample[:5 - len(output['sample_nyc_internal'])])

    if output['null_rows'] or output['negative_s000_rows'] or output['wrong_state_prefix_rows']:
        raise ValueError(f'{name}: invalid core records')
    return output, matrix


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', type=int, required=True, choices=[2019, 2022])
    year = parser.parse_args().year
    started = time.monotonic()
    geometry_bytes = GEOMETRY.read_bytes()
    geometry = json.loads(geometry_bytes)
    values = sorted({f['properties']['geoid'] for f in geometry['features']})
    if len(values) != len(geometry['features']):
        raise ValueError('duplicate tract IDs in geometry')
    tract_ids = pa.array(values)
    results = {}
    matrices = {}
    for name, state, origin in FILES:
        results[name], matrix = inspect(name, state, origin, year, tract_ids)
        if matrix is not None:
            matrices[name] = matrix
        print(name, 'validated rows', results[name]['parquet_rows'], flush=True)
    left, right = matrices['ny_home'], matrices['ny_work']
    difference = left - right
    bad = np.argwhere(difference != 0)
    crosscheck = {
        'mapped_tracts': len(values),
        'geometry_sha256': sha256(geometry_bytes).hexdigest(),
        'matrix_cells': int(left.size),
        'nonzero_home_matrix_cells': int(np.count_nonzero(left)),
        'nonzero_work_matrix_cells': int(np.count_nonzero(right)),
        'different_cells': int(len(bad)),
        'total_absolute_difference': int(np.abs(difference).sum()),
        'examples': [{'home': values[i], 'work': values[j],
                      'home_file_jobs': int(left[i, j]), 'work_file_jobs': int(right[i, j])}
                     for i, j in bad[:10]],
    }
    output = {
        'time_utc': datetime.now(timezone.utc).isoformat(),
        'method': 'one-thread streamed local parquet validation',
        'geometry': str(GEOMETRY), 'results': results,
        'nyc_tract_matrix_crosscheck': crosscheck,
        'elapsed_seconds': time.monotonic() - started,
        'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    (WORK / f'validate_lodesmap_{year}.json').write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps({'crosscheck': crosscheck,
                      'elapsed_seconds': output['elapsed_seconds'],
                      'peak_rss_kib': output['peak_rss_kib']}, indent=2))


if __name__ == '__main__':
    main()
