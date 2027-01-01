#!/usr/bin/env python3
"""Optionally retrieve the six cited arXiv papers at checked versions."""
import hashlib
from pathlib import Path
import urllib.request

DEST = Path(__file__).resolve().parent.parent / 'verification' / 'inputs' / 'references'
REFERENCES = {
    '1802.04180v1': 'fa93b5f715eb20dac0c0a7efa90cddd6526203380320f23bd13872f073578cf6',
    '2004.11775v1': 'c4495d0a811915c48d722c0d480a1fe1ec6a146e395301c84371e0ace588ad9f',
    '2302.11549v2': 'fba3f5a57b27db0132f4aafda05a11f709c8f67f96b8533800402a026c5b9b0a',
    '2602.03499v1': '37edec649a15d343709a3f795e6e24ead62f7b43f0d41a3d0ee751bfb6957f0a',
    '2607.17359v1': 'f60fd5d00d8fe5369e7a6bca0395380f1f0f7ea8cfa68026c26dcfa978d3dd90',
    '2610.39866v1': '85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b',
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, expected in REFERENCES.items():
        path = DEST / (name + '.pdf')
        url = 'https://arxiv.org/pdf/' + name
        if not path.exists():
            request = urllib.request.Request(url, headers={'User-Agent': 'PC-14240-reproducibility/1.0'})
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            partial = path.with_suffix('.pdf.download')
            partial.write_bytes(data)
            if digest(partial) != expected:
                raise ValueError(f'Hash mismatch for {url}; downloaded bytes retained at {partial}')
            partial.rename(path)
        actual = digest(path)
        if actual != expected:
            raise ValueError(f'Hash mismatch for {url}: {actual}')
        print(f'{actual}  {name}.pdf')

if __name__ == '__main__':
    main()
