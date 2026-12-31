"""Finite Gaussian regimes drive a symmetric spatial filter, with exact mean correction."""
import numpy as np
from scipy import linalg, optimize, special

from spatial import LOG2PI, covariance

PARAMS = ['c', 'beta', 'log_scale', 'logit_prob', 'log_ratio', 'shift', 'rho', 'log_range', 'lambda']


def regions(keys, mode):
    if mode == 'city':
        return np.arange(len(keys))
    if mode == 'state':
        return np.array([name.rsplit(',_', 1)[-1][:2] for name in keys])
    raise ValueError(mode)


def log_mix_ratio(logit, change):
    return np.logaddexp(0., logit + change) - np.logaddexp(0., logit)


class Shocks:
    def __init__(self, x, y, dist, graph, labels, skew=True, kernel='matern'):
        self.x = x
        self.ly = np.log(y)
        self.center = np.log(x).mean()
        self.t = np.log(x) - self.center
        self.n = len(x)
        self.dist = dist
        self.graph = graph
        self.skew = skew
        self.kernel = kernel
        self.states, self.index, self.counts = np.unique(labels, return_inverse=True, return_counts=True)
        self.perm = np.argsort(self.index)
        self.group_start = np.r_[0, self.counts.cumsum()[:-1]]
        self.single = np.array_equal(self.index, np.arange(self.n))
        self.bounds = [(None, None), (.01, 3.), (np.log(.03), np.log(1.5)),
                       (special.logit(.003), 0.), (0., np.log(8.)),
                       (-4., 4.) if skew else (0., 0.), (0., .995),
                       (np.log(10.), np.log(8000.)), (0., .97)]

    def aggregate(self, a):
        if self.single:
            return a
        return np.add.reduceat(a[..., self.perm], self.group_start, axis=-1)

    def spatial_filter(self, p):
        s = np.exp(p[2])
        rho, log_range, lam = p[6:9]
        r, dr, dl = covariance(self.dist, rho, log_range, self.kernel)
        r += (1 - rho) * lam * self.graph
        dr -= lam * self.graph
        values, q = linalg.eigh(r, check_finite=False, driver='evd', overwrite_a=True)
        root = np.sqrt(values)
        b = (q * (s * root)) @ q.T
        inv_b = (q / (s * root)) @ q.T
        return b, inv_b, root, q, dr, dl

    def weights(self, p):
        s, h, ratio, shift = np.exp(p[2]), p[3], np.exp(p[4]), p[5]
        b, inv_b, root, q, dr, dl = self.spatial_filter(p)
        c = self.aggregate(b)
        v = self.aggregate(b**2)
        shift_mgf = shift * c + .5 * (ratio**2 - 1) * v
        psi = .5 * s**2 + log_mix_ratio(h, shift_mgf).sum(axis=1)
        return b, inv_b, psi, (root, q, dr, dl, c, v, shift_mgf)

    def objective(self, p):
        s, h, ratio, shift = np.exp(p[2]), p[3], np.exp(p[4]), p[5]
        prob = special.expit(h)
        b, inv_b, psi, cache = self.weights(p)
        root, q, dr, dl, c, v, shift_mgf = cache
        u = inv_b @ (self.ly - p[0] - p[1] * self.t + psi)
        high = (u - shift) / ratio
        log_ratio = .5 * self.aggregate(u**2 - high**2) - self.counts * p[4]
        nll = (self.ly.sum() + self.n * (p[2] + .5 * LOG2PI) + np.log(root).sum()
               + .5 * (u @ u) - log_mix_ratio(h, log_ratio).sum())
        post = special.expit(h + log_ratio)
        r = post[self.index]
        tilted = special.expit(h + shift_mgf)
        d_u = (1 - r) * u + r * high / ratio
        w = inv_b @ d_u
        dpsi = b + tilted[:, self.index] * (shift + (ratio**2 - 1) * b)
        d_b = inv_b + w[:, None] * (dpsi - u)
        grad = np.empty_like(p)
        grad[0] = -w.sum()
        grad[1] = -w @ self.t
        grad[2] = np.einsum('ij,ij->', d_b, b)
        grad[3] = (prob - post).sum() + w @ (tilted - prob).sum(axis=1)
        grad[4] = r @ (1 - high**2) + ratio**2 * (w @ (tilted * v).sum(axis=1))
        grad[5] = -r @ high / ratio + w @ (tilted * c).sum(axis=1)
        self.spatial_gradient(grad, p, d_b, root, q, dr, dl)
        return nll, grad

    def spatial_gradient(self, grad, p, d_b, root, q, dr, dl):
        s = np.exp(p[2])
        # Adjoint of d sqrt(R): solve sqrt(R) H + H sqrt(R) = sym(d_b).
        rotated = q.T @ (.5 * (d_b + d_b.T)) @ q
        adjoint = s * (q @ (rotated / (root[:, None] + root[None, :])) @ q.T)
        grad[6] = np.einsum('ij,ij->', adjoint, dr)
        grad[7] = np.einsum('ij,ij->', adjoint, dl)
        grad[8] = (1 - p[6]) * np.einsum('ij,ij->', adjoint, self.graph)

    def starts(self):
        b, a = np.polyfit(self.t, self.ly, 1)
        for prob, ratio, shift, rho, km in [(.12, 2., .0, .4, 380.),
                                            (.025, 3., 1.5, .55, 670.),
                                            (.28, 1.5, -1., .3, 170.)]:
            yield np.array([a + .02, b, np.log(.20), special.logit(prob), np.log(ratio),
                            shift, rho, np.log(km), .25])

    def fit(self, fixed=None, starts=None):
        bounds = list(self.bounds)
        if fixed is not None:
            bounds[1] = (fixed, fixed)
        if starts is None:
            starts = self.starts()
        opts = dict(maxcor=20, maxiter=500, gtol=1e-7, ftol=3e-14, maxls=40)
        runs = [optimize.minimize(self.objective, p, method='L-BFGS-B', jac=True, bounds=bounds,
                                  options=opts) for p in starts]
        valid = [r for r in runs if r.success and np.isfinite(r.fun)]
        if not valid:
            raise RuntimeError([(r.message, r.fun) for r in runs])
        best = min(valid, key=lambda r: r.fun)
        k = sum(lo != hi or lo is None for lo, hi in bounds)
        return best.x, -best.fun, k, [r.fun for r in runs]

    def scores(self, p, order=None):
        _, inv_b, psi, _ = self.weights(p)
        u = inv_b @ (self.ly - p[0] - p[1] * self.t + psi)
        high = (u - p[5]) * np.exp(-p[4])
        # Sequential predictive regime probabilities conditional on earlier shocks.
        if order is None:
            order = np.argsort(self.x, kind='stable')
        odds = np.full(len(self.states), p[3])
        prior = np.empty(len(u))
        for i in order:
            g = self.index[i]
            prior[i] = special.expit(odds[g])
            odds[g] += .5 * (u[i]**2 - high[i]**2) - p[4]
        left = (1 - prior) * special.ndtr(u) + prior * special.ndtr(high)
        right = (1 - prior) * special.ndtr(-u) + prior * special.ndtr(-high)
        return np.where(left < .5, special.ndtri(left), -special.ndtri(right))

    def generate(self, p, rng):
        b, _, psi, _ = self.weights(p)
        regime = rng.uniform(size=len(self.states)) < special.expit(p[3])
        v = regime[self.index]
        u = p[5] * v + np.exp(p[4] * v) * rng.standard_normal(self.n)
        return np.exp(p[0] + p[1] * self.t - psi + b @ u)
