#!/usr/bin/env python3
"""Retrieve the fixed LODESMap inputs and verify them against the saved manifest."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess

os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import pyarrow as pa
import pyarrow.parquet as pq

pa.set_cpu_count(1)
pa.set_io_thread_count(1)
WORK = Path(__file__).resolve().parent
REQUIRED = {'h_geo', 'w_geo', 'S000', 'SA01', 'SA02', 'SA03',
            'SE01', 'SE02', 'SE03', 'SI01', 'SI02', 'SI03'}


def verify(path, record):
    if path.stat().st_size != record['bytes']:
        raise ValueError(f'{path.name}: file size does not match the saved manifest')
    digest = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != record['sha256']:
        raise ValueError(f'{path.name}: SHA-256 does not match the saved manifest')
    parquet = pq.ParquetFile(path)
    if not REQUIRED.issubset(parquet.schema_arrow.names):
        raise ValueError(f'{path.name}: unexpected Parquet schema')
    if parquet.metadata.num_rows != record['rows']:
        raise ValueError(f'{path.name}: row count does not match the saved manifest')


def main():
    records = json.loads((WORK / 'lodesmap_inputs.json').read_text())
    for record in records:
        path = WORK / record['filename']
        if not path.exists():
            part = path.with_suffix(path.suffix + '.part')
            command = ['curl', '-fsSL', '--retry', '2', '--retry-delay', '1',
                       '--connect-timeout', '8', '--max-time', '120',
                       '--max-filesize', str(record['bytes']), '--continue-at', '-',
                       '-o', str(part), record['url']]
            subprocess.run(command, check=True)
            verify(part, record)
            part.replace(path)
        else:
            verify(path, record)
        print(path.name, 'verified', record['bytes'], record['rows'], flush=True)


if __name__ == '__main__':
    main()
