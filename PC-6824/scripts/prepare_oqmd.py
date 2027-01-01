"""Build a label-isolated, memory-mappable OQMD21 cache in CSV row order."""
import argparse
from array import array
from collections import Counter
import csv
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import sys

import numpy as np


SHA256 = '1b27be26250a2ed4b812a150b4d6a97cfd41401624c25a1b8da7f976ef7a0a30'


def hash_file(path):
    digest = sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda: src.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def parse(csv_path):
    ids = array('q')
    ptr = array('q', [0])
    numbers = array('B')
    lattice = array('d')
    positions = array('d')
    source_energy = array('d')
    masks = array('b')
    exclusions = Counter()
    metadata = Counter()
    with csv_path.open(newline='') as stream:
        rows = csv.reader(stream)
        header = next(rows)
        id_col, cell_col, pos_col, z_col, n_col, h_col, y_col = map(header.index,
            ['entry_id', 'cell', 'positions', 'numbers', 'natoms', 'ratio_H', 'e_form'])
        for line, row in enumerate(rows, start=1):
            z = json.loads(row[z_col])
            n = len(z)
            if not row[n_col]:
                metadata['metadata_natoms_missing'] += 1
            elif n != float(row[n_col]):
                metadata['metadata_natoms_differs_from_coordinates'] += 1
            hydrogen_fraction = float(row[h_col])
            if (hydrogen_fraction > 0) != (1 in z) or not isfinite(hydrogen_fraction):
                raise ValueError(f'H membership mismatch at record {line}')
            if abs(z.count(1) / n - hydrogen_fraction) > 1e-6:
                metadata['ratio_H_differs_from_coordinates'] += 1
            # Never parse the H formation-energy field, including for filtering.
            has_h = 1 in z
            if has_h:
                energy = float('nan')
            else:
                energy = float(row[y_col] or 'nan')
                if not isfinite(energy):
                    exclusions['nonfinite_source_energy'] += 1
                    continue
                if energy >= 5:
                    exclusions['source_energy_ge_5'] += 1
                    continue
            cell = json.loads(row[cell_col])
            pos = json.loads(row[pos_col])
            if (len(pos) != n or len(cell) != 3 or
                    any(len(v) != 3 for v in cell + pos)):
                raise ValueError(f'Coordinate shape at record {line}')
            ids.append(int(row[id_col]))
            source_energy.append(energy)
            masks.append(has_h)
            numbers.extend(z)
            ptr.append(len(numbers))
            for v in cell:
                lattice.extend(v)
            for v in pos:
                positions.extend(v)
            if line % 200000 == 0:
                print(f'Parsed {line} structures', file=sys.stderr, flush=True)
    arrays = dict(ids=np.asarray(ids), ptr=np.asarray(ptr), z=np.asarray(numbers),
                  cell=np.asarray(lattice).reshape(-1, 3, 3),
                  frac=np.asarray(positions).reshape(-1, 3),
                  source_y=np.asarray(source_energy), has_h=np.asarray(masks).view(np.bool_))
    return arrays, dict(exclusions), dict(metadata)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv', type=Path)
    ap.add_argument('out', type=Path)
    args = ap.parse_args()
    if hash_file(args.csv) != SHA256:
        raise ValueError('Use the pinned Axy database revision')
    data, exclusions, metadata = parse(args.csv)
    ids = data['ids']
    has_h = data['has_h']
    if len(np.unique(ids)) != len(ids):
        raise ValueError('Duplicate entry_id')
    assert np.array_equal(np.isnan(data['source_y']), has_h)
    assert np.isfinite(data['cell']).all() and np.isfinite(data['frac']).all()
    assert np.array_equal(np.add.reduceat(data['z'] == 1, data['ptr'][:-1]) > 0, has_h)
    report = dict(csv_sha256=SHA256, source_exclusions=exclusions, kept=len(ids),
                  metadata_discrepancies=metadata,
                  hydrogen=int(has_h.sum()), h_free=int((~has_h).sum()),
                  n_atoms=len(data['z']), max_sites=int(np.diff(data['ptr']).max()),
                  source_elements=np.unique(data['z'][np.repeat(~has_h, np.diff(data['ptr']))]).tolist(),
                  order_sha256=sha256(ids.astype('<i8').tobytes()).hexdigest())
    args.out.mkdir(exist_ok=True, parents=True)
    for name, arr in data.items():
        np.save(args.out / name, arr, allow_pickle=False)
    text = json.dumps(report, indent=2) + '\n'
    (args.out / 'manifest.json').write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
