"""Exact transformed Gaussian likelihood for strictly positive urban indicators."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import integrate, linalg, optimize
from scipy.spatial.distance import pdist, squareform

LOG2PI = np.log(2 * np.pi)


def sphere(coords):
    lat, lon = np.radians(coords.T)
    return 6371. * np.column_stack((np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)))


def distances(coords):
    return squareform(pdist(sphere(coords)))


def covariance(dist, rho, log_range, kernel='matern'):
    u = dist * np.exp(-log_range)
    if kernel == 'matern':
        u *= np.sqrt(3)
        k = (1 + u) * np.exp(-u)
        dk = u**2 * np.exp(-u)
    elif kernel == 'exp':
        k = np.exp(-u)
        dk = u * k
    elif kernel == 'gauss':
        k = np.exp(-.5 * u**2)
        dk = u**2 * k
    else:
        raise ValueError(kernel)
    np.fill_diagonal(k, 0.)
    r = rho * k
    np.fill_diagonal(r, 1.)
    return r, k, rho * dk


def local_graph(dist, neighbors=1):
    """Symmetric normalized adjacency of the directed k-NN multigraph."""
    n = len(dist)
    index = np.argsort(dist, axis=1, kind='stable')[:, 1:neighbors + 1]
    a = np.zeros((n, n))
    a[np.arange(n)[:, None], index] = 1.
    a += a.T.copy()
    scale = 1 / np.sqrt(a.sum(axis=1))
    return scale[:, None] * a * scale[None, :]


def log_moment(scale, delta, skew, degree=1):
    """Log E exp(degree * transformed noise), with normal density in the integrand."""
    if delta <= .5:
        raise ValueError('Expected power strictly less than quadratic')
    if delta == 1 and skew == 0:
        return .5 * (degree * scale)**2

    def density(z):
        g = scale * np.sinh((np.arcsinh(z) + skew) / delta)
        return np.exp(degree * g - .5 * (z * z + LOG2PI))

    result, error = integrate.quad(density, -np.inf, np.inf, epsabs=1e-11, epsrel=1e-11)
    if not np.isfinite(result) or error > 1e-8 * result:
        raise ArithmeticError('Unreliable moment integral')
    return np.log(result)


@dataclass
class Estimate:
    params: np.ndarray
    ll: float
    bic: float
    k: int
    grad_max: float
    converged: bool
    evaluations: int


class Model:
    """A Gaussian field with an invertible marginal observation map.

    Parameter order: intercept, slope, log scale, log delta, skew,
    correlated variance fraction, log range (km), optional extra mean coefficients.
    """
    def __init__(self, x, y, dist, shape='skew', kernel='matern', center=None, extra=None,
                 graph=None):
        self.x = np.asarray(x)
        self.y = np.asarray(y)
        self.ly = np.log(self.y)
        self.n = len(x)
        self.center = np.log(x).mean() if center is None else center
        self.t = np.log(x) - self.center
        self.dist = dist
        self.shape = shape
        self.kernel = kernel
        self.graph = graph
        self.n_mean = 0 if extra is None else extra.shape[1]
        self.extra = np.empty((self.n, 0)) if extra is None else np.asarray(extra)
        if self.extra.ndim != 2 or self.extra.shape[0] != self.n:
            raise ValueError('Invalid extra design')
        if shape not in ('normal', 'symmetric', 'skew'):
            raise ValueError(shape)
        self.bounds = [(None, None), (.01, 3.), (np.log(.005), np.log(8.)),
                       (np.log(.54), np.log(3.)), (-2., 2.), (0., .999),
                       (np.log(10.), np.log(12000.))] + [(None, None)] * self.extra.shape[1]
        if graph is not None:
            if kernel == 'iid':
                raise ValueError('A local graph requires a spatial model')
            self.bounds.append((0., .999))
        if shape == 'normal':
            self.bounds[3] = (0., 0.)
        if shape in ('normal', 'symmetric'):
            self.bounds[4] = (0., 0.)
        if kernel == 'iid':
            self.bounds[5:7] = [(0., 0.), (0., 0.)]

    def location(self, param):
        return param[0] + param[1] * self.t + self.extra @ param[7:7 + self.n_mean]

    def correlation(self, param):
        if self.kernel == 'iid':
            return np.eye(self.n)
        return self.spatial_terms(param)[0]

    def spatial_terms(self, param):
        r, drho, dell = covariance(self.dist, param[5], param[6], self.kernel)
        deriv = [(5, drho), (6, dell)]
        if self.graph is not None:
            r += (1 - param[5]) * param[-1] * self.graph
            drho -= param[-1] * self.graph
            deriv.append((-1, (1 - param[5]) * self.graph))
        return r, deriv

    def transform(self, param, y=None):
        ly = self.ly if y is None else np.log(y)
        w = (ly - self.location(param)) * np.exp(-param[2])
        u = np.arcsinh(w)
        h = np.exp(param[3]) * u - param[4]
        z = np.sinh(h)
        jac = param[3] - param[2] - ly + np.log(np.cosh(h)) - .5 * np.log1p(w**2)
        return w, u, h, z, jac

    def generate(self, param, normal):
        z = linalg.cholesky(self.correlation(param), lower=True) @ normal
        w = np.sinh((np.arcsinh(z) + param[4]) * np.exp(-param[3]))
        return np.exp(self.location(param) + np.exp(param[2]) * w)

    def log_mean(self, param):
        return self.location(param) + log_moment(np.exp(param[2]), np.exp(param[3]), param[4])

    def objective(self, param):
        """Negative joint log density and gradient, including all Jacobians."""
        w, u, h, z, jac = self.transform(param)
        grad = np.zeros(len(param))
        if self.kernel == 'iid':
            precision_z = z
            half_logdet = 0.
        else:
            r, derivatives = self.spatial_terms(param)
            chol = linalg.cholesky(r, lower=True, check_finite=False, overwrite_a=True)
            half_logdet = np.log(np.diag(chol)).sum()
            precision_z = linalg.cho_solve((chol, True), z, check_finite=False)
            inverse, info = linalg.lapack.dpotri(chol, lower=1, overwrite_c=True)
            if info != 0:
                raise ArithmeticError('Cholesky inverse failed')
            # Both covariance derivatives are symmetric with zero diagonal.
            for j, derivative in derivatives:
                trace_half = np.einsum('ij,ij->', inverse, derivative)
                grad[j] = trace_half - .5 * precision_z @ derivative @ precision_z
        nll = .5 * (self.n * LOG2PI + z @ precision_z) + half_logdet - jac.sum()
        dh = np.cosh(h) * precision_z - np.tanh(h)
        dw = dh * np.exp(param[3]) / np.sqrt(1 + w**2) + w / (1 + w**2)
        dloc = -dw * np.exp(-param[2])
        grad[0] = dloc.sum()
        grad[1] = dloc @ self.t
        grad[2] = self.n - dw @ w
        grad[3] = dh @ (h + param[4]) - self.n
        grad[4] = -dh.sum()
        grad[7:7 + self.n_mean] = self.extra.T @ dloc
        return nll, grad

    def starts(self, fixed):
        b = np.polyfit(self.t, self.ly, 1)[0] if fixed is None else fixed
        c = np.mean(self.ly - b * self.t)
        scale = np.std(self.ly - c - b * self.t)
        for d, skew, rho, radius in [(1., 0., .3, 300.), (.75, .15, .48, 90.), (.9, -.1, .5, 900.)]:
            yield np.array([c, b, np.log(scale * d), np.log(d), skew, rho,
                            np.log(radius)] + [0.] * self.n_mean + ([.15] if self.graph is not None else []))

    def fit(self, fixed=None, starts=None):
        bounds = list(self.bounds)
        if fixed is not None:
            bounds[1] = (fixed, fixed)
        if starts is None:
            starts = self.starts(fixed)
        opts = dict(ftol=3.e-14, gtol=1.e-7, maxiter=500, maxls=40, maxcor=20)
        runs = [optimize.minimize(self.objective, p, method='L-BFGS-B', jac=True, bounds=bounds,
                                  options=opts) for p in starts]
        good = [r for r in runs if r.success and np.isfinite(r.fun)]
        if not good:
            raise RuntimeError([(r.message, r.fun) for r in runs])
        best = min(good, key=lambda r: r.fun)
        k = sum(lo != hi or lo is None for lo, hi in bounds)
        g = best.jac.copy()
        for j, (val, (lo, hi)) in enumerate(zip(best.x, bounds)):
            if (val == lo and g[j] >= 0) or (val == hi and g[j] <= 0):
                g[j] = 0.
        return Estimate(best.x, -best.fun, 2 * best.fun + k * np.log(self.n), k,
                        abs(g).max(), best.success, sum(r.nfev for r in runs))

    def scores(self, param, order=None):
        z = self.transform(param)[3]
        if self.kernel == 'iid':
            return z, z
        r = self.correlation(param)
        if order is None:
            order = np.argsort(self.x, kind='stable')
        l = linalg.cholesky(r[np.ix_(order, order)], lower=True)
        eps = np.empty_like(z)
        eps[order] = linalg.solve_triangular(l, z[order], lower=True)
        return z, eps
