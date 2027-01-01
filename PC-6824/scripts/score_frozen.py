"""One sealed scoring pass or an offline replay with the same frozen predictions."""
import argparse
import csv
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np

FROZEN = Path('results/frozen')
SIZES = ('80', '803', '8036')
RUNS = (*SIZES, '803-seed42', '80-long')
PAIRS = [('80', '803'), ('80', '8036'), ('803', '8036')]
DRAWS = 1999
SEED = 682431


def table(path):
    with path.open(newline='') as src:
        rows = list(csv.DictReader(src))
    return {k: np.array([r[k] for r in rows], dtype=np.int64 if k == 'entry_id' else float)
            for k in rows[0]}


def extract(path, expected, dest, frozen):
    h = sha256()
    with path.open('rb') as src:
        for block in iter(lambda: src.read(1048576), b''):
            h.update(block)
    assert h.hexdigest() == expected
    lookup = {int(key): i for i, key in enumerate(frozen['entry_id'])}
    assert len(lookup) == 13863
    values = np.full(len(lookup), np.nan)
    with path.open(newline='') as src:
        rows = csv.reader(src)
        header = next(rows)
        key, ratio, atoms, energy = map(header.index, ('entry_id', 'ratio_H', 'numbers', 'e_form'))
        for row in rows:
            i = lookup.get(int(row[key]))
            if i is None:
                assert float(row[ratio]) == 0
                continue
            numbers = json.loads(row[atoms])
            assert (len(numbers), numbers.count(1)) == (frozen['sites'][i], frozen['hydrogen'][i])
            assert abs(float(row[ratio]) - numbers.count(1) / len(numbers)) < 1e-6
            assert np.isnan(values[i])
            values[i] = float(row[energy])
            assert math.isfinite(values[i])
    assert np.isfinite(values).all()
    with dest.open('x', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['entry_id', 'e_form'])
        writer.writerows(zip(frozen['entry_id'], values))


def measures(prediction, y):
    residual = prediction - y
    return dict(prediction_mean=float(prediction.mean()), bias=float(residual.mean()),
                mae=float(np.abs(residual).mean()))


def bootstrap(changes):
    # Reset the same stream per panel. All columns on that panel share indices.
    rng = np.random.default_rng(SEED)
    values = np.column_stack(list(changes.values()))
    n, m = values.shape
    simulated = np.empty((DRAWS, m))
    for first in range(0, DRAWS, 32):
        indices = rng.integers(n, size=(min(32, DRAWS - first), n))
        weights = np.array([np.bincount(row, minlength=n) for row in indices], dtype=float)
        simulated[first:first + len(indices)] = weights @ values / n
    intervals = np.quantile(simulated, [0.025, 0.975], axis=0)
    return {name: dict(mean=float(column.mean()), interval=intervals[:, j].tolist())
            for j, (name, column) in enumerate(changes.items())}


def full_frame(frame, y):
    z = frame['hydrogen'] / frame['sites']
    result = {'n': len(y), 'fraction_mean': float(z.mean()),
              'raw': {name: measures(frame[name], y) for name in SIZES}, 'anchors': {}}
    changes = {}
    for a, b in PAIRS:
        pair = a + '-' + b
        shift = float(frame[b].mean() - frame[a].mean())
        result['anchors'][pair] = dict(shift=shift)
        before, after = abs(frame[a] - y), abs(frame[b] - y)
        changes[pair + '.raw_change'] = after - before
        for key, correction in [('constant', shift), ('fraction', shift * z / z.mean())]:
            pred = frame[b] - correction
            assert abs(pred.mean() - frame[a].mean()) < 1e-12
            result['anchors'][pair][key] = measures(pred, y)
            changes[f'{pair}.{key}_minus_raw'] = abs(pred - y) - after
            changes[f'{pair}.{key}_minus_earlier'] = abs(pred - y) - before
    result['mae_changes'] = bootstrap(changes)
    return result


def probe_frame(frame, y, interventions):
    result = dict(n=len(y), raw={name: measures(frame[name], y) for name in RUNS})
    changes = {}
    for a, b in [*PAIRS, ('80', '80-long'), ('80-long', '803'), ('803', '803-seed42')]:
        changes[f'{a}_to_{b}'] = abs(frame[b] - y) - abs(frame[a] - y)
    if interventions:
        result['variants'] = {}
        result['decompositions'] = {}
        for pair in ('80-803', '803-8036'):
            for side in 'ab':
                prefix = f'{pair}.{side}.'
                ref = frame[prefix + 'retrace']
                for key, pred in frame.items():
                    if key.startswith(prefix):
                        result['variants'][key] = measures(pred, y)
                        changes[key + '_minus_retrace'] = abs(pred - y) - abs(ref - y)
            for mode in ['swap_pre', 'swap_post']:
                key = f'{pair}.{mode}'
                cells = [frame[f'{pair}.{name}'] for name in
                         ['a.retrace', 'b.' + mode, 'a.' + mode, 'b.retrace']]
                result['decompositions'][key] = {}
                for metric in ('prediction', 'mae'):
                    aa, ab, ba, bb = [abs(p - y) if metric == 'mae' else p for p in cells]
                    effects = dict(h=((ba - aa) + (bb - ab)) / 2,
                                   rest=((ab - aa) + (bb - ba)) / 2, total=bb - aa,
                                   interaction=bb - ab - ba + aa)
                    np.testing.assert_allclose(effects['h'] + effects['rest'], effects['total'],
                                               atol=1e-12, rtol=0)
                    result['decompositions'][key][metric] = {
                        k: float(v.mean()) for k, v in effects.items()}
                    if metric == 'mae':
                        changes.update({key + '.' + k: v for k, v in effects.items()})
    result['mae_changes'] = bootstrap(changes)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, help='Extract locked labels from the pinned original CSV')
    ap.add_argument('--labels', type=Path, default=Path('results/h-labels.csv'))
    args = ap.parse_args()
    lock = json.loads((FROZEN / 'manifest.json').read_text())
    for base, mapping in [(Path('.'), lock['files']), (FROZEN, lock['tables'])]:
        for name, digest in mapping.items():
            assert sha256((base / name).read_bytes()).hexdigest() == digest, name
    full, probe, control = [table(FROZEN / name) for name in ('all.csv', 'probe.csv', 'id.csv')]
    assert len(full['entry_id']) == 13863 and len(probe['entry_id']) == len(control['entry_id']) == 256
    if args.source:
        extract(args.source, lock['source'], args.labels, full)
    label = table(args.labels)
    np.testing.assert_array_equal(label['entry_id'], full['entry_id'])
    y = label['e_form']
    lookup = dict(zip(full['entry_id'], y))
    assert np.isfinite(y).all() and not set(lookup).intersection(control['entry_id'])
    result = dict(units='eV per atom', draws=DRAWS, seed=SEED,
                  lock_sha256=sha256((FROZEN / 'manifest.json').read_bytes()).hexdigest(),
                  label_sha256=sha256(args.labels.read_bytes()).hexdigest(),
                  full=full_frame(full, y),
                  probe=probe_frame(probe, np.array([lookup[k] for k in probe['entry_id']]), True),
                  id=probe_frame(control, control['source_energy'], False))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
