"""Finite spherical Galerkin equilibrium and exact curvature via Wick's theorem.

Fourier convention: u(x)=sum_k u_k exp(i k.x), zero mean, 2*pi box.
E=0.5 sum_k |u_k|^2, H=0.5 sum_k u_k^*.i k cross u_k. Both signs of k
are included. The expectation of either is specified, not each realization.
"""
from functools import lru_cache
import numpy as np
from scipy.optimize import brentq


@lru_cache(None)
def modes(K):
    K = int(K)
    n = np.arange(-K, K + 1)
    p = np.stack(np.meshgrid(n, n, n, indexing='ij'), -1).reshape(-1, 3)
    p2 = np.einsum('ni,ni->n', p, p)
    return p[(p2 > 0) & (p2 <= K*K)]


def projectors(p):
    """Return P, i p-cross/|p|; eigenprojectors are (P +/- J)/2."""
    p = np.asarray(p, dtype=float)
    p = np.atleast_2d(p)
    r = np.linalg.norm(p, axis=1)
    if np.any(r == 0):
        raise ValueError('zero mode has no helical decomposition')
    n = p/r[:, None]
    P = np.eye(3) - n[:, :, None]*n[:, None, :]
    W = np.zeros_like(P)
    W[:, 0, 1], W[:, 0, 2] = -n[:, 2], n[:, 1]
    W[:, 1, 0], W[:, 1, 2] = n[:, 2], -n[:, 0]
    W[:, 2, 0], W[:, 2, 1] = -n[:, 1], n[:, 0]
    return P, 1j*W


def parameters(K, E, H=None, Kr=None):
    """Return alpha, Kr and implied H, where Kr=-beta*K/alpha.

    If H is supplied, derive Kr by matching expected H/(K E) on the exact
    finite lattice. Otherwise require Kr with |Kr|<1. Kr and H are alternative
    inputs: passing both is rejected, avoiding an ambiguous fit.
    """
    if int(K) != K or K < 1 or not np.isfinite(E) or E <= 0:
        raise ValueError('K must be a positive integer and E positive')
    if (H is None) == (Kr is None):
        raise ValueError('supply precisely one of H and Kr')
    r = np.linalg.norm(modes(K), axis=1)/K

    def sums(t):
        plus, minus = 1/(1-t*r), 1/(1+t*r)
        return 0.5*np.sum(plus+minus), 0.5*np.sum(K*r*(plus-minus))

    if H is not None:
        if not np.isfinite(H) or abs(H) >= K*E:
            raise ValueError('normalizable canonical equilibrium requires |H|<K*E')
        target = H/(K*E)
        def f(t):
            se, sh = sums(t)
            return sh/(K*se)-target
        Kr = brentq(f, -1+1e-13, 1-1e-13, xtol=1e-14)
    if not np.isfinite(Kr) or abs(Kr) >= 1:
        raise ValueError('normalizable equilibrium requires |Kr|<1')
    se, sh = sums(Kr)
    alpha = se/E
    return float(alpha), float(Kr), float(sh/alpha)


def covariance(p, K, alpha, Kr):
    p = np.atleast_2d(np.asarray(p, dtype=float))
    r = np.linalg.norm(p, axis=1)
    P, J = projectors(p)
    vp = 1/(alpha*(1-Kr*r/K))
    vm = 1/(alpha*(1+Kr*r/K))
    return 0.5*(vp+vm)[:, None, None]*P + 0.5*(vp-vm)[:, None, None]*J


def predict(K, E, k, *, H=None, Kr=None):
    """Return curvature time and variance for a single nonzero integer k.

    Includes Cartesian trace, + and - helical outputs, exact finite integer
    triads and canonical-fit H or Kr. The forcing, viscosity, non-Gaussianity,
    k>K interactions and any mean flow are not part of this equilibrium model.
    """
    k = np.asarray(k, dtype=float)
    if k.shape != (3,) or np.any(k != np.rint(k)) or not 0 < np.linalg.norm(k) <= K:
        raise ValueError('k must be a nonzero integer vector inside the sphere')
    alpha, Kr, fitted_H = parameters(K, E, H=H, Kr=Kr)
    p = modes(K).astype(float)
    q = k-p
    q2 = np.sum(q*q, axis=1)
    keep = (q2 > 0) & (q2 <= K*K)
    p, q = p[keep], q[keep]
    Cp, Cq = covariance(p, K, alpha, Kr), covariance(q, K, alpha, Kr)
    P, J = (x[0] for x in projectors(k))
    B = np.einsum('a,ib->iab', k, P) + np.einsum('b,ia->iab', k, P)
    # Gaussian Isserlis/Wick expansion; symmetric B accounts for exchange.
    D = 0.5*np.einsum('iab,jcd,nac,nbd->ij', B, B, Cp, Cq, optimize=True)
    C = covariance(k, K, alpha, Kr)[0]
    out = {'K': int(K), 'E': float(E), 'H': fitted_H, 'Kr': Kr, 'alpha': alpha,
           'k': k.astype(int).tolist(), 'triads': len(p), 'channels': {}}
    for name, W in [('total', P), ('plus', 0.5*(P+J)), ('minus', 0.5*(P-J))]:
        u = np.einsum('ij,ji->', W, C).real
        d = np.einsum('ij,ji->', W, D).real
        out['channels'][name] = {'u2': float(u), 'd2': float(d),
                                  'tau': float(np.sqrt(u/d))}
    return out
