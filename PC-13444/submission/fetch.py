#!/usr/bin/env python3
"""Retrieve the pinned public input files and verify their SHA-256 digests."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

parser = argparse.ArgumentParser()
parser.add_argument('--data', type=Path, default=Path('data'))
parser.add_argument('--cache', type=Path, help='existing copy of the pinned data tree')
args = parser.parse_args()
manifest = json.loads((Path(__file__).parent/'manifest.json').read_text())
for entry in manifest:
    relative = Path(entry['file'])
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError(f'invalid path {relative}')
    destination = args.data/relative
    if destination.exists():
        content = destination.read_bytes()
    elif args.cache:
        content = (args.cache/relative).read_bytes()
    else:
        with urlopen(entry['url'], timeout=120) as response:
            content = response.read()
    digest = hashlib.sha256(content).hexdigest()
    if digest != entry['sha256'] or len(content) != entry['bytes']:
        raise ValueError(f'hash or size mismatch: {relative}')
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        destination.write_bytes(content)
    print(f'OK {relative} {digest}')
