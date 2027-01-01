"""H-free train/ID split and repeated design from get_ood_scores_vs_size.py."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


def partition(cache):
    has_h = np.load(cache / 'has_h.npy', allow_pickle=False)
    source = np.flatnonzero(~has_h)
    target = np.flatnonzero(has_h)
    perm = np.random.RandomState(0).permutation(source)
    size = int(len(source) * 0.8)
    return perm[-size:], perm[:-size], target


def subset(pool, fraction, seed):
    if fraction == 1:
        return pool
    n = int(len(pool) * fraction)
    if not 0 < n < len(pool):
        raise ValueError(f'Invalid fraction {fraction}')
    return np.random.RandomState(seed).permutation(pool)[-n:]


def repetitions(fraction):
    if fraction >= 0.5:
        return 1
    if fraction > 0.1:
        return 2
    if fraction > 0.01:
        return 4
    if fraction > 0.001:
        return 8
    return 10


def digest(values):
    return sha256(values.astype('<i8').tobytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache', type=Path)
    ap.add_argument('paper', type=Path)
    args = ap.parse_args()
    from sklearn.model_selection import train_test_split

    curve = json.loads(args.paper.read_text())['S19']
    ids = np.load(args.cache / 'ids.npy')
    source_y = np.load(args.cache / 'source_y.npy')
    pool, heldout, hydrogen = partition(args.cache)
    assert np.array_equal(np.flatnonzero(np.isnan(source_y)), hydrogen)
    source = np.flatnonzero(np.isfinite(source_y))
    tr, te = train_test_split(source, train_size=0.8, random_state=0)
    assert np.array_equal(tr, pool) and np.array_equal(te, heldout)
    result = {'pool': len(pool), 'id': len(heldout), 'h': len(hydrogen),
              'pool_ids_sha256': digest(ids[pool]), 'id_ids_sha256': digest(ids[heldout]),
              'h_ids_sha256': digest(ids[hydrogen]), 'sizes': []}
    previous = {}
    for datum in curve:
        frac = datum['fraction']
        fingerprints = []
        for seed in range(repetitions(frac)):
            indices = subset(pool, frac, seed)
            if frac < 1:
                comparison, _ = train_test_split(pool, train_size=frac, random_state=seed)
                assert np.array_equal(indices, comparison)
                if seed in previous:
                    assert np.array_equal(previous[seed], indices[-len(previous[seed]):])
                previous[seed] = indices
            fingerprints.append(digest(ids[indices]))
        result['sizes'].append(dict(fraction=frac, paper_n=datum['n'], csv_n=len(indices),
                                    delta=len(indices)-datum['n'],
                                    sampling_seeds=len(fingerprints), ids_sha256=fingerprints))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
