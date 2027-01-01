#!/usr/bin/env python3
"""Retrieve and SHA-256-check two fixed public arXiv inputs locally."""
import hashlib
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / 'verification' / 'inputs'
INPUTS = {
    '2610.39866v1.pdf': ('https://arxiv.org/pdf/2610.39866v1', '85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b'),
    '2610.39866v1.source': ('https://arxiv.org/src/2610.39866v1', '24fa271e81de51084b354ed774963bf8fb7f1a84cba4bc49a379342827d3a332'),
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, (url, expected) in INPUTS.items():
        dest = DEST / name
        if not dest.exists():
            req = urllib.request.Request(url, headers={'User-Agent': 'PC-14240-reproducibility/1.0'})
            with urllib.request.urlopen(req, timeout=60) as response:
                data = response.read()
            partial = DEST / (name + '.download')
            partial.write_bytes(data)
            if sha(partial) != expected:
                raise ValueError(f'bad SHA-256 for {url}; downloaded bytes retained at {partial}')
            partial.rename(dest)
        actual = sha(dest)
        if actual != expected:
            raise ValueError(f'bad SHA-256 for {dest}: {actual}')
        print(f'{actual}  {name}')

if __name__ == '__main__':
    main()
