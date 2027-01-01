"""Build species-resolved periodic sums from structure fields with bounded memory."""
import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

from structures import CACHE, formula, jarvis_geometry, mp_geometry


def neighbors(lattice, positions, cutoff=4.):
    """Directed image edges. Lattice vectors are rows, coordinates are Cartesian."""
    lat = np.asarray(lattice, dtype=float)
    inv = np.linalg.inv(lat)
    x = (np.asarray(positions) @ inv % 1.) @ lat
    limits = np.ceil(cutoff * np.linalg.norm(inv, axis=0)).astype(int)
    offsets = np.stack(np.meshgrid(*(np.arange(-k, k + 1) for k in limits),
                                   indexing='ij'), axis=-1).reshape(-1, 3)
    points = ((offsets @ lat)[:, None, :] + x[None, :, :]).reshape(-1, 3)
    images = cKDTree(points)
    edges = cKDTree(x).sparse_distance_matrix(images, cutoff, output_type='coo_matrix')
    valid = edges.data > 1e-6
    if int((~valid).sum()) != len(x):
        raise ValueError('Coincident sites detected')
    return edges.row[valid], edges.col[valid] % len(x), edges.data[valid]


def aggregate(elements, lattice, positions, encoding):
    """One central and two neighbor blocks, retaining only species in this cell."""
    z = np.array([encoding.setdefault(e, len(encoding)) for e in elements], dtype=np.int32)
    unique, local = np.unique(z, return_inverse=True)
    k, n = len(unique), len(z)
    src, dst, r = neighbors(lattice, positions)
    edge_index = src * k + local[dst]
    values = np.empty((n, 1 + 2 * k))
    values[:, 0] = 1.
    for b, center in enumerate((1.9, 3.0)):
        weights = np.exp(-0.5 * ((r - center) / .46)**2) * np.minimum(1., (4 - r) * 2) / 3
        sums = np.bincount(edge_index, weights, minlength=n * k)
        values[:, 1 + k*b:1 + k*(b+1)] = sums.reshape(n, k)
    # Encode the species and the channel separately until all species are known.
    cols = np.empty(values.shape, dtype=np.int32)
    cols[:, 0] = 3 * z
    cols[:, 1:1+k] = 3 * unique + 1
    cols[:, 1+k:] = 3 * unique + 2
    return values, cols, len(r)


def build(rows, destination):
    encoding = {}
    identifiers, counts, widths = [], [], []
    values, columns = [], []
    edge_count = 0
    for i, (identifier, elements, lattice, positions) in enumerate(rows, 1):
        val, col, edges = aggregate(elements, lattice, positions, encoding)
        if not np.isfinite(val).all() or len(positions) != len(elements):
            raise ValueError(identifier)
        identifiers.append(identifier)
        counts.append(len(elements))
        widths.append(val.shape[1])
        values.append(val.ravel())
        columns.append(col.ravel())
        edge_count += edges
        if i % 10000 == 0:
            print('processed', i, 'directed edges', edge_count, flush=True)
    if len(identifiers) != len(set(identifiers)):
        raise ValueError('Duplicate IDs')
    alphabet = np.array(sorted(encoding))
    rank = np.argsort(np.array(list(encoding))).argsort().astype(np.int32)
    c = np.concatenate(columns)
    columns.clear()
    indices = rank[c // 3] + (c % 3) * len(encoding)
    del c
    ptr = np.r_[0, np.cumsum(np.repeat(widths, counts), dtype=np.int64)]
    data = np.concatenate(values)
    values.clear()
    if ptr[-1] != len(data) or len(data) != len(indices):
        raise ValueError('Invalid sparse storage')
    offsets = np.r_[0, np.cumsum(counts)]
    print('records', len(counts), 'sites', offsets[-1], 'species', len(encoding),
          'directed edges', edge_count, 'stored coefficients', len(data))
    destination.parent.mkdir(exist_ok=True, parents=True)
    tmp = destination.with_suffix('.part.npz')
    np.savez(tmp, ids=np.asarray(identifiers), alphabet=alphabet, offsets=offsets,
             indptr=ptr, indices=indices, data=data)
    tmp.replace(destination)


@dataclass
class Graphs:
    ids: np.ndarray
    alphabet: np.ndarray
    offsets: np.ndarray
    x: csr_matrix
    central: np.ndarray
    keys: list

    @classmethod
    def load(cls, source):
        with np.load(CACHE / f'{source}.npz') as data:
            ids = data['ids']
            alphabet = data['alphabet']
            offsets = data['offsets']
            x = csr_matrix((data['data'], data['indices'], data['indptr']),
                           shape=(offsets[-1], 3 * len(alphabet)))
        central = x.indices[x.indptr[:-1]]
        symbols = alphabet[central].tolist()
        keys = [formula(symbols[a:b]) for a, b in zip(offsets, offsets[1:])]
        x.sort_indices()
        return cls(ids, alphabet, offsets, x, central, keys)

    def sites(self, ids):
        counts = np.diff(self.offsets)[ids]
        starts = self.offsets[ids] - np.r_[0, counts.cumsum()[:-1]]
        return np.repeat(starts, counts) + np.arange(counts.sum())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=['J', 'M'])
    args = parser.parse_args()
    rows = jarvis_geometry() if args.source == 'J' else mp_geometry()
    build(rows, CACHE / f'{args.source}.npz')
