"""Exact zero-mask and positive-value likelihoods using discrete copula rectangles."""
from dataclasses import dataclass

import numpy as np
from scipy import optimize, special
from scipy.spatial import cKDTree

from spatial import sphere


def ordered_neighbors(xyz, k=8):
    """Earlier nearest neighbors, row i can only use indices below i."""
    n = len(xyz)
    indices = np.zeros((n, k), dtype=int)
    dist = np.full((n, k), np.inf)
    for i in range(1, n):
        delta = xyz[:i] - xyz[i]
        d2 = np.einsum('ij,ij->i', delta, delta)
        m = min(i, k)
        keep = np.argpartition(d2, m - 1)[:m]
        indices[i, :m] = keep
        dist[i, :m] = np.sqrt(d2[keep])
    return indices, dist


def rectangle(theta, lo, mass, prior_lo, prior_mass):
    """Frank copula rectangle probability divided by the independent mass.

    Use L(u,v)/theta and log1p of a cross-ratio increment. No subtraction of
    nearly identical values of the bivariate CDF in small count cells.
    """
    if theta == 0:
        return np.ones_like(prior_lo)

    def scaled_l(u, v):
        return (np.exp(-theta * u) * v * special.exprel(-theta * v)
                + np.exp(-theta * v) * (1 - v) * special.exprel(-theta * (1 - v)))

    width_product = mass * prior_mass
    num = (special.exprel(-theta) * np.exp(-theta * (lo + prior_lo))
           * special.exprel(-theta * mass) * special.exprel(-theta * prior_mass))
    den = scaled_l(lo, prior_lo) * scaled_l(lo + mass, prior_lo + prior_mass)
    r = num / den
    change = theta * width_product * r
    return r * np.divide(np.log1p(change), change, out=np.ones_like(change), where=change != 0)


@dataclass
class Layer:
    index: np.ndarray
    distance: np.ndarray

    def weights(self, log_range):
        used = np.isfinite(self.distance).sum(axis=1).clip(1)
        return np.exp(-self.distance / np.exp(log_range)) / used[:, None]

    def multiplier(self, theta, weights, lo, mass, new_lo=None, new_mass=None):
        a = lo if new_lo is None else new_lo
        b = mass if new_mass is None else new_mass
        if theta == 0:
            return np.ones_like(a)
        ratio = rectangle(theta, a[:, None], b[:, None], lo[self.index], mass[self.index])
        return 1 + np.sum(weights * (ratio - 1), axis=1)


def margins(xlog, y, p):
    log_mu = p[0] + p[1] * xlog
    log_size = p[2] + p[3] * xlog
    size = np.exp(log_size)
    log_p0 = -size * np.logaddexp(0., log_mu - log_size)
    positive = y > 0
    count = y[positive]
    r = size[positive]
    log_odds = (log_mu - log_size)[positive]
    log_mass = (special.gammaln(count + r) - special.gammaln(r) - special.gammaln(count + 1)
                + log_p0[positive] - count * np.logaddexp(0., -log_odds))
    pr_pos = -np.expm1(log_p0)
    log_cond = log_mass - np.log(pr_pos[positive])
    lower = 1 - special.betainc(count, r, special.expit(log_odds)) / pr_pos[positive]
    lower[count == 1] = 0.
    mass = np.exp(log_cond)
    lower = np.clip(lower, 0., np.maximum(0., 1 - mass))
    return log_p0, log_cond, lower, mass


class SpatialCounts:
    """Two sequential layers with the same size-dependent negative binomial margins."""
    def __init__(self, x, y, coords, k=8, descending=False):
        order = np.argsort(-x if descending else x, kind='stable')
        self.x = np.asarray(x, float)[order]
        self.y = np.asarray(y, float)[order]
        self.xyz = sphere(coords[order])
        self.center = np.log(x).mean()
        self.t = np.log(self.x) - self.center
        self.n = len(self.x)
        self.pos = self.y > 0
        self.status = Layer(*ordered_neighbors(self.xyz, k))
        self.amount = Layer(*ordered_neighbors(self.xyz[self.pos], k))
        self.bounds = [(-10., 10.), (.1, 2.2), (-4., 7.), (-1.5, 1.5),
                       (0., 24.), (0., 24.), (np.log(1.), np.log(2500.))]

    def likelihood(self, p, scores=False):
        log0, log_mark, lower, mass = margins(self.t, self.y, p)
        q = np.exp(log0)
        status_lo = np.where(self.pos, q, 0.)
        status_mass = np.where(self.pos, -np.expm1(log0), q)
        ws = self.status.weights(p[6])
        wm = self.amount.weights(p[6])
        fs = self.status.multiplier(p[4], ws, status_lo, status_mass)
        fm = self.amount.multiplier(p[5], wm, lower, mass)
        ls = np.sum(np.where(self.pos, np.log(-np.expm1(log0)), log0) + np.log(fs))
        lm = np.sum(log_mark + np.log(fm))
        if not scores:
            return ls, lm
        zero = np.zeros_like(q)
        zero_pred = q * self.status.multiplier(p[4], ws, status_lo, status_mass, zero, q)
        mark_lo = lower * self.amount.multiplier(p[5], wm, lower, mass, zero[self.pos], lower)
        left = np.zeros_like(q)
        left[self.pos] = zero_pred[self.pos] + (1 - zero_pred[self.pos]) * mark_lo
        delta = np.where(self.pos, 1 - zero_pred, zero_pred)
        delta[self.pos] *= mass * fm
        assert np.all((left >= -1e-9) & (left + delta <= 1 + 1e-8))
        assert abs(np.log(delta).sum() - ls - lm) < 1.e-5
        return left, delta, zero_pred

    def scores(self, p):
        """Return sequential PIT intervals and the fitted zero probabilities."""
        return self.likelihood(p, scores=True)

    def fit(self, fixed=None, iid=False, start=None):
        bounds = list(self.bounds)
        if fixed is not None:
            bounds[1] = (fixed, fixed)
        if iid:
            bounds[4:] = [(0., 0.), (0., 0.), (np.log(100.), np.log(100.))]
        if start is None:
            initial = np.log(self.y.sum() / self.x.sum()) + self.center
            start = np.array([initial, 1., 1., .15, 2., 3., np.log(100.)])
        result = optimize.minimize(lambda p: -sum(self.likelihood(p)) / self.n, start,
                                   bounds=bounds, method='L-BFGS-B',
                                   options={'ftol': 1e-13, 'gtol': 5e-8, 'eps': 1e-5,
                                            'maxiter': 300, 'maxls': 40})
        if not result.success:
            raise ArithmeticError(result.message, result.x)
        return result.x, result.nfev


def residual_stats(x, xyz, eps):
    from classical import compatibility
    out = compatibility(x, eps)
    idx = cKDTree(xyz).query(xyz, k=17, workers=1)[1][:, 1:]
    for tag, value in [('signed', eps), ('squared', eps**2)]:
        v = value - value.mean()
        for k in (1, 4, 8, 16):
            out[f'{tag}_I{k}'] = (v @ v[idx[:, :k]].mean(axis=1)) / (v @ v)
    return out
