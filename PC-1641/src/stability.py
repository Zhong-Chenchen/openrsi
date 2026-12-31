"""Finite-Galerkin linear stability audit for the jointly forced stationary family.

The force is held fixed while perturbations evolve.  The matrix is the exact
Fourier linearization of N(w) + d(w), projected to a disk of radius Lambda.
The optional travelling calculation adds c dot grad in the co-moving frame.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigs

from steady import norm2


def modes(Lambda):
    out = []
    for x in range(-Lambda, Lambda + 1):
        for y in range(-Lambda, Lambda + 1):
            if x or y:
                k2 = x*x + y*y
                if k2 <= Lambda*Lambda:
                    out.append((x, y))
    return out


def base_profile(n, theta_sign=1, psi_sign=1, moving=False):
    """Numerical travelling or stationary profile with conjugate partners."""
    a = 2 * (2*n*n + 2*n + 1) / (2*n + 1)
    positive = {
        (-1, 0): -0.5,
        (n, n): complex(n),
        (n+1, n): a*(1-1j)/2 if moving else a/2,
        (0, n): complex(n/2),
        (2, -2*n): complex(theta_sign*n/2),
        (2*n, -n): complex(2*n),
        (1-6*n, 3*n): complex(2*n*psi_sign),
    }
    result = dict(positive)
    for (x, y), value in positive.items():
        result[-x, -y] = value.conjugate()
    return result


def matrix(n, Lambda, theta_sign=1, psi_sign=1, moving=False):
    base = base_profile(n, theta_sign, psi_sign, moving)
    ks = modes(Lambda)
    index = {k: i for i, k in enumerate(ks)}
    rows, cols, data = [], [], []
    nu = 1/n**4
    for q, j in index.items():
        q2 = norm2(q)
        rows.append(j); cols.append(j)
        data.append(-(nu*q2 + (1-nu)*(q2 == 1)))
        if moving:
            rows.append(j); cols.append(j)
            data.append(1j*(q[0] + math.sqrt(2)*q[1]))
        for p, amp in base.items():
            k = p[0] + q[0], p[1] + q[1]
            i = index.get(k)
            if i is None:
                continue
            p2 = norm2(p)
            coeff = (p[1]*q[0] - p[0]*q[1])*(1/p2 - 1/q2)
            rows.append(i); cols.append(j); data.append(complex(coeff)*amp)
    mat = sparse.coo_matrix((data, (rows, cols)), shape=(len(ks), len(ks))).tocsr()
    return mat, ks, base


def symmetry_residual(mat, ks, base, direction):
    vec = np.zeros(len(ks), dtype=complex)
    index = {k: i for i, k in enumerate(ks)}
    for k, amp in base.items():
        if k not in index:
            continue
        vec[index[k]] = 1j*(k[direction])*amp
    denom = np.linalg.norm(vec)
    return float(np.linalg.norm(mat @ vec)/denom) if denom else 0.0


def run_case(n, Lambda, moving, theta_sign=1, psi_sign=1, nev=8):
    mat, ks, base = matrix(n, Lambda, theta_sign, psi_sign, moving)
    vals = eigs(mat, k=nev, which='LR', return_eigenvectors=False,
                tol=1.e-9, maxiter=max(2000, 20*len(ks)))
    vals = sorted(vals, key=lambda z: (z.real, abs(z.imag)), reverse=True)
    positive = [z for z in vals if z.real > 1e-8]
    return dict(n=n, Lambda=Lambda, moving=moving, dimension=len(ks), nnz=mat.nnz,
                max_real=float(vals[0].real), leading=[dict(real=float(z.real), imag=float(z.imag)) for z in vals],
                positive_count=len(positive),
                translation_residual_x=symmetry_residual(mat, ks, base, 0),
                translation_residual_y=symmetry_residual(mat, ks, base, 1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', nargs='+', type=int, default=[16])
    parser.add_argument('--Lambda', nargs='+', type=int)
    parser.add_argument('--nev', type=int, default=8)
    parser.add_argument('--output', type=Path, default=Path('results/stability.json'))
    args = parser.parse_args()
    cases = []
    for n in args.n:
        radii = args.Lambda or [7*n]
        for Lambda in radii:
            for moving in (False, True):
                cases.append(run_case(n, Lambda, moving, nev=args.nev))
    args.output.write_text(json.dumps({'cases': cases}, indent=2)+'\n')
    print(json.dumps({'cases': cases}, indent=2))


if __name__ == '__main__':
    main()
