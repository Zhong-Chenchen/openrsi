#!/usr/bin/env python3
"""Independent finite-lattice Wick check of the published B7 coefficient."""
import numpy as np


def coefficient(K):
    k = np.array([1., 0., 0.])
    P = np.eye(3) - np.outer(k, k) / np.dot(k, k)
    B = np.einsum('a,ib->iab', k, P) + np.einsum('b,ia->iab', k, P)
    xyz = np.arange(-K, K + 1)
    p = np.stack(np.meshgrid(xyz, xyz, xyz, indexing='ij'), -1).reshape(-1, 3)
    p2 = np.sum(p*p, axis=1)
    p = p[(p2 > 0) & (p2 <= K*K)]
    M = len(p)
    q = k - p
    q2 = np.sum(q*q, axis=1)
    mask = (q2 > 0) & (q2 <= K*K)
    p, q = p[mask], q[mask]
    p2, q2 = np.sum(p*p, axis=1), np.sum(q*q, axis=1)
    Pp = np.eye(3) - p[:, :, None]*p[:, None, :]/p2[:, None, None]
    Pq = np.eye(3) - q[:, :, None]*q[:, None, :]/q2[:, None, None]
    total = np.einsum('iab,icd,nac,nbd->', B, B, Pp, Pq, optimize=True)
    return M, len(p), total/(4*M)


if __name__ == '__main__':
    print('K,modes,triads,finite_lattice_coefficient,continuum_14_over_15,relative_error')
    for K in [4, 8, 16, 32, 48]:
        M, T, c = coefficient(K)
        reference = 14/15
        print(f'{K},{M},{T},{c:.12g},{reference:.12g},{(c/reference)-1:.12g}')
