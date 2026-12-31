"""Regional variance regimes plus independent city-level jumps. Exact finite mixtures."""
import numpy as np
from scipy import special

from shocks import PARAMS, Shocks, log_mix_ratio
from spatial import LOG2PI

FIELDS = PARAMS + ['logit_jump', 'jump_var']


class Hierarchy(Shocks):
    """The shift is local here. Regional effects change variance only."""
    def __init__(self, x, y, dist, graph, labels, jump_var=True, kernel='matern', extra=None,
                 center=None, hetero=False):
        super().__init__(x, y, dist, graph, labels, kernel=kernel)
        self.bounds[5] = (0., 6.)
        self.bounds.extend([(special.logit(.002), 0.), (0., 24.) if jump_var else (0., 0.)])
        self.extra = np.empty((self.n, 0)) if extra is None else np.asarray(extra)
        if center is not None:
            self.center = center
            self.t = np.log(self.x) - center
        self.hetero = hetero
        if hetero:
            self.bounds.append((-.5, .5))
        self.bounds += [(None, None)] * self.extra.shape[1]

    def spatial_filter(self, p):
        b, inverse, *aux = super().spatial_filter(p)
        if self.hetero:
            scales = np.exp(self.t * p[11])
            b *= scales[:, None]
            inverse /= scales[None, :]
        return b, inverse, *aux

    def starts(self):
        b, c = np.polyfit(self.t, self.ly, 1)
        for prior, rate, ratio, jump, variance in [(.32, .08, 1.65, 1.6, 2.),
                                                   (.22, .02, 1.5, 3., 5.),
                                                   (.45, .21, 1.9, 1., .7)]:
            yield np.array([c + .1, b, np.log(.2), special.logit(prior), np.log(ratio),
                            jump, .43, np.log(550.), .27, special.logit(rate), variance]
                           + [0.] * (int(self.hetero) + self.extra.shape[1]))

    def log_mean(self, p):
        return p[0] + p[1] * self.t + self.extra @ p[11 + int(self.hetero):]

    def correction(self, p, b):
        v = self.aggregate(b**2)
        regional = .5 * np.expm1(2 * p[4]) * v
        local = p[5] * b + .5 * p[10] * b**2
        psi = .5 * v.sum(axis=1) + log_mix_ratio(p[3], regional).sum(axis=1)
        psi += log_mix_ratio(p[9], local).sum(axis=1)
        return psi, v, regional, local

    def components(self, p, u):
        # Rows represent the low and high regional volatility states.
        v0 = np.array([1., np.exp(2 * p[4])])[:, None]
        v1 = v0 + p[10]
        l0 = -.5 * (np.log(v0) + u**2 / v0)
        l1 = -.5 * (np.log(v1) + (u - p[5])**2 / v1)
        logf = l0 + log_mix_ratio(p[9], l1 - l0)
        jump = special.expit(p[9] + l1 - l0)
        return logf, jump, v0, v1

    def objective(self, p):
        b, inv_b, root, q, dr, dl = self.spatial_filter(p)
        psi, v, regional, local = self.correction(p, b)
        u = inv_b @ (self.ly - self.log_mean(p) + psi)
        logf, jump, v0, v1 = self.components(p, u)
        lg = self.aggregate(logf[1] - logf[0])
        log_density = logf[0].sum() + log_mix_ratio(p[3], lg).sum()
        nll = self.ly.sum() + self.n * (p[2] + .5 * LOG2PI) + np.log(root).sum() - log_density
        post = special.expit(p[3] + lg)
        high = post[self.index]
        regime = np.stack([1 - high, high])
        w0 = regime * (1 - jump)
        w1 = regime * jump
        du0, du1 = u / v0, (u - p[5]) / v1
        d_u = (w0 * du0 + w1 * du1).sum(axis=0)
        d_v0 = .5 * w0 * (1 / v0 - du0**2)
        d_v1 = .5 * w1 * (1 / v1 - du1**2)
        w = inv_b.T @ d_u if self.hetero else inv_b @ d_u
        tilt_g = special.expit(p[3] + regional)
        tilt_i = special.expit(p[9] + local)
        dpsi = b * (1. + np.expm1(2 * p[4]) * tilt_g[:, self.index])
        dpsi += tilt_i * (p[5] + p[10] * b)
        d_b = (inv_b.T if self.hetero else inv_b) + w[:, None] * (dpsi - u)
        grad = np.empty_like(p)
        grad[0] = -w.sum()
        grad[1] = -w @ self.t
        grad[2] = np.einsum('ij,ij->', d_b, b)
        prob_g, prob_i = special.expit(p[3]), special.expit(p[9])
        grad[3] = (prob_g - post).sum() + w @ (tilt_g - prob_g).sum(axis=1)
        grad[4] = v0[1, 0] * (2 * (d_v0[1] + d_v1[1]).sum() + w @ (tilt_g * v).sum(axis=1))
        grad[5] = -(w1 * du1).sum() + w @ (tilt_i * b).sum(axis=1)
        if self.hetero:
            grad[11] = self.t @ np.einsum('ij,ij->i', d_b, b)
            d_b *= np.exp(self.t * p[11])[:, None]
            nll += p[11] * self.t.sum()
        self.spatial_gradient(grad, p, d_b, root, q, dr, dl)
        grad[9] = self.n * prob_i - w1.sum() + w @ (tilt_i - prob_i).sum(axis=1)
        grad[10] = d_v1.sum() + .5 * w @ (tilt_i * b**2).sum(axis=1)
        grad[11 + int(self.hetero):] = -self.extra.T @ w
        return nll, grad

    def scores(self, p, order=None):
        b, inverse, *_ = self.spatial_filter(p)
        psi = self.correction(p, b)[0]
        u = inverse @ (self.ly - self.log_mean(p) + psi)
        logf, _, v0, v1 = self.components(p, u)
        if order is None:
            order = np.argsort(self.x, kind='stable')
        odds = np.full(len(self.states), p[3])
        prior = np.empty(len(u))
        for i in order:
            g = self.index[i]
            prior[i] = special.expit(odds[g])
            odds[g] += logf[1, i] - logf[0, i]
        jump = special.expit(p[9])

        def tail(sign):
            values = (1 - jump) * special.ndtr(sign * u / np.sqrt(v0))
            values += jump * special.ndtr(sign * (u - p[5]) / np.sqrt(v1))
            return (1 - prior) * values[0] + prior * values[1]

        left = tail(1.)
        return np.where(left < .5, special.ndtri(left), -special.ndtri(tail(-1.)))

    def generate(self, p, rng):
        b = self.spatial_filter(p)[0]
        psi = self.correction(p, b)[0]
        regional = rng.uniform(size=len(self.states)) < special.expit(p[3])
        local = rng.uniform(size=self.n) < special.expit(p[9])
        var = np.exp(2 * p[4] * regional[self.index]) + p[10] * local
        u = p[5] * local + np.sqrt(var) * rng.standard_normal(self.n)
        return np.exp(self.log_mean(p) - psi + b @ u)
