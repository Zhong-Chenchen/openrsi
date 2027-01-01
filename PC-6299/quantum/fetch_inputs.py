#!/usr/bin/env python3
"""Download and verify public RODARE input tables, or verify local copies."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen


RECORDS = (
    ('pimc-4982.json', 'https://rodare.hzdr.de/api/records/4982', 7819,
     'c5fc694e625891a497576a4a41c2bae7edcdbdef1dc961cc0c968bcf6970fdea'),
    ('pimc-5025.json', 'https://rodare.hzdr.de/api/records/5025', 6626,
     'e0b8c3bd83cbc556851b1b02869b28323672e3cdc4c57d027bd18b2a0b65be3d'),
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('download', 'verify'))
    ap.add_argument('--dir', type=Path, required=True)
    args = ap.parse_args()
    entries = json.loads((Path(__file__).parent/'manifest.json').read_text())
    assert len(entries) == 38 and len({e['name'] for e in entries}) == 38
    if args.mode == 'download':
        args.dir.mkdir(parents=True, exist_ok=True)
    for name, url, size, sha in RECORDS:
        path = args.dir/name
        if args.mode == 'download':
            with urlopen(url, timeout=90) as response:
                data = response.read()
        else:
            data = path.read_bytes()
        document = json.loads(data)
        record = int(name.removeprefix('pimc-').removesuffix('.json'))
        expected = {e['name']: e for e in entries if e['record'] == record}
        observed = {e['key']: e for e in document['files']}
        if document['id'] != record or set(observed) != set(expected):
            raise ValueError('record file list mismatch: ' + name)
        for key, item in observed.items():
            pinned = expected[key]
            if (item['size'] != pinned['size'] or item['checksum'] != 'md5:'+pinned['md5']
                    or item['links']['self'] != pinned['url']):
                raise ValueError('record file metadata mismatch: ' + key)
        if args.mode == 'download':
            path.write_bytes(data)
        actual_sha = hashlib.sha256(data).hexdigest()
        print('verified', name, len(data), actual_sha,
              '(original snapshot)' if len(data) == size and actual_sha == sha else '(metadata updated)')
    for e in entries:
        assert Path(e['name']).name == e['name']
        u = urlsplit(e['url'])
        assert u.scheme == 'https' and u.hostname == 'rodare.hzdr.de'
        path = args.dir/e['name']
        if args.mode == 'download':
            with urlopen(e['url'], timeout=90) as response:
                data = response.read()
        else:
            data = path.read_bytes()
        if (len(data) != e['size'] or hashlib.md5(data).hexdigest() != e['md5']
                or hashlib.sha256(data).hexdigest() != e['sha256']):
            raise ValueError('size or digest mismatch: ' + e['name'])
        if args.mode == 'download':
            path.write_bytes(data)
        print('verified', e['name'], len(data), e['sha256'])
    print('verified all 38 files from public records 4982 and 5025')


if __name__ == '__main__':
    main()
