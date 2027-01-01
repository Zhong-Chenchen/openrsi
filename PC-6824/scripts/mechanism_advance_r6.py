#!/usr/bin/env python3
"""Decompose natural-scale probe changes into mean shift and centered shape."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from itertools import combinations
from pathlib import Path

import numpy as np


ROOT = Path('local/advance-r6')
ORDER = ('ref-8036-cuda', 'ref-24110-cuda', 'ref-80366-cuda')
LABELS = Path('results/h-labels.csv')
BOOTSTRAP_DRAWS = 1999
BOOTSTRAP_SEED = 682431


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def load_probe(name: str, expected_h_ids: np.ndarray, expected_id_ids: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ids = np.load('local/oqmd/ids.npy', mmap_mode='r')
    with np.load(ROOT / name / 'probes.npz', allow_pickle=False) as data:
        np.testing.assert_array_equal(ids[data['h_rows']], expected_h_ids)
        np.testing.assert_array_equal(ids[data['id_rows']], expected_id_ids)
        return data['h_pred'].astype(float), data['id_pred'].astype(float)


def bootstrap(columns: dict[str, np.ndarray]) -> dict[str, dict[str, float | list[float]]]:
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    n = len(next(iter(columns.values())))
    indices = rng.integers(n, size=(BOOTSTRAP_DRAWS, n))
    result = {}
    for name, values in columns.items():
        sample = values[indices].mean(axis=1)
        result[name] = {
            'mean': float(values.mean()),
            'interval': np.quantile(sample, [0.025, 0.975]).tolist(),
        }
    return result


def pair(a: np.ndarray, b: np.ndarray, y: np.ndarray) -> dict[str, float | list[float]]:
    delta = b - a
    shift = float(delta.mean())
    centered = b - shift
    raw = float(np.mean(np.abs(b - y)) - np.mean(np.abs(a - y)))
    shift_part = float(np.mean(np.abs(b - y)) - np.mean(np.abs(centered - y)))
    shape_part = float(np.mean(np.abs(centered - y)) - np.mean(np.abs(a - y)))
    if abs(raw - shift_part - shape_part) > 1e-12:
        raise AssertionError('MAE decomposition does not close')
    raw_rows = np.abs(b - y) - np.abs(a - y)
    shift_rows = np.abs(b - y) - np.abs(centered - y)
    shape_rows = np.abs(centered - y) - np.abs(a - y)
    return {
        'old_prediction_mean': float(a.mean()),
        'new_prediction_mean': float(b.mean()),
        'mean_shift': shift,
        'prediction_shift_sd': float(delta.std()),
        'prediction_shift_quantiles': np.quantile(delta, [0.05, 0.5, 0.95]).tolist(),
        'old_bias': float(np.mean(a - y)),
        'new_bias': float(np.mean(b - y)),
        'raw_mae_change': raw,
        'mean_shift_mae_component': shift_part,
        'centered_shape_mae_component': shape_part,
        'new_mean_anchored_mae': float(np.mean(np.abs(centered - y))),
        'old_mae': float(np.mean(np.abs(a - y))),
        'new_mae': float(np.mean(np.abs(b - y))),
        'bootstrap': bootstrap({
            'raw_mae_change': raw_rows,
            'mean_shift_mae_component': shift_rows,
            'centered_shape_mae_component': shape_rows,
        }),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=ROOT / 'mechanism.json')
    parser.add_argument('--require-complete', action='store_true')
    args = parser.parse_args()
    available = []
    for name in ORDER:
        path = ROOT / name / 'probes.npz'
        if path.is_file():
            available.append(name)
    if args.require_complete and tuple(available) != ORDER:
        raise RuntimeError(f'missing probes: {set(ORDER) - set(available)}')
    if not available:
        raise RuntimeError('no completed r6 probes')

    frozen_probe = read_rows(Path('results/frozen/probe.csv'))
    frozen_id = read_rows(Path('results/frozen/id.csv'))
    labels = {int(row['entry_id']): float(row['e_form']) for row in read_rows(LABELS)}
    h_ids = np.array([int(row['entry_id']) for row in frozen_probe], dtype=np.int64)
    id_ids = np.array([int(row['entry_id']) for row in frozen_id], dtype=np.int64)
    id_truth = np.array([float(row['source_energy']) for row in frozen_id], dtype=float)
    h_truth = np.array([labels[int(entry_id)] for entry_id in h_ids], dtype=float)
    h_predictions, id_predictions = {}, {}
    for name in available:
        h_predictions[name], id_predictions[name] = load_probe(name, h_ids, id_ids)
        if len(h_predictions[name]) != 256 or len(id_predictions[name]) != 256:
            raise AssertionError(f'{name}: probe length')
    decompositions = []
    for old, new in combinations(available, 2):
        decompositions.append({
            'old': old,
            'new': new,
            'h': pair(h_predictions[old], h_predictions[new], h_truth),
            'id_negative_control': pair(id_predictions[old], id_predictions[new], id_truth),
        })
    result = {
        'created_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'status': 'complete' if tuple(available) == ORDER else 'partial',
        'label_phase': 'posthoc_final_only',
        'training_label_blind': True,
        'definition': {
            'mean_shift_component': 'MAE(new) - MAE(new - mean(new-old))',
            'centered_shape_component': 'MAE(new - mean(new-old)) - MAE(old)',
            'sum': 'raw MAE(new) - MAE(old)',
            'anchor': 'subtract the prediction-only mean shift; no H label is used to set it',
        },
        'runs': available,
        'bootstrap_draws': BOOTSTRAP_DRAWS,
        'bootstrap_seed': BOOTSTRAP_SEED,
        'pairs': decompositions,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n')
    csv_path = args.out.with_suffix('.csv')
    with csv_path.open('w', newline='') as target:
        fields = ['old', 'new', 'domain', 'mean_shift', 'prediction_shift_sd',
                  'raw_mae_change', 'mean_shift_mae_component',
                  'centered_shape_mae_component', 'new_mean_anchored_mae',
                  'old_mae', 'new_mae', 'old_bias', 'new_bias',
                  'raw_ci_low', 'raw_ci_high', 'shift_ci_low', 'shift_ci_high',
                  'shape_ci_low', 'shape_ci_high']
        writer = csv.DictWriter(target, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for entry in decompositions:
            for domain in ('h', 'id_negative_control'):
                row = {'old': entry['old'], 'new': entry['new'], 'domain': domain}
                base_fields = ['mean_shift', 'prediction_shift_sd',
                               'raw_mae_change', 'mean_shift_mae_component',
                               'centered_shape_mae_component', 'new_mean_anchored_mae',
                               'old_mae', 'new_mae', 'old_bias', 'new_bias']
                row.update({key: entry[domain][key] for key in base_fields})
                intervals = entry[domain]['bootstrap']
                row.update({
                    'raw_ci_low': intervals['raw_mae_change']['interval'][0],
                    'raw_ci_high': intervals['raw_mae_change']['interval'][1],
                    'shift_ci_low': intervals['mean_shift_mae_component']['interval'][0],
                    'shift_ci_high': intervals['mean_shift_mae_component']['interval'][1],
                    'shape_ci_low': intervals['centered_shape_mae_component']['interval'][0],
                    'shape_ci_high': intervals['centered_shape_mae_component']['interval'][1],
                })
                writer.writerow(row)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
