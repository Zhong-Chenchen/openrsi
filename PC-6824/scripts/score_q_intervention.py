"""Score frozen q-column predictions after the label-blind generation pass."""
import csv
import json
from pathlib import Path

import numpy as np


RAW = Path('results/q-intervention-raw.npz')
MANIFEST = Path('results/q-intervention-raw.json')
RUNS = ('ref-80', 'ref-803', 'ref-8036')
SCORE_KEYS = {'ref-80': '80', 'ref-803': '803', 'ref-8036': '8036'}


def read_labels():
    with Path('results/h-labels.csv').open(newline='') as src:
        rows = list(csv.DictReader(src))
    return {int(row['entry_id']): float(row['e_form']) for row in rows}


def metrics(pred, truth):
    error = pred - truth
    return dict(prediction_mean=float(pred.mean()), bias=float(error.mean()),
                mae=float(np.abs(error).mean()))


def main():
    with np.load(RAW, allow_pickle=False) as data:
        labels = data['labels'].astype(str).tolist()
        h_rows = data['h_rows'].astype(np.int64)
        h_entry_ids = data['h_entry_ids'].astype(np.int64)
        raw = {run: dict(base=data[run + '_h_base'].astype(float),
                         variants=data[run + '_h_variants'].astype(float),
                         id_base=data[run + '_id_base'].astype(float),
                         id_li=data[run + '_id_li'].astype(float)) for run in RUNS}
    metadata = json.loads(MANIFEST.read_text())
    truth_map = read_labels()
    with Path('results/frozen/probe.csv').open(newline='') as src:
        probe_ids = np.array([int(row['entry_id']) for row in csv.DictReader(src)], dtype=np.int64)
    if not np.array_equal(h_entry_ids, probe_ids):
        raise ValueError('q H entry IDs do not match archived probe order')
    truth = np.array([truth_map[int(row)] for row in h_entry_ids], dtype=float)
    if len(truth) != 256 or len(labels) != 86:
        raise ValueError('unexpected locked dimensions')
    rows, summary = [], {}
    for run in RUNS:
        item = raw[run]
        summary[run] = dict(base=metrics(item['base'], truth), id_li_max_abs=float(np.max(np.abs(item['id_li'] - item['id_base']))))
        for label, prediction in zip(labels, item['variants'], strict=True):
            drift = prediction.mean() - item['base'].mean()
            anchored = prediction - drift
            score = metrics(prediction, truth)
            anchored_score = metrics(anchored, truth)
            rows.append(dict(run=run, label=label, prediction_mean=score['prediction_mean'],
                             bias=score['bias'], mae=score['mae'],
                             drift_mean=float(drift), drift_sd=float((prediction - item['base']).std()),
                             drift_mean_abs=float(np.abs(prediction - item['base']).mean()),
                             anchored_bias=anchored_score['bias'], anchored_mae=anchored_score['mae'],
                             anchor_gain=float(score['mae'] - anchored_score['mae'])))
    by_label = {}
    for label in labels:
        selected = [row for row in rows if row['label'] == label]
        drifts = [row['drift_mean'] for row in selected]
        gains = [row['anchor_gain'] for row in selected]
        by_label[label] = dict(drift_by_run=dict(zip(RUNS, drifts)),
                               anchor_gain_by_run=dict(zip(RUNS, gains)),
                               sign_flip=bool(min(drifts) < 0 < max(drifts)),
                               monotone_up=bool(drifts[0] <= drifts[1] <= drifts[2]),
                               monotone_down=bool(drifts[0] >= drifts[1] >= drifts[2]))
    flipped = [label for label, item in by_label.items() if item['sign_flip']]
    result = dict(version=1, raw_manifest=metadata, h_rows_sha256=metadata['h_ids_sha256'],
                  labels=labels, rows=rows, by_label=by_label,
                  summary=dict(sign_flip_count=len(flipped), sign_flip_labels=flipped,
                               id_negative_control_max_abs=max(summary[run]['id_li_max_abs'] for run in RUNS),
                               base=summary))
    baseline = json.loads(Path('results/scores.json').read_text())['probe']['raw']
    for run in RUNS:
        key = SCORE_KEYS[run]
        if abs(summary[run]['base']['bias'] - baseline[key]['bias']) > 1e-5:
            raise ValueError('baseline bias mismatch for ' + run)
        if abs(summary[run]['base']['mae'] - baseline[key]['mae']) > 1e-5:
            raise ValueError('baseline MAE mismatch for ' + run)
    result['baseline_reproduction'] = {run: baseline[SCORE_KEYS[run]] for run in RUNS}
    Path('results/q_intervention_scores.json').write_text(json.dumps(result, indent=2) + chr(10))
    with Path('results/q_intervention_scores.csv').open('w', newline='') as out:
        fields = ['run', 'label', 'prediction_mean', 'bias', 'mae', 'drift_mean', 'drift_sd',
                  'drift_mean_abs', 'anchored_bias', 'anchored_mae', 'anchor_gain']
        writer = csv.DictWriter(out, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(result['summary'], indent=2))


if __name__ == '__main__':
    main()
