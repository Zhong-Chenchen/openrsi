"""Prepare the unlabelled OQMD prediction tables and their pre-score SHA256 lock."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from splits import partition, digest, subset

CACHE = Path('local/oqmd')
RUNS = Path('local/experiments')
SIZES = ('80', '803', '8036')
RUN_NAMES = (*SIZES, '803-seed42', '80-long')
SWAPS = ('base', 'retrace', 'swap_pre', 'swap_post', 'freeze_h',
         'freeze_q', 'freeze_r', 'freeze_null')


def write_csv(path, columns):
    with path.open('x', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(columns)
        writer.writerows(zip(*columns.values(), strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('results/frozen'))
    out = parser.parse_args().out
    pool, holdout, all_h = partition(CACHE)
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')
    ptr = np.load(CACHE / 'ptr.npy', mmap_mode='r')
    z = np.load(CACHE / 'z.npy', mmap_mode='r')
    source = np.load(CACHE / 'source_y.npy', mmap_mode='r')
    assert np.array_equal(np.flatnonzero(np.isnan(source)), all_h)
    assert len(all_h) == 13863 and len(np.unique(ids)) == len(ids)
    assert digest(ids[all_h]) == json.loads(Path('results/splits.json').read_text())['h_ids_sha256']
    counts = np.add.reduceat(z == 1, ptr[:-1])[all_h]
    assert np.all(counts > 0)
    full = dict(entry_id=ids[all_h], hydrogen=counts, sites=np.diff(ptr)[all_h])
    rng = np.random.RandomState(6824)
    ir, hr = rng.permutation(holdout)[:256], rng.permutation(all_h)[:256]
    probe = dict(entry_id=ids[hr])
    control = dict(entry_id=ids[ir], source_energy=source[ir])
    checkpoints, reports = {}, {}
    for name in RUN_NAMES:
        folder = RUNS / ('ref-' + name)
        checkpoints[name] = sha256((folder / 'latest.pt').read_bytes()).hexdigest()
        report = json.loads((folder / 'report.json').read_text())
        reports[name] = report
        cfg = report['config']
        assert (cfg['n'], cfg['epochs'], cfg['seed'], cfg['draw']) == (
            int(name.split('-')[0]), 250 if name == '80-long' else 25,
            42 if name == '803-seed42' else 123, 0)
        assert len(report['epochs']) == cfg['epochs']
        train = subset(pool, cfg['fraction'], cfg['draw'])
        assert cfg['ids_sha256'] == digest(ids[train]) and np.isfinite(source[train]).all()
        with np.load(folder / 'probes.npz') as f:
            np.testing.assert_array_equal(f['id_rows'], ir)
            np.testing.assert_array_equal(f['h_rows'], hr)
            probe[name] = f['h_pred'].astype(float)
            control[name] = f['id_pred'].astype(float)
        if name in SIZES:
            with np.load(folder / 'all_h.npz') as f:
                assert str(f['checkpoint']) == checkpoints[name]
                np.testing.assert_array_equal(f['ids'], full['entry_id'])
                full[name] = f['prediction'].astype(float)
                np.testing.assert_allclose(full[name][np.searchsorted(all_h, hr)], probe[name],
                                           rtol=1e-5, atol=1e-5)
    for name in ('803', '80-long'):
        config = reports[name]['config']
        assert config['steps_per_epoch'] * config['epochs'] == 1250
        assert (config['lr'], config['decay'], config['scheduler']) == (0.001, 1e-5, 'onecycle')
    assert ([e['lr_after'] for e in reports['80-long']['epochs'][9::10]] ==
            [e['lr_after'] for e in reports['803']['epochs']])
    for pair in ('80-803', '803-8036'):
        folder = RUNS / f'swap-{pair}-01'
        for side, name in zip('ab', pair.split('-')):
            with np.load(folder / f'{side}.npz') as f:
                np.testing.assert_array_equal(f['h_rows'], hr)
                np.testing.assert_array_equal(f['id_rows'], ir)
                np.testing.assert_allclose(f['id_pred'], control[name], rtol=1e-5, atol=1e-5)
                np.testing.assert_allclose(f['base'], probe[name], rtol=1e-5, atol=1e-5)
                np.testing.assert_array_equal(f['freeze_q'], f['retrace'])
                np.testing.assert_array_equal(f['freeze_r'], f['freeze_null'])
                for variant in SWAPS:
                    probe[f'{pair}.{side}.{variant}'] = f[variant]
    for frame in (full, probe, control):
        assert all(np.isfinite(x).all() and len(x) == len(frame['entry_id']) for x in frame.values())
    out.mkdir(parents=True, exist_ok=False)
    tables = {'all.csv': full, 'probe.csv': probe, 'id.csv': control}
    for name, frame in tables.items():
        write_csv(out / name, frame)
    tracked = ['scripts/freeze_scores.py', 'scripts/score_frozen.py', 'scripts/predict_all_h.py',
               'scripts/train.py', 'scripts/swap_embeddings.py', 'evidence/scoring-plan.md',
               'evidence/feature-plan.md', 'evidence/fraction-plan.md', 'evidence/design.md',
               'results/splits.json', 'results/population.json']
    manifest = dict(source=json.loads(Path('results/population.json').read_text())['csv_sha256'],
                    checkpoints=checkpoints,
                    files={p: sha256(Path(p).read_bytes()).hexdigest() for p in tracked},
                    tables={p: sha256((out / p).read_bytes()).hexdigest() for p in tables})
    text = json.dumps(manifest, indent=2, sort_keys=True) + '\n'
    (out / 'manifest.json').write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
