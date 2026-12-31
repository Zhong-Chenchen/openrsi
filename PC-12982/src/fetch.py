"""Retrieve the pinned public aggregate inputs. Existing inputs are verified first."""
import csv
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import subprocess

from sources import CACHE


def digest(path):
    hasher = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            hasher.update(block)
    return hasher.hexdigest()


def retrieve(filename, sha256, url):
    if Path(filename).name != filename or not url.startswith('https://'):
        raise ValueError('Expected a simple filename and HTTPS URL')
    target = CACHE / filename
    path = target
    if not target.exists():
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        path = CACHE / f'{filename}.{stamp}-{os.getpid()}.download'
        subprocess.run(['curl', '-q', '-fsSL', '--proto', '=https', '--max-time', '120',
                        '--retry', '2', '--output', str(path), url], check=True)
    actual = digest(path)
    if actual != sha256:
        raise ValueError(f'{path} has SHA-256 {actual}, expected {sha256}. Inspect source version.')
    if path != target:
        path.replace(target)
    print(filename, actual)


if __name__ == '__main__':
    CACHE.mkdir(parents=True, exist_ok=True)
    with open('inputs.tsv', newline='') as stream:
        for source in csv.DictReader(stream, delimiter='\t'):
            retrieve(**source)
