#!/usr/bin/env python3
"""Score completed r6 CUDA runs on locked probes after label-blind training.

The run directories and all fitting choices are fixed by advance_r6_plan.py.
This script only evaluates completed checkpoints.  H labels are read in this
post-hoc scoring phase and never enter fitting, early stopping, or selection.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from splits import digest, partition, subset


ROOT = Path('local/advance-r6')
RUNS = ('ref-8036-cuda', 'ref-24110-cuda', 'ref-80366-cuda')
EXPECTED = {
    'ref-8036-cuda': (0.01, 8036),
    'ref-24110-cuda': (0.03, 24110),
    'ref-80366-cuda': (0.1, 80366),
}


def read_table(path: Path) -> list[dict[str, str]]:
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def metrics(prediction: np.ndarray, truth: np.ndarray) -> dict[str, float]:
    error = prediction - truth
    return {
        'prediction_mean': float(prediction.mean()),
        'truth_mean': float(truth.mean()),
        'bias': float(error.mean()),
        'mae': float(np.abs(error).mean()),
        'rmse': float(np.sqrt(np.mean(error * error))),
    }


def score_run(name: str, ids: np.ndarray, h_ids: np.ndarray, probe_ids: np.ndarray,
              id_ids: np.ndarray, h_truth: np.ndarray, id_truth: np.ndarray,
              labels_hash: str) -> dict:
    folder = ROOT / name
    report_path = folder / 'report.json'
    probes_path = folder / 'probes.npz'
    checkpoint = folder / 'latest.pt'
    if not (report_path.is_file() and probes_path.is_file() and checkpoint.is_file()):
        return {'name': name, 'status': 'missing', 'missing': [
            str(path.relative_to(ROOT)) for path in (report_path, probes_path, checkpoint)
            if not path.is_file()]}
    report = json.loads(report_path.read_text())
    config = report['config']
    fraction, expected_n = EXPECTED[name]
    pool, _, hydrogen = partition(Path('local/oqmd'))
    train = subset(pool, fraction, config['draw'])
    if (config['n'], config['fraction'], config['seed'], config['draw'], config['epochs']) != (
            expected_n, fraction, 123, 0, 25):
        raise AssertionError(f'{name}: unexpected config')
    if len(report['epochs']) != config['epochs']:
        raise AssertionError(f'{name}: incomplete report')
    if config['ids_sha256'] != digest(ids[train]):
        raise AssertionError(f'{name}: train digest mismatch')
    if np.intersect1d(train, hydrogen).size:
        raise AssertionError(f'{name}: H row in training subset')
    with np.load(probes_path, allow_pickle=False) as data:
        id_rows = data['id_rows'].astype(np.int64)
        h_rows = data['h_rows'].astype(np.int64)
        id_prediction = data['id_pred'].astype(float)
        h_prediction = data['h_pred'].astype(float)
    if not (np.array_equal(ids[id_rows], id_ids) and np.array_equal(ids[h_rows], probe_ids)):
        raise AssertionError(f'{name}: probe entry-ID order mismatch')
    if len(id_prediction) != len(id_truth) or len(h_prediction) != len(h_truth):
        raise AssertionError(f'{name}: probe length mismatch')
    return {
        'name': name,
        'status': 'complete',
        'n': int(config['n']),
        'fraction': float(config['fraction']),
        'epochs': int(config['epochs']),
        'steps': int(config['epochs'] * config['steps_per_epoch']),
        'seed': int(config['seed']),
        'draw': int(config['draw']),
        'device': config['device'],
        'checkpoint_sha256': sha256(checkpoint.read_bytes()).hexdigest(),
        'h_rows_sha256': digest(h_rows),
        'h_entry_ids_sha256': digest(ids[h_rows]),
        'id_rows_sha256': digest(id_rows),
        'id_entry_ids_sha256': digest(ids[id_rows]),
        'label_sha256': labels_hash,
        'id': metrics(id_prediction, id_truth),
        'h': metrics(h_prediction, h_truth),
        'h_prediction_sd': float(np.std(h_prediction)),
        'id_prediction_sd': float(np.std(id_prediction)),
        'online_train_mae_final': float(report['epochs'][-1]['online_train_mae']),
        'epoch_seconds_mean': float(np.mean([entry['seconds'] for entry in report['epochs']])),
        'epoch_seconds_last': float(report['epochs'][-1]['seconds']),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=ROOT / 'scores.json')
    parser.add_argument('--require-complete', action='store_true')
    args = parser.parse_args()

    frozen_probe = read_table(Path('results/frozen/probe.csv'))
    frozen_id = read_table(Path('results/frozen/id.csv'))
    labels = read_table(Path('results/h-labels.csv'))
    probe_ids = np.array([int(row['entry_id']) for row in frozen_probe], dtype=np.int64)
    id_ids = np.array([int(row['entry_id']) for row in frozen_id], dtype=np.int64)
    h_truth_map = {int(row['entry_id']): float(row['e_form']) for row in labels}
    h_truth = np.array([h_truth_map[int(entry_id)] for entry_id in probe_ids], dtype=float)
    id_truth = np.array([float(row['source_energy']) for row in frozen_id], dtype=float)
    if len(probe_ids) != 256 or len(id_ids) != 256:
        raise AssertionError('locked probes must have 256 rows')
    label_hash = sha256(Path('results/h-labels.csv').read_bytes()).hexdigest()
    ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
    pool, heldout, hydrogen = partition(Path('local/oqmd'))
    if not np.array_equal(ids[hydrogen], np.array([int(row['entry_id']) for row in read_table(Path('results/frozen/all.csv'))])):
        raise AssertionError('full H lock does not match cache')
    scores = [score_run(name, ids, ids[hydrogen], probe_ids, id_ids, h_truth, id_truth, label_hash)
              for name in RUNS]
    complete = [row for row in scores if row['status'] == 'complete']
    if args.require_complete and len(complete) != len(RUNS):
        raise RuntimeError('not all r6 CUDA runs are complete')
    result = {
        'created_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'status': 'complete' if len(complete) == len(RUNS) else 'partial',
        'label_phase': 'posthoc_final_only',
        'training_label_blind': True,
        'probe_entry_ids_sha256': digest(probe_ids),
        'id_entry_ids_sha256': digest(id_ids),
        'h_entry_ids_sha256': digest(ids[hydrogen]),
        'labels_sha256': label_hash,
        'pool_n': int(len(pool)),
        'heldout_id_n': int(len(heldout)),
        'h_n': int(len(hydrogen)),
        'runs': scores,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n')
    csv_path = args.out.with_suffix('.csv')
    fields = ['name', 'status', 'n', 'fraction', 'epochs', 'steps', 'device',
              'h_bias', 'h_mae', 'h_rmse', 'h_prediction_mean',
              'id_bias', 'id_mae', 'id_rmse', 'id_prediction_mean',
              'checkpoint_sha256']
    with csv_path.open('w', newline='') as target:
        writer = csv.DictWriter(target, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for entry in scores:
            row = {key: entry.get(key, '') for key in fields}
            if entry.get('status') == 'complete':
                row.update({f'h_{key}': entry['h'][key] for key in ('bias', 'mae', 'rmse', 'prediction_mean')})
                row.update({f'id_{key}': entry['id'][key] for key in ('bias', 'mae', 'rmse', 'prediction_mean')})
            writer.writerow(row)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
