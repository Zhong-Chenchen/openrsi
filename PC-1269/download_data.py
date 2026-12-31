#!/usr/bin/env python3
"""Fetch frozen IERS prefixes, never overwrite an existing file.

Only the two fixed IERS URLs below are contacted. The SHA-256 and byte count
identify the exact 2026-12-31 UTC snapshots used by the computations.
"""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import urllib.error
import urllib.request

SOURCES = (
    {'name': 'c01.dat', 'bytes': 332742,
     'sha256': '3c61059f55927a6c20034d0e22956abbd92c798627836d150fda01ae2de2f94e',
     'url': 'https://hpiers.obspm.fr/eoppc/eop/eopc01/eopc01.1900-now.dat'},
    {'name': 'c04.txt', 'bytes': 5193438,
     'sha256': '5565b484f859a7d1269e354f85c7f5625c946321e5965fdad05e62db253baf60',
     'url': 'https://hpiers.obspm.fr/iers/eop/eopc04/eopc04.1962-now'},
)


def validate_existing(path, source):
    digest = hashlib.sha256()
    length = 0
    with path.open('rb') as file:
        for block in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(block)
            length += len(block)
    if length != source['bytes'] or digest.hexdigest() != source['sha256']:
        raise ValueError(f"{path}: existing file differs from the frozen snapshot; "
                         "left unchanged. Obtain the exact snapshot separately.")
    return digest.hexdigest()


def obtain(source, directory, verify_only=False):
    path = directory / source['name']
    if path.exists() or path.is_symlink():
        digest = validate_existing(path, source)
        print(f"PASS existing {path}: {digest}")
        return
    if verify_only:
        raise FileNotFoundError(f'{path}: missing; run without --verify-only to download')
    directory.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        request = urllib.request.Request(source['url'], headers={'User-Agent': 'PC-1269-reproducibility/1.0'})
        with urllib.request.urlopen(request, timeout=90) as response:
            with tempfile.NamedTemporaryFile(mode='wb', prefix='.pc1269-', dir=directory,
                                             delete=False) as out:
                temporary = Path(out.name)
                digest = hashlib.sha256()
                remaining = source['bytes']
                while remaining:
                    chunk = response.read(min(1024 * 1024, remaining))
                    if not chunk:
                        break
                    digest.update(chunk)
                    out.write(chunk)
                    remaining -= len(chunk)
                extra = response.read(1)
        if remaining or digest.hexdigest() != source['sha256']:
            raise ValueError(f"{source['name']}: the official source no longer starts with "
                             "the frozen bytes; nothing installed. Obtain the exact snapshot separately.")
        # Hard-link installation is atomic and fails if another process created path.
        try:
            os.link(temporary, path)
        except FileExistsError:
            validate_existing(path, source)
            print(f'PASS concurrent existing {path}; left unchanged')
            return
        if extra:
            print(f"PASS installed exact SHA-256-verified {source['bytes']}-byte prefix from appended source: {path}")
        else:
            print(f'PASS installed exact frozen file: {path}')
        validate_existing(path, source)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true', help='do not contact the network')
    parser.add_argument('--data-dir', default='data', help='directory containing the frozen files')
    args = parser.parse_args()
    try:
        for source in SOURCES:
            obtain(source, Path(args.data_dir), args.verify_only)
    except (OSError, ValueError, urllib.error.URLError) as error:
        print(f'FAIL {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
