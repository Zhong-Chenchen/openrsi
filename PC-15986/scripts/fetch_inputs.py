#!/usr/bin/env python3
"""Retrieve or verify the exact publicly available source files; never redistribute them."""
import argparse
import base64
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path('.private/inputs')
SOURCES = {
    'taxi': ('yellow_tripdata_2024-01.parquet',
        'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet',
        'c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510'),
    'lookup': ('taxi_zone_lookup.csv', 'https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv',
        '1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed'),
    'zones': ('taxi_zones.zip', 'https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip',
        'f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17'),
    'roads': ('usgs_manhattan_tiger.geojson',
        'https://sciencebase.usgs.gov/geoserver/tiger/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=tiger%3Atiger_roads&count=10000&outputFormat=application%2Fjson',
        '2d9ba46dba1b60847c5af21076005b713318bab9df80f45743619edd49186417'),
    'gdp': ('metro_2013.csv',
        'https://api.github.com/repos/Schuture/physics-commons-solutions/contents/swarm/PC-006728/data/usa_gdp_2013.csv?ref=23dae078713656537c663ef0c25ef108db0b8428',
        'a1ee70522610140edd0eb8cdd40bb3aa1501071f89baaa1965e14687996e5189')}


def digest(path, key):
    if key == 'roads':
        data = json.loads(path.read_text())
        features = sorted(data['features'], key=lambda x: x['id'])
        if (len(features) != 8333 or len({x['id'] for x in features}) != 8333
                or data.get('numberMatched') != 8333):
            raise ValueError('Unexpected TIGER road collection size')
        content = json.dumps(features, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
        return hashlib.sha256(content).hexdigest()
    h = hashlib.sha256()
    with path.open('rb') as f:
        while chunk := f.read(1024*1024):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true', help='do not download missing files')
    p.add_argument('--only', nargs='+', choices=list(SOURCES), default=list(SOURCES))
    args = p.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    for key in args.only:
        name, url, expected = SOURCES[key]
        path = ROOT/name
        if not path.exists():
            if args.check:
                raise FileNotFoundError(f'Missing required local input: {name}')
            tmp = ROOT/(name+'.part')
            req = urllib.request.Request(url, headers={'User-Agent': 'PC15986-research',
                                         'Accept': 'application/vnd.github.raw+json' if key == 'gdp' else '*/*'})
            with urllib.request.urlopen(req, timeout=240) as response, tmp.open('wb') as f:
                while chunk := response.read(1024*1024):
                    f.write(chunk)
            if key == 'gdp' and tmp.read_bytes().lstrip().startswith(b'{'):
                response_json = json.loads(tmp.read_text())
                tmp.write_bytes(base64.b64decode(response_json['content']))
            if digest(tmp, key) != expected:
                raise ValueError(f'Digest mismatch for {name}; partial file retained')
            tmp.replace(path)
        actual = digest(path, key)
        if actual != expected:
            raise ValueError(f'Digest mismatch for existing {name}')
        kind = 'canonical feature SHA-256' if key == 'roads' else 'SHA-256'
        print(f'{key}: {kind} {actual} OK')


if __name__ == '__main__':
    main()
