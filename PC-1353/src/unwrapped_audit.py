"""Check that saved coordinate differences do not contain periodic wrapping jumps."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

from mc import periodic


def audit(folder):
    rows = []
    for stage in (0, 1):
        x = np.load(folder / f'T{stage}' / 'positions.npy', mmap_mode='r')
        box = np.sqrt(x.shape[1])
        delta = x[1:] - x[:-1]
        wrapped = periodic(delta, box)
        mismatch = np.any(np.abs(delta - wrapped) > 1e-9, axis=2)
        rows.append(dict(folder=folder.name, stage=stage, frames=x.shape[0],
                        max_abs=float(np.abs(delta).max()),
                        mismatch_count=int(mismatch.sum()),
                        max_min_image=float(np.abs(wrapped).max())))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', type=Path, nargs='+')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    rows = [row for folder in args.folders for row in audit(folder)]
    args.out.write_text(json.dumps(rows, indent=2) + '\n')
    print('files', len(rows), 'mismatches', sum(row['mismatch_count'] for row in rows),
          'max_abs', max(row['max_abs'] for row in rows))
