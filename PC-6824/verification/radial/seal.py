"""Freeze weights, forecasts, source thresholds and plan prior to scoring."""
from hashlib import sha256
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = Path('verification/weight_edit')
N = 13863
TAGS = ['cpu-803', 'cpu-8036', 'cuda-42-8036', 'cuda-123-8036', 'cuda-42-24110',
        'cuda-123-24110', 'cuda-42-80366', 'cuda-123-80366']


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def records(tags):
    items = {}
    for name in ['plan.md', 'predict.py', 'geometry.json', 'geometry.py', 'source_minima.npz', 'exposure.npz']:
        items[name] = digest(HERE / name)
    assert items['plan.md'] == '2c868a69d232dbef8314aaf71cc69f61eb6c3a91d6b1f1b97bb6d666df8331e0'
    base = BASE / 'inference.npz'
    items['base'] = digest(base)
    assert items['base'] == (BASE/'inference.sha256').read_text().split()[0]
    with np.load(base, allow_pickle=False) as f:
        ids = f['entry_id']
    for tag in tags:
        ref = items['base']
        if tag.startswith('cuda-'):
            model = HERE / 'fits' / (tag+'.npz')
            report = model.with_suffix('.json')
            ref = digest(model)
            assert ref == json.loads(report.read_text())['fit_sha256']
            items['fits/'+model.name] = ref
            items['fits/'+report.name] = digest(report)
        archive = HERE / 'forecasts' / (tag+'.npz')
        with np.load(archive, allow_pickle=False) as f:
            assert f['weights'].item() == ref
            assert f['values'].shape == (N+256, 5) and np.isfinite(f['values']).all()
            np.testing.assert_array_equal(f['entry_id'], ids)
            assert f['columns'].tolist() == ['raw','H01','H05','H10','other05']
        items['forecasts/'+archive.name] = digest(archive)
    return items


def verify(path):
    doc = json.loads(path.read_text())
    assert doc['files'] == records(doc['tags'])
    print(path.name, doc['utc'], digest(path), doc['tags'], flush=True)
    return doc['tags']


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--through', type=int, choices=(5,6,7,8), default=8)
    args = cli.parse_args()
    tags = TAGS[:args.through]
    path = HERE/f'lock{len(tags)}.json'
    if not path.exists():
        data = records(tags)
        with path.open('x') as out:
            json.dump(dict(tags=tags, files=data, utc=datetime.now(timezone.utc).isoformat()), out, indent=2)
            out.write('\n')
    assert verify(path) == tags
