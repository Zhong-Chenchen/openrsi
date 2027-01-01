#!/usr/bin/env python3
"""Independent replay checks for the r6 probe score and decomposition."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from splits import digest


ROOT = Path('local/advance-r6')
NAMES = ('ref-8036-cuda', 'ref-24110-cuda', 'ref-80366-cuda')


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--scores', type=Path, default=ROOT / 'scores.json')
    parser.add_argument('--mechanism', type=Path, default=ROOT / 'mechanism.json')
    parser.add_argument('--out', type=Path, default=ROOT / 'verification.txt')
    parser.add_argument('--require-complete', action='store_true')
    args = parser.parse_args()
    score = json.loads(args.scores.read_text())
    mechanism = json.loads(args.mechanism.read_text()) if args.mechanism.is_file() else None
    probe_rows = rows(Path('results/frozen/probe.csv'))
    id_rows = rows(Path('results/frozen/id.csv'))
    labels = {int(row['entry_id']): float(row['e_form']) for row in rows(Path('results/h-labels.csv'))}
    probe_ids = np.array([int(row['entry_id']) for row in probe_rows], dtype=np.int64)
    id_ids = np.array([int(row['entry_id']) for row in id_rows], dtype=np.int64)
    h_truth = np.array([labels[int(entry_id)] for entry_id in probe_ids], dtype=float)
    id_truth = np.array([float(row['source_energy']) for row in id_rows], dtype=float)
    ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
    passed = []
    complete = []
    for entry in score['runs']:
        name = entry['name']
        if entry['status'] != 'complete':
            if args.require_complete:
                raise AssertionError(f'{name}: missing')
            continue
        complete.append(name)
        with np.load(ROOT / name / 'probes.npz', allow_pickle=False) as data:
            np.testing.assert_array_equal(ids[data['h_rows']], probe_ids)
            np.testing.assert_array_equal(ids[data['id_rows']], id_ids)
            hp = data['h_pred'].astype(float)
            ip = data['id_pred'].astype(float)
            h_rows = data['h_rows'].astype(np.int64)
        assert np.isfinite(hp).all() and np.isfinite(ip).all()
        for domain, prediction, truth in (('h', hp, h_truth), ('id', ip, id_truth)):
            error = prediction - truth
            measured = entry[domain]
            np.testing.assert_allclose(measured['bias'], error.mean(), rtol=0, atol=1e-12)
            np.testing.assert_allclose(measured['mae'], np.abs(error).mean(), rtol=0, atol=1e-12)
            np.testing.assert_allclose(measured['rmse'], np.sqrt(np.mean(error * error)), rtol=0, atol=1e-12)
        assert entry['h_entry_ids_sha256'] == digest(ids[h_rows])
        passed.append(f'{name}: score replay and entry-ID order')

    if args.require_complete and tuple(complete) != NAMES:
        raise AssertionError(f'complete set {complete}')
    if mechanism is not None:
        predictions = {}
        for name in complete:
            with np.load(ROOT / name / 'probes.npz', allow_pickle=False) as data:
                predictions[name] = (data['h_pred'].astype(float), data['id_pred'].astype(float))
        for item in mechanism['pairs']:
            for domain in ('h', 'id_negative_control'):
                row = item[domain]
                total = row['mean_shift_mae_component'] + row['centered_shape_mae_component']
                np.testing.assert_allclose(total, row['raw_mae_change'], rtol=0, atol=1e-12)
                old_h, old_id = predictions[item['old']]
                new_h, new_id = predictions[item['new']]
                old, new, truth = (old_h, new_h, h_truth) if domain == 'h' else (old_id, new_id, id_truth)
                shift = (new - old).mean()
                centered = new - shift
                columns = {
                    'raw_mae_change': np.abs(new - truth) - np.abs(old - truth),
                    'mean_shift_mae_component': np.abs(new - truth) - np.abs(centered - truth),
                    'centered_shape_mae_component': np.abs(centered - truth) - np.abs(old - truth),
                }
                rng = np.random.default_rng(mechanism['bootstrap_seed'])
                indices = rng.integers(len(truth), size=(mechanism['bootstrap_draws'], len(truth)))
                for key, values in columns.items():
                    interval = np.quantile(values[indices].mean(axis=1), [0.025, 0.975])
                    np.testing.assert_allclose(interval, row['bootstrap'][key]['interval'], rtol=0, atol=1e-12)
                passed.append(f"{item['old']}->{item['new']} {domain}: decomposition closes")

    current = ROOT / 'ref-8036-cuda' / 'probes.npz'
    old = Path('local/experiments/ref-8036/probes.npz')
    if current.is_file() and old.is_file():
        with np.load(current, allow_pickle=False) as a, np.load(old, allow_pickle=False) as b:
            np.testing.assert_array_equal(a['h_rows'], b['h_rows'])
            np.testing.assert_array_equal(a['id_rows'], b['id_rows'])
            h_gap = float(np.max(np.abs(a['h_pred'] - b['h_pred'])))
            id_gap = float(np.max(np.abs(a['id_pred'] - b['id_pred'])))
            h_corr = float(np.corrcoef(a['h_pred'], b['h_pred'])[0, 1])
            id_corr = float(np.corrcoef(a['id_pred'], b['id_pred'])[0, 1])
            h_old_mae = float(np.mean(np.abs(b['h_pred'] - h_truth)))
            h_new_mae = float(np.mean(np.abs(a['h_pred'] - h_truth)))
            id_old_mae = float(np.mean(np.abs(b['id_pred'] - id_truth)))
            id_new_mae = float(np.mean(np.abs(a['id_pred'] - id_truth)))
            passed.append(
                '8036 CPU/CUDA rows: PASS, '
                f'max H gap={h_gap:.3e}, max ID gap={id_gap:.3e}, '
                f'H corr={h_corr:.6f}, ID corr={id_corr:.6f}, '
                f'H MAE old/new={h_old_mae:.8f}/{h_new_mae:.8f}, '
                f'ID MAE old/new={id_old_mae:.8f}/{id_new_mae:.8f}')

    text = 'PASS: independent r6 score, entry-ID mapping and mechanism checks' + chr(10)
    text += chr(10).join(passed) + chr(10)
    args.out.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
