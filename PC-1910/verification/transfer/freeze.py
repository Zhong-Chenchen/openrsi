"""Seal 24 new forecasts, MP baseline files and complete coverage tables before scoring."""
from pathlib import Path
from datetime import datetime, timezone
from hashlib import sha256
import csv
import json

import numpy as np

HERE = Path(__file__).resolve().parent
OQ = Path('evidence/oqmd/coverage-full.csv')
MP = Path('evidence/coverage/M5.csv')
KINDS = ('graph', 'composition')
SIZES = (20000, 55000)
SEEDS = range(1910, 1916)
PRIOR = range(1913, 1919)
LOCK = HERE / 'lock.json'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def fit(kind, n, seed):
    if kind == 'MP':
        return Path('evidence/fresh-seeds') / f'M5-{n}-{seed}.npz'
    return HERE / 'fits' / f'{kind}-{n}-{seed}.npz'


def manifest():
    batch = {}
    for name in ('plan.md', 'train.py', 'freeze.py'):
        batch[name] = digest(HERE / name)
    for path in (OQ, MP, OQ.with_suffix('.json')):
        batch[str(path)] = digest(path)
    for kind in (*KINDS, 'MP'):
        mp = kind == 'MP'
        rows = [int(row['row']) for row in read(MP if mp else OQ)]
        assert len(rows) == len(set(rows)) == (3265 if mp else 12374)
        for n in SIZES:
            for seed in PRIOR if mp else SEEDS:
                path = fit(kind, n, seed)
                with np.load(path, allow_pickle=False) as model:
                    assert np.isfinite(model['pred']).all() and len(model['pred']) == len(rows)
                    np.testing.assert_array_equal(model['rows'], rows)
                batch[str(path) if mp else str(path.relative_to(HERE))] = digest(path)
    return batch


def verify():
    rec = json.loads(LOCK.read_text())
    assert rec['files'] == manifest()
    print('prediction lock', rec['utc'], digest(LOCK), len(rec['files']), 'checks passed')


if __name__ == '__main__':
    if not LOCK.exists():
        files = manifest()
        with LOCK.open('x') as f:
            json.dump(dict(utc=datetime.now(timezone.utc).isoformat(), files=files), f, indent=2)
            f.write('\n')
    verify()
