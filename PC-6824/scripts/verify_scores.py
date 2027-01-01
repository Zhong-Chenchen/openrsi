"""Rebuild frozen treatment contrasts and intervals, independently of score_frozen.py."""
import csv
from hashlib import sha256
from itertools import combinations
import json
from math import fsum, isclose
from pathlib import Path
import statistics

import numpy as np

BASE = Path('results')
DATA = BASE / 'frozen'
NAMES = ['80', '803', '8036', '803-seed42', '80-long']


def read(path):
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len({r['entry_id'] for r in rows}) == len(rows)
    return rows


def same(a, b):
    assert isclose(a, b, rel_tol=0, abs_tol=1.e-11), (a, b)


def audit(y, pred, saved):
    errors = [abs(u-v) for u, v in zip(pred, y, strict=True)]
    same(statistics.fmean(pred), saved['prediction_mean'])
    same(statistics.fmean(pred) - statistics.fmean(y), saved['bias'])
    same(statistics.fmean(errors), saved['mae'])
    return np.array(errors)


def intervals(changes, saved):
    assert set(changes) == set(saved)
    n = len(next(iter(changes.values())))
    generator = np.random.default_rng(682431)
    sampled = np.empty((len(changes), 1999))
    for i in range(0, 1999, 20):
        index = generator.choice(n, size=(min(20, 1999-i), n), replace=True)
        for j, values in enumerate(changes.values()):
            sampled[j, i:i+len(index)] = values[index].mean(axis=1)
    for (name, values), sample in zip(changes.items(), sampled):
        same(fsum(values)/n, saved[name]['mean'])
        ordered = np.sort(sample)
        for q, endpoint in zip((.025, .975), saved[name]['interval']):
            d = q * 1998
            j = int(d)
            same(ordered[j] * (1-(d-j)) + ordered[j+1] * (d-j), endpoint)
    return len(changes)


def panel(name, labels, report):
    frame = read(DATA / (name + '.csv'))
    n = len(frame)
    assert n == report['n'] == (13863 if name == 'all' else 256)
    if name == 'id':
        assert not any(r['entry_id'] in labels for r in frame)
        truth = [float(r['source_energy']) for r in frame]
    else:
        truth = [labels[r['entry_id']] for r in frame]
    keys = NAMES[:3] if name == 'all' else NAMES
    pred = {k: np.array([float(r[k]) for r in frame]) for k in keys}
    errors = {k: audit(truth, pred[k], report['raw'][k]) for k in keys}
    changes = {}
    pairs = list(combinations(NAMES[:3], 2))
    if name == 'all':
        z = [int(r['hydrogen'])/int(r['sites']) for r in frame]
        same(fsum(z) / n, report['fraction_mean'])
        for a, b in pairs:
            pair = a + '-' + b
            entry = report['anchors'][pair]
            total = fsum(pred[b] - pred[a])
            same(total / n, entry['shift'])
            changes[pair + '.raw_change'] = errors[b] - errors[a]
            for key, weights in [('constant', [1] * n), ('fraction', z)]:
                coef = total / fsum(weights)
                adjusted = [v - coef*w for v, w in zip(pred[b], weights)]
                same(statistics.fmean(adjusted), statistics.fmean(pred[a]))
                loss = audit(truth, adjusted, entry[key])
                changes[pair + '.' + key + '_minus_raw'] = loss - errors[b]
                changes[pair + '.' + key + '_minus_earlier'] = loss - errors[a]
    else:
        for a, b in pairs + [('80', '80-long'), ('80-long', '803'), ('803', '803-seed42')]:
            changes[a + '_to_' + b] = errors[b] - errors[a]
    if name == 'probe':
        forecasts, losses = {}, {}
        assert len(report['variants']) == 32
        for key, saved in report['variants'].items():
            forecasts[key] = np.array([float(r[key]) for r in frame])
            losses[key] = audit(truth, forecasts[key], saved)
        for key, loss in losses.items():
            ref = key.rsplit('.', 1)[0] + '.retrace'
            changes[key + '_minus_retrace'] = loss - losses[ref]
        assert len(report['decompositions']) == 4
        for key, metrics in report['decompositions'].items():
            pair, swap = key.split('.')
            for metric, mapping in [('prediction', forecasts), ('mae', losses)]:
                left, right = (mapping[pair + '.' + side + '.retrace'] for side in 'ab')
                left_swap, right_swap = (mapping[pair + '.' + side + '.' + swap] for side in 'ab')
                total, cross = right-left, left_swap-right_swap
                values = dict(total=total, h=(total+cross)*.5, rest=(total-cross)*.5,
                              interaction=(right-left_swap) - (right_swap-left))
                for factor, amount in values.items():
                    same(statistics.fmean(amount), metrics[metric][factor])
                    if metric == 'mae':
                        changes[key + '.' + factor] = amount
    count = intervals(changes, report['mae_changes'])
    print(name, 'rows', n, 'paired contrasts and 95% intervals checked', count)
    for key in keys:
        print(key, 'bias', report['raw'][key]['bias'], 'MAE', report['raw'][key]['mae'])


def main():
    target = BASE / 'h-labels.csv'
    report = json.loads((BASE / 'scores.json').read_text())
    assert report['draws'] == 1999 and report['seed'] == 682431
    assert sha256(target.read_bytes()).hexdigest() == report['label_sha256']
    manifest = DATA / 'manifest.json'
    assert sha256(manifest.read_bytes()).hexdigest() == report['lock_sha256']
    lock = json.loads(manifest.read_text())
    for root, section in [(DATA, 'tables'), (Path('.'), 'files')]:
        for file, expected in lock[section].items():
            assert sha256((root / file).read_bytes()).hexdigest() == expected
    labels = {r['entry_id']: float(r['e_form']) for r in read(target)}
    assert len(labels) == 13863
    full = read(DATA / 'all.csv')
    assert list(labels) == [r['entry_id'] for r in full]
    index = {r['entry_id']: r for r in full}
    for row in read(DATA / 'probe.csv'):
        for k in NAMES[:3]:
            assert abs(float(row[k]) - float(index[row['entry_id']][k])) < 3.e-5
    for name, key in [('all', 'full'), ('id', 'id'), ('probe', 'probe')]:
        panel(name, labels, report[key])
    print('PASS: pre-score hashes, all model losses, corrections, interventions and row bootstrap intervals')


if __name__ == '__main__':
    main()
