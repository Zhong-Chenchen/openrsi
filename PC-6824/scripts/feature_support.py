"""CGCNN feature geometry on the actual source alphabets, without any energies."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import sympy as sp

from splits import partition, subset, digest


def table(wheel):
    with ZipFile(wheel) as jarvis:
        data = json.loads(jarvis.read('jarvis/core/atom_init.json'))
    features = np.array([data[str(i)] for i in range(1, 101)], dtype=np.int64)
    assert features.shape == (100, 92) and set(np.unique(features)) == {0, 1}
    return np.column_stack((features, np.ones(100, dtype=np.int64)))


def decompose(source, h):
    weights, _, rank, _ = np.linalg.lstsq(source.T.astype(float), h, rcond=None)
    aligned = weights @ source
    private = h * np.all(source == 0, axis=0)
    invisible = h - aligned - private
    assert np.linalg.norm(source @ invisible, ord=np.inf) < 1e-11
    assert abs(aligned @ invisible) < 1e-11
    return int(rank), aligned, private, invisible


def exact_certificate(source, h):
    # An independent row basis B gives the unique orthogonal projection
    # s = B^T (B B^T)^(-1) B h. Work in Q for this one small matrix.
    rows = sp.Matrix(source.tolist())
    target = sp.Matrix(h.tolist())
    _, pivots = rows.T.rref()
    basis = rows[list(pivots), :]
    coefficients = (basis * basis.T).inv(method='DM') * basis * target
    aligned = basis.T * coefficients
    residual = target - aligned
    assert rows * residual == sp.zeros(rows.rows, 1) and residual.dot(aligned) == 0
    assert residual.dot(residual) > 0
    private = sp.Matrix((h * np.all(source == 0, axis=0)).tolist())
    invisible = residual - private
    assert private.dot(invisible) == 0
    return dict(rank=len(pivots), augmented_with_h_rank=len(pivots) + 1,
                independent_rows=list(pivots), projection_coefficients=list(map(str, coefficients)),
                aligned_norm_sq=str(aligned.dot(aligned)), private_norm_sq=str(private.dot(private)),
                invisible_shared_norm_sq=str(invisible.dot(invisible)),
                total_null_norm_sq=str(residual.dot(residual)))


def alphabet(ptr, z, rows):
    # Gather species without assuming an upper bound on cell size.
    present = np.zeros(101, dtype=bool)
    for first in range(0, len(rows), 16384):
        block = rows[first:first+16384]
        lengths = ptr[block+1] - ptr[block]
        starts = lengths.cumsum() - lengths
        at = np.arange(lengths.sum()) + np.repeat(ptr[block]-starts, lengths)
        present[z[at]] = True
    return np.flatnonzero(present)


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--cache', type=Path, default=Path('local/oqmd'))
    ap.add_argument('--wheel', type=Path, default=Path('local/web/jarvis.whl'))
    args = ap.parse_args()
    assert sha256(args.wheel.read_bytes()).hexdigest() == 'ed6c21c073bf2850a5f626e985d90779f52d50d542c01a4d4e890b8458ded578'
    features = table(args.wheel)
    full_z = np.array(json.loads(Path('results/population.json').read_text())['source_elements'])
    source, h = features[full_z-1], features[0]
    rank, aligned, private, invisible = decompose(source, h)
    certificate = exact_certificate(source, h)
    assert rank == certificate['rank']
    exact_sq = float(sp.Rational(certificate['invisible_shared_norm_sq']))
    assert abs(exact_sq - invisible @ invisible) < 1e-11
    support = {str(k): full_z[source[:, k] != 0].tolist() for k in np.flatnonzero(h[:-1])}
    result = dict(affine_dimension=len(h), active_h_columns_zero_based=support,
                  full_source_certificate=certificate, sizes=[])
    z = np.load(args.cache / 'z.npy', mmap_mode='r')
    ids = np.load(args.cache / 'ids.npy', mmap_mode='r')
    ptr = np.load(args.cache / 'ptr.npy', mmap_mode='r')
    pool, _, _ = partition(args.cache)
    for item in json.loads(Path('results/splits.json').read_text())['sizes']:
        samples = []
        for seed, expected in enumerate(item['ids_sha256']):
            rows = subset(pool, item['fraction'], seed)
            assert digest(ids[rows]) == expected
            elements = alphabet(ptr, z, rows)
            assert 1 not in elements
            rank, _, private, invisible = decompose(features[elements-1], h)
            samples.append(dict(seed=seed, element_count=len(elements), rank=rank,
                                missing=np.setdiff1d(full_z, elements).tolist(),
                                unsupported_active=np.flatnonzero(private).tolist(),
                                residual_shared_sq=round(float(invisible @ invisible), 10)))
        result['sizes'].append(dict(n=item['csv_n'], samples=samples))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
