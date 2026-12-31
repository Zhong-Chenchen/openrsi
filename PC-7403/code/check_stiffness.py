#!/usr/bin/env python3
"""Directly audit the frozen-position angular Jacobian of both dense checkpoints."""
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import eigsh
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
g = .14
for start in (101, 102):
    state = np.loadtxt(ROOT/f'data/base_o02_s{start}.final', skiprows=1)
    n = len(state)
    xy, theta = state[:, :2], state[:, 2]
    L = 10.
    pairs = cKDTree(xy, boxsize=L).query_pairs(1., output_type='ndarray')
    d = xy[pairs[:, 1]]-xy[pairs[:, 0]]
    d -= L*np.floor(d/L+.5)
    pairs = pairs[np.sum(d*d, axis=1) < 1.]
    i, j = pairs.T
    diffs = theta[j]-theta[i]
    weights = np.cos(diffs)
    degrees = np.bincount(i, weights=weights, minlength=n)+np.bincount(j, weights=weights, minlength=n)
    counts = np.bincount(i, minlength=n)+np.bincount(j, minlength=n)
    adj = coo_matrix((np.r_[weights, weights], (np.r_[i,j], np.r_[j,i])), shape=(n,n)).tocsr()
    laplacian = diags(degrees)-adj
    v0 = np.random.default_rng(7403+start).normal(size=n)
    eigenvalue, eigenvector = eigsh(g*laplacian, k=1, which='LA', v0=v0, tol=1e-11)
    lam, q = float(eigenvalue[0]), eigenvector[:, 0]
    residual = np.linalg.norm(g*laplacian@q-lam*q)
    if residual > 1e-7 or lam < g*degrees.max()-1e-8:
        raise AssertionError('Jacobian eigenpair or Rayleigh lower bound failed')

    def torque(angles):
        sine = np.sin(angles[j]-angles[i])
        return g*(np.bincount(i, weights=sine, minlength=n)-np.bincount(j, weights=sine, minlength=n))

    eps = 1e-5
    difference = (torque(theta+eps*q)-torque(theta-eps*q))/(2*eps)
    predicted = -g*laplacian@q
    relative = np.linalg.norm(difference-predicted)/max(np.linalg.norm(predicted), 1.)
    if relative > 1e-7:
        raise AssertionError('independent finite difference does not match Jacobian')
    print(f'start={start} pairs={len(pairs)} max_degree={counts.max()} '
          f'max_weighted_degree={degrees.max():.8f} lambda_max={lam:.8f} '
          f'h_linear_limit={2/lam:.8f} h05_multiplier={1-.05*lam:.8f} '
          f'eigen_residual={residual:.3g} finite_difference_relative_error={relative:.3g}')
print('PASS actual-checkpoint frozen-position angular Jacobians; not a long-time stability theorem')
