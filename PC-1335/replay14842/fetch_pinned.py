#!/usr/bin/env python3
"""Fetch named Git blobs from an already downloaded fixed-commit tree."""
import base64
import concurrent.futures
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

root = Path(__file__).resolve().parent.parent
source = root / '.cache/issue14842'
tree = json.loads((root / '.cache/issue14842-tree.json').read_text())
if tree.get('truncated') or tree['sha'] not in {
        'e18333e2803339072616d604f9dd72005e9f0c9b', 'b865b9581e979fcc7c53f3480725d55b39acd2bd'}:
    raise ValueError('Unexpected or incomplete pinned tree')
hashes = json.loads(Path(__file__).with_name('pinned_hashes.json').read_text())
wanted = ['README.md', 'verify_output.txt', 'submission/CHANGES.md',
          'submission/SOLUTION.md', 'submission/engine.py',
          'submission/run_amorphous_suite.py', 'submission/save_n2000_witnesses.py',
          'submission/verify.py', 'submission/witnesses.npz']
entries = {item['path'].removeprefix('PC-001335/'): item for item in tree['tree']
           if item['path'].startswith('PC-001335/') and item['type'] == 'blob'}

def fetch(name):
    item = entries[name]
    request = Request(item['url'], headers={'User-Agent': 'pc1335-research'})
    with urlopen(request, timeout=45) as response:
        blob = json.load(response)
    data = base64.b64decode(blob['content'])
    digest = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    if digest != item['sha'] or len(data) != item['size']:
        raise ValueError(f'Git blob mismatch for {name}')
    if hashlib.sha256(data).hexdigest() != hashes[name]:
        raise ValueError(f'Pinned SHA-256 mismatch for {name}')
    path = source / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return f'{name} size={len(data)} git_sha1={digest} sha256={hashlib.sha256(data).hexdigest()}'

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for line in pool.map(fetch, wanted):
        print(line, flush=True)
