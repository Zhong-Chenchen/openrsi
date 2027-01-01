"""Independent key-case and negative-control check for q interventions."""
import csv
import json
from pathlib import Path

import numpy as np


def labels():
    with Path('results/h-labels.csv').open(newline='') as source:
        return {int(row['entry_id']): float(row['e_form']) for row in csv.DictReader(source)}


def metrics(pred, truth):
    error = pred - truth
    return float(error.mean()), float(np.abs(error).mean())


def main():
    with np.load('results/q-intervention-raw.npz', allow_pickle=False) as raw:
        names = raw['labels'].astype(str).tolist()
        rows = raw['h_entry_ids'].astype(np.int64)
        expected = {}
        for run in ('ref-80', 'ref-803', 'ref-8036'):
            expected[run] = dict(base=raw[run + '_h_base'].astype(float),
                                 variants=raw[run + '_h_variants'].astype(float))
    truth_map = labels()
    with Path('results/frozen/probe.csv').open(newline='') as source:
        probe_ids = np.array([int(row['entry_id']) for row in csv.DictReader(source)], dtype=np.int64)
    np.testing.assert_array_equal(rows, probe_ids)
    truth = np.array([truth_map[int(row)] for row in rows], dtype=float)
    saved = json.loads(Path('results/q_intervention_scores.json').read_text())
    selected = ['Z3', 'Z11', 'Z19', 'Z6', 'Z7', 'Z8', 'Z9', 'source_mean']
    for run in expected:
        for name in selected:
            index = names.index(name)
            bias, mae = metrics(expected[run]['variants'][index], truth)
            record = next(x for x in saved['rows'] if x['run'] == run and x['label'] == name)
            assert abs(bias - record['bias']) < 1e-12
            assert abs(mae - record['mae']) < 1e-12
            drift = float(expected[run]['variants'][index].mean() - expected[run]['base'].mean())
            assert abs(drift - record['drift_mean']) < 1e-12
    with np.load('results/q-id-negative-control.npz', allow_pickle=False) as control:
        labels_id = control['labels'].astype(str).tolist()
        assert labels_id == names
        with Path('results/frozen/id.csv').open(newline='') as source:
            id_ids = np.array([int(row['entry_id']) for row in csv.DictReader(source)], dtype=np.int64)
        np.testing.assert_array_equal(control['id_entry_ids'], id_ids)
        for run in ('ref-80', 'ref-803', 'ref-8036'):
            delta = control[run + '_variants'].astype(float) - control[run + '_base'].astype(float)[None]
            assert np.max(np.abs(delta)) == 0
    manifest = json.loads(Path('results/q-intervention-raw.json').read_text())
    assert manifest['q_columns'] == [19, 36]
    assert max(x['max_source_gap'] for x in manifest['certificates'].values()) < 1e-10
    assert max(x['max_h_gap'] for x in manifest['certificates'].values()) < 1e-10
    print('PASS: key q variants, label scoring, rank-one source certificate and all 86 ID controls')


if __name__ == '__main__':
    main()
