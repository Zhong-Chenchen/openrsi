"""Check local sources. With --download, retrieve missing audit inputs serially via HTTPS."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path('audit_roads')
CACHE = Path('.cache/audit_roads')


def canonical_sha(name, content):
    """Pin machine-readable attributes and notice text independently of web wrappers."""
    if name.endswith('.json'):
        obj = json.loads(content)
        if obj.get('exceededTransferLimit'):
            raise ValueError(f'Truncated response for {name}')
        records = [r['attributes'] for r in obj['features']]
        content = json.dumps(records, sort_keys=True, ensure_ascii=False).encode()
    if name.endswith('.html'):
        # govinfo encodes contact addresses using a different nonce on each request.
        lines = content.splitlines()
        content = b'\n'.join(line for line in lines if b'/cdn-cgi/' not in line)
    return sha256(content).hexdigest()


def acquire(download=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    with (ROOT / 'requests.tsv').open() as f:
        ledger = {r['cache_name']: r for r in csv.DictReader(f, delimiter='\t') if r['http'] == '200'}
    for name, digest in json.loads((ROOT / 'sha256.json').read_text()).items():
        path = CACHE / name
        if not path.exists() and download:
            with tempfile.NamedTemporaryFile(dir=CACHE, delete=False, suffix='.part') as tmp:
                subprocess.run(['curl', '-q', '--proto', '=https', '-fsSL', '--connect-timeout', '10',
                                '--max-time', '45', '--max-filesize', '25000000', '-o', tmp.name,
                                ledger[name]['effective_url']], check=True)
            if canonical_sha(name, Path(tmp.name).read_bytes()) != digest:
                raise ValueError(f'Source changed for {name}, retained {tmp.name} for inspection')
            Path(tmp.name).replace(path)
        content = path.read_bytes()
        if canonical_sha(name, content) != digest:
            raise ValueError(f'Content does not match the audited {name}')
        if sha256(content).hexdigest() != ledger[name]['sha256']:
            print(f'{name}: checked content matches, web wrapper differs')
        else:
            print(name, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', action='store_true')
    acquire(parser.parse_args().download)
