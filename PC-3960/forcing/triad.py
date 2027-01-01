"""Exact, unaliased mode sums for small target sets in a periodic DNS.

``u_hat`` must be a 3 x N x N x N complex array of Fourier SERIES
coefficients (FFT normalized by 1/N**3), retaining only integer wavevectors
with abs(k_i) < N/3 and setting the zero mode to zero.  The supplied target
wavevectors must be nonzero and retained.  In a finite cube we enumerate p
and q=k-p as actual integers; q is never wrapped around modulo N.

L comprises |p|<=kf-1, F the six points +-/kf e_i, and H everything else.
Each label XY groups the *ordered* terms X,Y and Y,X (except XX, counted
once), in the unambiguously signed RHS N_k = -i P_k sum[(u_p dot q)u_q].

``triad_groups`` returns nonlinear RHS amplitudes, not energy transfers.
The cross matrices are C[a,b] = g_a dot conjugate(g_b), per target.  Thus
sum(a,b) C[a,b] = |sum_a g_a|**2, and signed interference is 2 Re C[a,b].
Helicity is projected at the target by (I+s i khat x)/2.  Optionally the
source signs of the ordered advecting and advected modes are resolved too.
"""
import numpy as np


LABELS = ('LL', 'LF', 'FF', 'LH', 'FH', 'HH')


def _kind(vectors, kf):
    norms2 = np.sum(vectors*vectors, axis=-1)
    forced = (norms2 == kf*kf) & (np.count_nonzero(vectors, axis=-1) == 1)
    out = np.full(norms2.shape, 2, dtype=np.int8)  # H
    out[norms2 <= (kf-1)**2] = 0  # L, includes zero (which is masked)
    out[forced] = 1  # F
    return out


def _project(vectors, k):
    return vectors - np.sum(vectors*k, axis=-1, keepdims=True)*k/np.dot(k, k)


def _helical(vectors, k, sign):
    norm = np.linalg.norm(k, axis=-1, keepdims=True)
    return (vectors + sign*1j*np.cross(k, vectors)/norm)/2


def _cross_matrix(group_vectors):
    # (target, label, component) -> (target, label, label)
    return np.einsum('tac,tbc->tab', group_vectors, group_vectors.conj())


def triad_groups(u_hat, kf, targets=((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                 source_helicity=False, nu=None, force_hat=None):
    """Return complex RHS groups, their target helicities and cross matrices.

    Dictionary fields: ``targets`` (T,3), ``labels`` tuple, ``groups``
    (T,6,3), ``total`` (T,3), ``helical`` mapping signs +/-1 to (T,6,3),
    ``cross`` (T,6,6), and ``helical_cross`` mapping signs to (T,6,6).
    If requested, ``source_helicity`` has shape (T,6,2,2,3) with source
    signs ordered (-1,+1).  The first sign is the p/advecting velocity and
    the second is the q/advected velocity, independently of the label order.
    To include the complete RHS cross matrix, supply ``nu`` (kinematic
    viscosity), and, if necessary, ``force_hat`` (external force Fourier
    coefficients in the same convention; it is projected).  These extend
    ``rhs_labels``, ``rhs_groups``, ``rhs_total``, ``rhs_cross``,
    ``rhs_helical`` and ``rhs_helical_cross`` with a ``visc`` and/or a
    ``force`` column.  No stationarity or independence is assumed.
    """
    u_hat = np.asarray(u_hat)
    if u_hat.ndim != 4 or u_hat.shape[0] != 3:
        raise ValueError('u_hat must have shape (3,N,N,N)')
    n = u_hat.shape[1]
    if u_hat.shape != (3, n, n, n) or kf < 2 or kf >= n/3:
        raise ValueError('grid must be cubic and 2 <= kf < N/3')
    targets = np.asarray(targets, dtype=int)
    if targets.ndim != 2 or targets.shape[1] != 3:
        raise ValueError('targets must have shape (T,3)')
    if np.any(np.sum(targets**2, axis=1) == 0) or np.any(abs(targets) >= n/3):
        raise ValueError('targets must be nonzero and strictly within 2/3 mask')
    w = np.rint(np.fft.fftfreq(n)*n).astype(int)
    kgrid = np.stack(np.meshgrid(w, w, w, indexing='ij'), axis=-1)
    keep = np.all(abs(kgrid) < n/3, axis=-1) & np.any(kgrid != 0, axis=-1)
    p = kgrid[keep]
    up = np.moveaxis(u_hat[:, keep], 0, -1)
    pclass = _kind(p, kf)
    group = np.zeros((len(targets), 6, 3), dtype=complex)
    sign_terms = (np.zeros((len(targets), 6, 2, 2, 3), dtype=complex)
                  if source_helicity else None)
    code_to_label = {(0,0):0, (0,1):1, (1,1):2,
                     (0,2):3, (1,2):4, (2,2):5}
    for it, k in enumerate(targets):
        q = k-p
        valid = np.all(abs(q) < n/3, axis=1) & np.any(q != 0, axis=1)
        pv, qv, uv = p[valid], q[valid], up[valid]
        vq = u_hat[:, qv[:,0] % n, qv[:,1] % n, qv[:,2] % n].T
        pc = pclass[valid]
        qc = _kind(qv, kf)
        codes = np.stack((np.minimum(pc, qc), np.maximum(pc, qc)), axis=1)
        for (a,b), ilabel in code_to_label.items():
            sel = (codes[:,0] == a) & (codes[:,1] == b)
            if not np.any(sel):
                continue
            term = np.einsum('ij,ij->i', uv[sel], qv[sel])[:,None]*vq[sel]
            group[it, ilabel] = -1j*_project(np.sum(term, axis=0), k)
            if source_helicity:
                for ips, ps in enumerate((-1, 1)):
                    hel_p = _helical(uv[sel], pv[sel], ps)
                    for iqs, qs in enumerate((-1, 1)):
                        hel_q = _helical(vq[sel], qv[sel], qs)
                        term = np.einsum('ij,ij->i', hel_p, qv[sel])[:,None]*hel_q
                        sign_terms[it,ilabel,ips,iqs] = -1j*_project(np.sum(term, axis=0), k)
    hel = {s: _helical(group, targets[:,None,:], s) for s in (-1, 1)}
    result = dict(targets=targets, labels=LABELS, groups=group,
                  total=group.sum(axis=1), helical=hel, cross=_cross_matrix(group),
                  helical_cross={s:_cross_matrix(v) for s,v in hel.items()})
    if source_helicity:
        result['source_helicity'] = sign_terms
    if nu is not None or force_hat is not None:
        rhs = [group]
        rhs_labels = list(LABELS)
        ix = tuple(targets[:, j] % n for j in range(3))
        if nu is not None:
            if nu < 0:
                raise ValueError('nu must be nonnegative')
            uk = u_hat[(slice(None),)+ix].T
            visc = -float(nu)*np.sum(targets**2,axis=1)[:,None]*uk
            rhs.append(visc[:,None,:])
            rhs_labels.append('visc')
        if force_hat is not None:
            force_hat = np.asarray(force_hat)
            if force_hat.shape != u_hat.shape:
                raise ValueError('force_hat must have the same shape as u_hat')
            fk = force_hat[(slice(None),)+ix].T
            fk = np.array([_project(v,k) for v,k in zip(fk,targets)])
            rhs.append(fk[:,None,:])
            rhs_labels.append('force')
        rhs = np.concatenate(rhs,axis=1)
        rhs_hel = {s: _helical(rhs,targets[:,None,:],s) for s in (-1,1)}
        result.update(rhs_labels=tuple(rhs_labels), rhs_groups=rhs,
                      rhs_total=rhs.sum(axis=1), rhs_cross=_cross_matrix(rhs),
                      rhs_helical=rhs_hel,
                      rhs_helical_cross={s:_cross_matrix(v) for s,v in rhs_hel.items()})
    return result
