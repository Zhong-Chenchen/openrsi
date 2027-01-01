"""Search the official snapshot, including citation and graph indices."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def read(path):
    return json.loads(path.read_bytes())


def search(site, args):
    command = [sys.executable, str(site / 'find.py'), '--site', str(site), '--json', *args]
    return json.loads(subprocess.check_output(command))['hits']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    args = parser.parse_args()
    site = args.site
    export = site / 'data/commons/export'
    manifest = read(export / 'manifest.json')
    for shard in manifest['files']:
        raw = (export / shard['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != shard['sha256']:
            raise ValueError(shard['file'])
    print('Checksums verified for', len(manifest['files']), 'shards.')
    print('Manifest', {k:v for k,v in manifest.items() if k != 'files' and len(str(v)) < 120})
    for what in ['PC-6824', 'arXiv:2406.06489', '10.1038/s43246-024-00731-w',
                 'arXiv:2609.00915', 'arXiv:2611.23837', '10.5281/zenodo.8200972']:
        docs = search(site, ['--cites', what, '-n', '5000'])
        print('Cites', what, len(docs), [d['id'] for d in docs])
    for query in ['OQMD ALIGNN hydrogen leave element out crystal formation energy',
                  'inverse neural scaling out-of-distribution materials prediction',
                  'crystal representational coverage graph network chemical extrapolation']:
        for kind in ['result', 'problem']:
            docs = search(site, ['--kind', kind, query, '-n', '8'])
            print(query, kind)
            for d in docs:
                print(d['id'], d['problem'], d['title'][:155])
    solutions = read(site / 'accepted.json')['solutions']
    ids = {k for k,s in solutions.items() if s['problem'] == 'PC-6824'}
    print('Direct accepted contributions', len(solutions), sorted(ids))
    pattern = re.compile(r'\b(?:OQMD|ALIGNN)\b|PC-0*6824\b|2406\.06489|2609\.00915|2611\.23837|inverse neural scaling', re.I)
    for k,s in solutions.items():
        if pattern.search(str(s)):
            print('Keyword hit', k, s['problem'], s['result'][:165])
    ix = read(site / 'index.json')
    print('Records index', ix.get('updated'), [p for p in ix['problems'] if p['id'] == 'PC-6824'])
    results = read(site / 'results.json')
    rows = {i for i,r in enumerate(results['rows']) if results['problems'][r[1]][0] == 'PC-6824'}
    graph = read(site / 'graph.json')
    print('Rows', len(results['rows']), sorted(rows))
    print('Edges', len(graph['edges']), [e for e in graph['edges'] if set(e[:2]) & rows])


if __name__ == '__main__':
    main()
