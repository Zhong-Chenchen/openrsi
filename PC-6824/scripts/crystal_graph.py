"""Local directed periodic multigraphs from the structure-only OQMD cache.

Build the native kernel explicitly from the project directory (GCC on x86 with FMA):
    mkdir -p local/graph_build
    g++ -std=c++17 -O3 -mfma -ffp-contract=off -fPIC -shared \
        scripts/neighbors.cpp -o local/graph_build/neighbors.so
Omit -mfma on hardware without FMA support.
"""
from __future__ import annotations

import ctypes
from functools import lru_cache
from operator import index
from pathlib import Path

import numpy as np


@lru_cache(maxsize=1)
def _kernel():
    binary = Path(__file__).resolve().parents[1] / 'local/graph_build/neighbors.so'
    if not binary.is_file():
        raise FileNotFoundError(f'Build {binary} first, see crystal_graph.py for the command')
    func = ctypes.CDLL(str(binary)).crystal_edges
    integer = ctypes.c_int
    buf = ctypes.c_void_p
    func.argtypes = [integer, integer, buf, buf, integer, buf, buf, buf]
    func.restype = integer
    return func


def _edges(frac: np.ndarray, cell: np.ndarray, k: int):
    """Return edges for fractional row vectors and a lattice whose rows are vectors."""
    frac = np.ascontiguousarray(frac, dtype=np.float64)
    cell = np.ascontiguousarray(cell, dtype=np.float64)
    n = len(frac)
    if not n or frac.shape != (n, 3) or cell.shape != (3, 3):
        raise ValueError('Expected nonempty fractional coordinates (N,3) and lattice (3,3)')
    if not 1 <= k <= 4_000_000:
        raise ValueError('k must be positive and fit the neighbor search limit')
    # The count can exceed twice k per site when an entire shell is tied.
    capacity = min(n * (2 * k + 4), 4_000_000)
    while True:
        src = np.empty(capacity, dtype=np.int64)
        dst = np.empty(capacity, dtype=np.int64)
        r = np.empty((capacity, 3), dtype=np.float32)
        size = _kernel()(n, k, frac.ctypes.data, cell.ctypes.data, capacity,
                         src.ctypes.data, dst.ctypes.data, r.ctypes.data)
        if size == -1:
            raise ValueError('Invalid lattice or fractional coordinates')
        if size == -2:
            raise MemoryError('Periodic image search exceeds working memory limit')
        if size <= capacity:
            return src[:size], dst[:size], r[:size]
        capacity = size


class CrystalGraphs:
    """Index by cache row. Return Z, local source, local target and displacement (Å)."""

    def __init__(self, cache: Path, k: int = 12):
        self.k = index(k)
        self.ptr, self.z, self.frac, self.cell = (
            np.asarray(np.load(Path(cache) / f'{name}.npy', mmap_mode='r'))
            for name in ('ptr', 'z', 'frac', 'cell')
        )
        if (len(self.ptr) != len(self.cell) + 1 or self.ptr[-1] != len(self.frac)
                or len(self.z) != len(self.frac)):
            raise ValueError('Mismatched structure cache dimensions')

    def __len__(self):
        return len(self.cell)

    def __getitem__(self, i: int):
        i = index(i)
        if i < 0:
            i += len(self)
        if not 0 <= i < len(self):
            raise IndexError(i)
        start, stop = self.ptr[i:i + 2]
        z = self.z[start:stop].astype(np.int64)
        src, dst, r = _edges(self.frac[start:stop], self.cell[i], self.k)
        return z, src, dst, r
