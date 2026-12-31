"""Independent positive-only fits of the five models of Leitão et al. (2016)."""
from dataclasses import dataclass

import numpy as np
from scipy import optimize, special, stats

BETA = (0.01, 3.0)
LOG2PI = np.log(2 * np.pi)


@dataclass
class Fit:
    model: str
    beta: float
    loglik: float
    k: int
    mean: np.ndarray
    delta: float = np.nan
    variance: np.ndarray | None = None  # variance on the Gaussian analysis scale
    gamma: float = np.nan
    alpha: float = np.nan
    score_ll: float = np.nan

    def residuals(self, y, released=False):
        if self.model.startswith('L'):
            error = np.log(y) - np.log(self.mean) + self.variance / 2
            sd = self.variance if released else np.sqrt(self.variance)
            return error / sd
        return (y - self.mean) / np.sqrt(self.variance)

    def bic(self, n):
        return -2 * self.loglik + self.k * np.log(n)


def compatibility(x, z):
    """Appendix E with the exact rank transformation in 2016 analysis.py."""
    skew = stats.skewtest(z).statistic
    kurt = stats.kurtosistest(z).statistic
    rs = stats.spearmanr(x, z).statistic
    rank = np.sqrt((len(z) - 3) / 1.06) * np.arctan(rs)
    k3 = skew**2 + kurt**2 + rank**2
    return dict(skew_z=skew, kurt_z=kurt, rho=rs, rank_z=rank, k3=k3, p=stats.chi2.sf(k3, 3))


def minimize(fun, bounds, starts):
    opts = dict(ftol=1e-14, gtol=1e-9, maxiter=500, maxls=50)
    runs = [optimize.minimize(fun, start, jac=True, bounds=bounds, method='L-BFGS-B', options=opts)
            for start in starts]
    good = [r for r in runs if r.success and np.isfinite(r.fun)]
    if not good:
        raise RuntimeError([(r.message, r.fun, r.x) for r in runs])
    return min(good, key=lambda r: r.fun).x


def gaussian(t, y, center, fixed_beta, free_delta, thorough):
    # Conditional on b,d, weighted least squares profiles out A and then scale.
    def profile(par, finish=False):
        b, d = par
        h = np.exp(b * t)
        w = np.exp(-b * d * t)
        a = (w * h @ y) / (w * h @ h)
        floor = 1e-8 * np.exp(b * center)
        m = max(a, floor) * h
        err = y - m
        ss = err**2 * w
        scale = np.mean(ss)
        if finish:
            return m, scale / w, max(a, floor) / np.exp(b * center), scale / max(a, floor)**d
        dm = m * (t if a >= floor else t + center)
        db = np.mean(-2 * err * dm * w - d * t * ss)
        dd = -b * np.mean(t * ss)
        return np.log(scale), np.array([db, dd]) / scale

    b_bounds = (1., 1.) if fixed_beta else BETA
    d_bounds = (1., 2.) if free_delta else (1., 1.)
    if free_delta:
        starts = [(1., 1.9)]
        if thorough:
            starts += [(0.65, 1.1), (1.5, 1.5), (2., 1.), (0.7, 2.)]
    else:
        starts = [(1., 1.)]
    if fixed_beta and not free_delta:
        b, d = 1., 1.
    else:
        b, d = minimize(profile, [b_bounds, d_bounds], starts)
    m, var, a, g = profile((b, d), finish=True)
    ll = -0.5 * np.sum(LOG2PI + np.log(var) + (y - m)**2 / var)
    return Fit('G' if free_delta else 'G1', b, ll, 3 + free_delta - fixed_beta, m, d, var, g, a)


def lognormal(t, y, center, fixed_beta, free_delta, thorough):
    ly = np.log(y)
    b0 = 1. if fixed_beta else np.clip(t @ (ly - ly.mean()) / (t @ t), *BETA)
    v0 = np.mean((ly - ly.mean() - b0 * t)**2)
    c0 = ly.mean() + v0 / 2
    h0 = np.log(np.expm1(v0))

    def objective(par, finish=False):
        c, b, h, d = par
        eta = c + b * t
        s = h + (d - 2) * b * t
        var = np.logaddexp(0., s)
        err = ly - eta + var / 2
        if finish:
            ll = -np.sum(ly + .5 * (LOG2PI + np.log(var) + err**2 / var))
            return ll, np.exp(eta), var
        ratio = err / var
        dh = .5 * special.expit(s) * (1 / var + ratio - ratio**2)
        dc = -ratio
        score = np.array([dc.sum(), (dc + (d - 2) * dh) @ t, dh.sum(), b * (dh @ t)])
        return .5 * np.mean(np.log(var) + err * ratio), score / len(y)

    par = (c0, b0, h0, 2.)
    if free_delta:
        b_bounds = (1., 1.) if fixed_beta else BETA
        bounds = [(None, None), b_bounds, (-30., 30.), (1., 3.)]
        starts = [par]
        if thorough:
            starts += [(c0, b0, h0, 1.4), (c0, b0, h0, 2.7), (c0, 1., h0, 2.)]
        par = minimize(objective, bounds, starts)
    c, b, h, d = par
    ll, m, var = objective(par, finish=True)
    a = np.exp(c - b * center)
    g = np.exp(h - (d - 2) * c)
    return Fit('L' if free_delta else 'L2', b, ll, 3 + free_delta - fixed_beta, m, d, var, g, a)


def person_prob(t, y, fixed_beta=False):
    target = y @ t / y.sum()

    def score(b):
        return special.softmax(b * t) @ t - target

    if fixed_beta:
        b = 1.
    elif score(BETA[0]) >= 0:
        b = BETA[0]
    elif score(BETA[1]) <= 0:
        b = BETA[1]
    else:
        b = optimize.brentq(score, *BETA, xtol=1e-13)
    return b, special.softmax(b * t)


def person(t, y, fixed_beta):
    b, p = person_prob(t, y, fixed_beta)
    total = y.sum()
    raw = y @ np.log(p)
    # Gamma continuation for fractional outcomes is only a score, not a PMF.
    ll = raw + special.gammaln(total + 1) - np.sum(special.gammaln(y + 1))
    return Fit('P', b, ll, 1 - fixed_beta, total * p, score_ll=raw)


def fit(x, y, model, fixed_beta=False, thorough=True):
    logx = np.log(x)
    center = logx.mean()
    t = logx - center
    if model == 'P':
        return person(t, y, fixed_beta)
    func = lognormal if model in ('L2', 'L') else gaussian
    return func(t, y, center, fixed_beta, model in ('L', 'G'), thorough)


def released_bic(f, y):
    if f.model != 'P':
        return f.bic(len(y))
    total = y.sum()
    leading = total * np.log(total) - y @ np.log(y)
    return -2 * f.score_ll + f.k * np.log(total) + 2 * leading


def population_test(x, y, f, seed, samples=200):
    t = np.log(x)
    t -= t.mean()
    expected = f.mean
    pearson = np.sum((y - expected)**2 / expected)
    neyman = np.sum((y - expected)**2 / y)
    exceed = 0
    neyman_exceed = 0
    undefined = 0
    rng = np.random.default_rng(seed)
    for _ in range(samples):
        counts = rng.multinomial(int(y.sum()), expected / y.sum())
        _, prob = person_prob(t, counts)
        m = counts.sum() * prob
        exceed += np.sum((counts - m)**2 / m) > pearson
        if np.min(counts) == 0:
            undefined += 1
        else:
            neyman_exceed += np.sum((counts - m)**2 / counts) > neyman
    return dict(pearson=pearson, p=exceed / samples, neyman=neyman,
                neyman_defined_exceed=neyman_exceed, neyman_undefined=undefined,
                neyman_p=(neyman_exceed / samples if undefined == 0 else np.nan),
                draws=samples, init=seed, integer_counts=np.all(y == np.floor(y)))
