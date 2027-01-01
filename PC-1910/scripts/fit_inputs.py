"""Read only permitted training labels for each fit. Store row-indexed predictions."""
import argparse
import csv
from pathlib import Path

import numpy as np

from coverage_sites import SIZES, random_matrices, split
from graphs import Graphs
from structures import CACHE, jarvis_records, mp_records
from uniform import ARCHIVE_HASH, UNARY_HASH, geometry_key


OUT = Path('evidence/estimates')


def training_labels(g, source, order):
    name = f'{source}{order}'
    tr, _, te = split(g, order)
    with np.load(CACHE / f'{geometry_key(name)}_sites.npz') as archive:
        if not np.array_equal(archive['tr'], tr) or not np.array_equal(archive['te'], te):
            raise ValueError('Coverage and predictor rows differ')
    path = CACHE / f'{name}_train.npz'
    if not path.exists():
        if source == 'U':
            raise FileNotFoundError('Create the reference-consistent prefixes with uniform.py first')
        target = np.full(len(tr), np.nan)
        at = {int(row): i for i, row in enumerate(tr)}
        if source == 'J':
            data = jarvis_records()
            for row, i in at.items():
                if data[row]['jid'] != g.ids[row]:
                    raise ValueError(f'Misaligned JARVIS record {row}')
                target[i] = data[row]['formation_energy_peratom']
        elif source == 'M':
            for row, record in enumerate(mp_records()):
                if row in at:
                    if g.ids[row] != f'MProw-{row}':
                        raise ValueError(f'Misaligned MP record {row}')
                    target[at[row]] = record[1]
        else:
            raise ValueError(source)
        if not np.isfinite(target).all():
            raise ValueError('Invalid training labels')
        tmp = path.with_suffix('.part.npz')
        np.savez(tmp, rows=tr, target=target)
        tmp.replace(path)
    with np.load(path) as saved:
        if not np.array_equal(saved['rows'], tr):
            raise ValueError('Wrong cached labels')
        if source == 'U' and (str(saved['source']) != ARCHIVE_HASH or str(saved['unary']) != UNARY_HASH):
            raise ValueError('Stale reference table or JARVIS training source')
        target = saved['target']
        if target.shape != tr.shape or not np.isfinite(target).all():
            raise ValueError('Wrong training target shape or nonfinite values')
        return tr, te, target


def save(name, size, model, te, **columns):
    if any(values.shape != te.shape or not np.isfinite(values).all() for values in columns.values()):
        raise ValueError('Incomplete or invalid predictions')
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f'{name}-{size}-{model}.csv'
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', newline='') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow(['row', *columns])
        for i, row in enumerate(te):
            out.writerow([row, *(float(pred[i]) for pred in columns.values())])
    tmp.replace(path)
    print('saved', path, len(te), flush=True)


def frozen_features(g, rows):
    """Memory-bounded multiplication of the independent sparse periodic graph."""
    _, w, bias = random_matrices(len(g.alphabet))
    out = np.empty((len(rows), g.x.shape[1] + len(bias)))
    counts = np.diff(g.offsets)
    for off in range(0, len(rows), 256):
        ids = rows[off:off + 256]
        x = g.x[g.sites(ids)]
        response = np.tanh(x @ w + bias) / 16.
        first = np.r_[0, np.cumsum(counts[ids])[:-1]]
        block = out[off:off + len(ids)]
        dim = g.x.shape[1]
        block[:, :dim] = np.add.reduceat(x.toarray(), first, axis=0)
        block[:, dim:] = np.add.reduceat(response, first, axis=0)
        block /= counts[ids, None]
    return out


def ridge(g, source, order):
    name = f'{source}{order}'
    tr, te, target = training_labels(g, source, order)
    features = frozen_features(g, np.r_[tr, te])
    for size in SIZES:
        x = features[:size]
        y = target[:size]
        mean = x.mean(axis=0)
        centered = x - mean
        normal = centered.T @ centered + .015 * np.eye(x.shape[1])
        rhs = centered.T @ (y - y.mean())
        weights = np.linalg.solve(normal, rhs)
        residual = np.linalg.norm(normal @ weights - rhs) / np.linalg.norm(rhs)
        print(name, size, 'ridge normal equation relative residual', residual)
        prediction = y.mean() + (features[len(tr):] - mean) @ weights
        save(name, size, 'frozen', te, frozen=prediction)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=['J', 'M', 'U'])
    parser.add_argument('--orders', type=int, choices=[4, 5], nargs='+', default=[5, 4])
    args = parser.parse_args()
    graphs = Graphs.load(geometry_key(args.source))
    for order in args.orders:
        ridge(graphs, args.source, order)
