"""Independent dense-block Newton solver for count and conditional-odds gravity fits.

Origin effects are eliminated from every Newton system. The input is one
observed matrix, a nonnegative offset or trial count matrix and optional
distance features, including the sign of each covariate.
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import solve
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.special import expit


def fit_dual(observed, base, support, features=(), *, binomial=False):
    """Solve the scores on an estimable support, without an IPF step."""
    a, b = np.where(support & (base > 0))
    rows, i = np.unique(a, return_inverse=True)
    cols, j = np.unique(b, return_inverse=True)
    ni, nj, k = len(rows), len(cols), len(features)
    y = observed[a,b].astype(float)
    offset = base[a,b].astype(float)
    if np.any(y < 0) or (binomial and np.any(y > offset)):
        raise ValueError("Inadmissible outcomes")
    features = np.array([z[a,b] for z in features]).reshape(k,len(i))
    total = y.sum()
    row = np.bincount(i, y)
    col = np.bincount(j, y)
    if np.any(row <= 0) or np.any(col <= 0):
        raise ValueError("Remove zero margins first")
    # One destination effect per connected component fixes the otherwise
    # arbitrary additive split between the two sets of location effects.
    graph = csr_matrix((np.ones(len(i)), (i,ni+j)),shape=(ni+nj,ni+nj))
    ncomp, label = connected_components(graph,directed=False)
    references = [np.argmax(np.where(label[ni:]==c,col,0)) for c in range(ncomp)]
    free = np.setdiff1d(np.arange(nj), references)
    if binomial:
        origin = np.log(row / np.bincount(i, offset-y))
        destination = np.zeros(nj)
    else:
        destination = np.log(col/np.bincount(j,offset))
        origin = np.log(row/np.bincount(i,offset*np.exp(destination[j])))
    gamma = np.zeros(k)
    effective = offset.sum() if binomial else total
    loss = None

    def evaluate(z):
        if binomial:
            prob = expit(z)
            mu = offset * prob
            weight = mu * expit(-z)
            value = (offset @ np.logaddexp(z,0.) - y @ z)/effective
        else:
            mu = offset * np.exp(z)
            weight = mu
            value = (mu.sum() - y @ z)/effective
        return value, mu, weight

    eta = origin[i]+destination[j]
    for it in range(80):
        loss, expected, variance = evaluate(eta)
        residual = expected-y
        gr = np.bincount(i,residual)
        gc = np.bincount(j,residual)
        gs = features @ residual
        margin_err = max(np.max(abs(gr)/row), np.max(abs(gc)/col))
        score_err = float(np.max(np.abs(np.r_[gr,gc,gs]))/effective)
        if margin_err < 2e-9 and score_err < 5e-12:
            fitted = np.zeros(observed.shape)
            fitted[a,b] = expected
            return dict(coef=gamma.tolist(), components=int(ncomp), score=score_err, margin_error=float(margin_err),
                        iterations=it+1, loss=float(loss)), fitted
        vr = np.bincount(i,variance)
        vc = np.bincount(j,variance)
        cross = np.zeros((ni,nj))
        cross[i,j] = variance
        # Build the destination/feature block and its cross-terms with origins.
        m = len(free)
        top = np.zeros((ni,m+k))
        top[:,:m] = cross[:,free]
        bottom = np.zeros((m+k,m+k))
        bottom[:m,:m] = np.diag(vc[free])
        for t, z in enumerate(features):
            top[:,m+t] = np.bincount(i,variance*z)
            bottom[:m,m+t] = np.bincount(j,variance*z)[free]
        bottom[m:,:m] = bottom[:m,m:].T
        bottom[m:,m:] = (features * variance) @ features.T
        other_score = np.r_[gc[free],gs]
        schur = bottom - top.T @ (top / vr[:,None])
        step = solve(schur,other_score - top.T @ (gr/vr),assume_a="pos")
        dr = (gr - top @ step)/vr
        dc = np.zeros(nj)
        dc[free] = step[:m]
        dg = step[m:]
        change = dr[i] + dc[j] + dg @ features
        decrease = residual @ change / effective
        scale = min(1., 4./max(float(np.max(np.abs(change))),1e-12))
        for _ in range(40):
            candidate = eta - scale * change
            if evaluate(candidate)[0] <= loss-0.0001*scale*decrease+2e-14:
                eta = candidate
                gamma -= scale*dg
                break
            scale /= 2
        else:
            raise ArithmeticError(f"Line search stalled at {score_err}, {margin_err}")
    raise ArithmeticError(f"Too many steps, errors {score_err}, {margin_err}, loss {loss}")


def conditional_pair(counts, x, support, *, quadratic=False):
    first, last = np.where(support, counts, 0.)
    features = [-x]
    if quadratic:
        features.append(-(x**2))
    fit, late = fit_dual(last,first+last,support,features,binomial=True)
    early = (first+last)-late
    return fit, np.stack([early,late])


def count_projection(flow, x, support, *, quadratic=False):
    features = [-x]
    if quadratic:
        features.append(-(x**2))
    return fit_dual(flow, np.ones_like(flow), support,features)


def rebalance(base, target, support):
    # Only margins enter the scaling loss. A target can have positive cells
    # outside the kernel support in general. Our pair-total construction
    # guarantees that no observed target cells in this audit are lost.
    assert not np.any((base <= 0) & support & (target > 0))
    return fit_dual(target,base,support)
