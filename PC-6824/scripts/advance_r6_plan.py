#!/usr/bin/env python3
"""Freeze the label-blind CUDA design for the r6 natural-scaling runs.

The training entry point remains scripts/train.py.  This manifest records the
exact nested S19 subsets and checks that every H row has a missing source label
before any run is launched.  It never reads an H target for fitting or model
selection.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from splits import digest, partition, subset


FRACTIONS = (0.01, 0.03, 0.1)
SEED = 123
DRAW = 0
EPOCHS = 25
PROBE = 256
MAX_PAIRS = 20_000
BATCH_SIZE = 16


def file_digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, default=Path('local/oqmd'))
    parser.add_argument('--out', type=Path, default=Path('local/advance-r6/design.json'))
    args = parser.parse_args()

    pool, heldout, hydrogen = partition(args.cache)
    source_y = np.load(args.cache / 'source_y.npy', mmap_mode='r')
    ids = np.load(args.cache / 'ids.npy', mmap_mode='r')
    if not np.isnan(source_y[hydrogen]).all():
        raise AssertionError('H rows contain source labels')
    if not np.isfinite(source_y[pool]).all() or not np.isfinite(source_y[heldout]).all():
        raise AssertionError('H-free split contains a non-finite source label')

    code_names = ('train.py', 'alignn_model.py', 'splits.py',
                  'crystal_graph.py', 'neighbors.cpp')
    code = {name: file_digest(Path('scripts') / name) for name in code_names}
    data_names = ('ids.npy', 'ptr.npy', 'z.npy', 'frac.npy', 'cell.npy',
                  'source_y.npy', 'has_h.npy')
    data = {name: file_digest(args.cache / name) for name in data_names}
    runs = []
    for fraction in FRACTIONS:
        train = subset(pool, fraction, DRAW)
        expected = {0.01: 8036, 0.03: 24110, 0.1: 80366}[fraction]
        if len(train) != expected:
            raise AssertionError((fraction, len(train), expected))
        if np.intersect1d(train, hydrogen).size:
            raise AssertionError('H row entered the training subset')
        runs.append({
            'fraction': fraction,
            'n': int(len(train)),
            'draw': DRAW,
            'seed': SEED,
            'epochs': EPOCHS,
            'device': 'cuda',
            'batch_size': BATCH_SIZE,
            'drop_last': True,
            'max_pairs': MAX_PAIRS,
            'probe': PROBE,
            'train_rows_sha256': digest(train),
            'train_entry_ids_sha256': digest(ids[train]),
            'heldout_entry_ids_sha256': digest(ids[heldout]),
            'h_entry_ids_sha256': digest(ids[hydrogen]),
        })

    result = {
        'created_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'protocol': 'S19 nested H-free OQMD ALIGNN reconstruction',
        'label_blind': True,
        'h_label_rule': 'source_y[hydrogen] is checked NaN and never used in fitting or selection',
        'pool_n': int(len(pool)),
        'heldout_id_n': int(len(heldout)),
        'hydrogen_n': int(len(hydrogen)),
        'pool_rows_sha256': digest(pool),
        'heldout_rows_sha256': digest(heldout),
        'hydrogen_rows_sha256': digest(hydrogen),
        'code_sha256': code,
        'cache_sha256': data,
        'runs': runs,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
