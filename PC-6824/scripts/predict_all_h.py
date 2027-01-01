"""Compute all H predictions from one source-only checkpoint, with resumable shards."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import multiprocessing
from pathlib import Path

import numpy as np
import torch

from alignn_model import cgcnn_table
from check_pathways import CACHE, WHEEL, fit
from crystal_graph import CrystalGraphs
from splits import digest, partition
from train import predict


def predict_blocks(task):
    checkpoint, folder, indices = task
    torch.set_num_threads(1)
    pool, heldout, target = partition(CACHE)
    rng = np.random.RandomState(6824)
    rng.permutation(heldout)
    ordered = rng.permutation(target)
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')
    model, _, _, config = fit(checkpoint, ids, pool)
    assert config['seed'] == 123 and config['epochs'] == 25 and config['draw'] == 0
    table = cgcnn_table(WHEEL)
    graphs = CrystalGraphs(CACHE)
    for i in indices:
        rows = ordered[i * 256:(i + 1) * 256]
        path = folder / f'{i:02}.npz'
        if not path.exists():
            values = predict(model, table, graphs, rows, config['max_pairs'])
            assert len(values) == len(rows) and np.isfinite(values).all()
            with path.with_suffix('.tmp').open('wb') as out:
                np.savez(out, rows=rows, prediction=values)
            path.with_suffix('.tmp').replace(path)
        with np.load(path, allow_pickle=False) as data:
            np.testing.assert_array_equal(data['rows'], rows)
            if i == 0:
                with np.load(checkpoint / 'probes.npz', allow_pickle=False) as probes:
                    np.testing.assert_array_equal(data['rows'], probes['h_rows'])
                    np.testing.assert_allclose(data['prediction'], probes['h_pred'], rtol=1e-5, atol=1e-5)
        print(checkpoint.name, i, len(rows), flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('checkpoint', type=Path)
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    model_hash = sha256((args.checkpoint / 'latest.pt').read_bytes()).hexdigest()
    folder = args.checkpoint / ('all-h-' + model_hash)
    folder.mkdir(exist_ok=True)
    _, _, target = partition(CACHE)
    assert len(target) == 13863
    count = (len(target) + 255) // 256
    blocks = [(args.checkpoint, folder, range(i, count, args.workers)) for i in range(args.workers)]
    if args.workers == 1:
        predict_blocks(blocks[0])
    else:
        with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context('spawn')) as pool:
            list(pool.map(predict_blocks, blocks))
    values = np.full(len(target), np.nan)
    for i in range(count):
        with np.load(folder / f'{i:02}.npz', allow_pickle=False) as data:
            positions = np.searchsorted(target, data['rows'])
            np.testing.assert_array_equal(target[positions], data['rows'])
            values[positions] = data['prediction']
    assert np.isfinite(values).all()
    assert sha256((args.checkpoint / 'latest.pt').read_bytes()).hexdigest() == model_hash
    ids = np.load(CACHE / 'ids.npy', mmap_mode='r')[target]
    np.savez(args.checkpoint / 'all_h.npz', ids=ids, prediction=values, checkpoint=model_hash)
    print('Complete', args.checkpoint.name, len(ids), digest(ids), values.mean(), flush=True)


if __name__ == '__main__':
    main()
