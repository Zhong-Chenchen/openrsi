"""Local random-scan MC interface and reproducible initial conditions."""
from ctypes import CDLL, c_int, c_double, c_uint64
from pathlib import Path
import time

import numpy as np
from numpy.ctypeslib import ndpointer
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[1]
DIAM = 4.5/13.46
CUTOFF = 10/np.sqrt(np.pi)
WIDTH = DIAM/np.sqrt(24)


def periodic(delta, box):
    return delta - box*np.rint(delta/box)


def hard_disks(n, rng, minimum=1/np.sqrt(np.pi)):
    """Random sequential insertion in a square of area n. Length unit ell."""
    box = np.sqrt(n)
    candidate_pool = np.empty((n,2))
    for i in range(n):
        for _ in range(10000):
            proposed = rng.random(2)*box
            delta = periodic(candidate_pool[:i]-proposed,box)
            if np.all(np.einsum('ij,ij->i',delta,delta) >= minimum**2):
                candidate_pool[i] = proposed
                break
        else:
            raise RuntimeError('Sequential insertion stalled')
    return candidate_pool[rng.permutation(n)]


def crystal(nx, ny):
    """Slightly strained triangular lattice in a square. ny must be even."""
    if ny%2:
        raise ValueError('Need an even number of rows')
    row, col = np.indices((ny,nx))
    return np.stack(((col+0.5*(row%2))/nx,row/ny),axis=-1).reshape(-1,2)*np.sqrt(nx*ny)


def implant(lattice, anchors, scale=1.0):
    """Place anchor IDs first and keep all unmatched lattice sites occupied."""
    box = np.sqrt(len(lattice))
    delta = periodic(anchors[:,None,:]-lattice[None,:,:],box)
    lengths2 = np.einsum('ijk,ijk->ij',delta,delta)
    rows, sites = linear_sum_assignment(lengths2)
    offsets = delta[rows,sites]
    fixed = (lattice[sites]+scale*offsets)%box
    return np.vstack([fixed,np.delete(lattice,sites,axis=0)]),offsets


def advance(position, pins, gamma, seed, frames, stride, *, skin=1.0,
            half_width=WIDTH, cutoff=CUTOFF):
    """Advance in place and return unwrapped samples after each stride."""
    if position.ndim != 2 or position.shape[1]!=2 or not np.isfinite(position).all():
        raise ValueError('Expected finite (n,2) positions')
    n = len(position)
    args = (n,pins,np.sqrt(n),gamma,half_width,cutoff,skin,seed,frames,stride)
    advance_kernel = CDLL(str(ROOT/'.cache/mc.so')).advance
    f64 = ndpointer(dtype=np.float64,flags=('C_CONTIGUOUS','WRITEABLE'))
    advance_kernel.argtypes = [c_int,c_int,c_double,c_double,c_double,c_double,c_double,
                               c_uint64,c_int,c_int,f64,f64,f64]
    advance_kernel.restype = c_int
    output = np.empty((frames,n,2))
    counters = np.empty(4)
    started = time.perf_counter()
    status = advance_kernel(*args,position,output,counters)
    if status:
        raise ValueError('Unsupported kernel arguments '+str(args))
    attempts = (n-pins)*frames*stride
    stats = dict(gamma=gamma,seed=seed,frames=frames,stride=stride,attempts=attempts,
                 accepted=int(counters[0]),acceptance=counters[0]/attempts,
                 jump2_per_attempt=counters[1]/attempts,delta_energy=counters[2],
                 rebuilds=int(counters[3]),wall_s=time.perf_counter()-started)
    return output,stats


def potential(positions, gamma, cutoff=CUTOFF):
    """Independent reference sum, retaining the constant energy of pin-pin bonds."""
    from scipy.spatial import cKDTree
    n = len(positions)
    box = np.sqrt(n)
    pairs = cKDTree(positions%box,boxsize=box).query_pairs(cutoff,output_type='ndarray')
    delta = periodic(positions[pairs[:,0]] - positions[pairs[:,1]],box)
    r = np.linalg.norm(delta,axis=1)
    return gamma * ((r**-3 - cutoff**-3).sum()) / np.pi**1.5
