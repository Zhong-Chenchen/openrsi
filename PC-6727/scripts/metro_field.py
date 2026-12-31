"""US GDP. Arithmetic-mean spatial fields with tilted secant or logistic shocks."""
import argparse
import csv
import hashlib
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import linalg, optimize, special, stats

from classical import compatibility
from series import write_rows
from spatial import distances, local_graph

OUT = Path("results/metro_field")
FIELDS = ["intercept", "beta", "tilt", "local", "regional", "scale",
          "pop", "latitude", "longitude", "spacing", "spacing2"]
HALF_PI = np.pi / 2
LOGISTIC = np.pi / np.sqrt(3)


def logistic_cumulant(t):
    return -np.log(np.sinc(t / LOGISTIC))


def logistic_derivative(t):
    t = np.asarray(t)
    safe = np.where(abs(t) < 1.e-4, 1., t)
    y = 1 / safe - np.sqrt(3) / np.tan(np.sqrt(3) * safe)
    return np.where(abs(t) < 1.e-4, t * (1 + .2 * t**2), y)


class Field:
    def __init__(self, x, coord, dist, graph, radius, design):
        self.x = x
        self.n = len(x)
        self.eye = np.eye(self.n)
        self.t = np.log(x) - np.mean(np.log(x))
        self.graph = graph
        self.nn = np.argsort(dist, axis=1)[:, 1:17]
        r = np.sqrt(3) * dist / radius
        kernel = (1 + r) * np.exp(-r)
        # Symmetric normalization to keep the regional contribution comparable across densities.
        norm = np.sum(kernel ** 2, axis=1) ** (-.25)
        self.regional = kernel * norm[:, None] * norm[None, :]
        lat = np.clip((coord[:, 0] - 38) / 10, -1.5, 1.5)
        lon = np.clip((coord[:, 1] + 95) / 20, -1.5, 1.5)
        spacing = np.clip(np.log(np.sort(dist, axis=1)[:, 8] / 200), -1.5, 1.5)
        self.design = np.column_stack((np.ones(self.n), self.t, lat, lon, spacing, spacing**2))
        self.fields = FIELDS
        self.bounds = [(None, None), (.01, 3), (-.54, .54), (0, .85), (0, 5),
                       (-4., 2.)] + [(-2., 2.)] * 5
        self.logistic = design == "logistic"
        if self.logistic:
            self.bounds[2] = (-.8, .8)
        if design in ("quadratic", "logistic"):
            self.design = np.column_stack((self.design, lat**2, lon**2, lat * lon))
            self.fields = FIELDS + ["latitude2", "longitude2", "interaction"]
            self.bounds += [(-2., 2.)] * 3
        if design == "size":
            self.bounds[7:] = [(0., 0.)] * 4
        if design == "flat":
            self.bounds[6:] = [(0., 0.)] * 5

    def terms(self, p):
        q, local, regional = p[2:5]
        m = self.eye + local * self.graph + regional * self.regional
        norm = np.sqrt(np.einsum("ij,ij->i", m, m))
        scale = .5 * special.expit(self.design @ p[5:])
        d = scale / norm
        b = d[:, None] * m
        if self.logistic:
            psi = (logistic_cumulant(q + b) - logistic_cumulant(q)).sum(axis=1)
        else:
            psi = (np.log(np.cos(q)) - np.log(np.cos(q + b))).sum(axis=1)
        chol = linalg.cholesky(m, lower=True, check_finite=False)
        return m, norm, scale, d, b, psi, chol

    def nll(self, p, ly):
        q = p[2]
        m, norm, scale, d, b, psi, chol = self.terms(p)
        u = linalg.cho_solve((chol, True), (ly - p[0] - p[1] * self.t + psi) / d,
                             check_finite=False)
        if self.logistic:
            v = .5 * LOGISTIC * u
            cost = 2 * np.logaddexp(v, -v) - np.log(LOGISTIC) - q * u + logistic_cumulant(q)
            score = LOGISTIC * np.tanh(v) - q
            mean, tangent = logistic_derivative(q), logistic_derivative(q + b)
        else:
            v = HALF_PI * u
            cost = np.logaddexp(v, -v) - q * u - np.log(np.cos(q))
            score = HALF_PI * np.tanh(v) - q
            mean, tangent = np.tan(q), np.tan(q + b)
        value = ly.sum() + np.log(d).sum() + 2 * np.log(chol.diagonal()).sum() + cost.sum()
        w = linalg.cho_solve((chol, True), score, check_finite=False) / d
        grad = np.empty_like(p)
        grad[0] = -w.sum()
        grad[1] = -w @ self.t
        grad[2] = self.n * mean - u.sum() + w @ (tangent - mean).sum(axis=1)
        # d nll / d log d_i includes the row's Jacobian and mean correction.
        row = 1 + w * np.einsum("ij,ij->i", b, tangent - u)
        grad[5:] = self.design.T @ (row * (1 - 2 * scale))
        inv, info = linalg.lapack.dpotri(chol, lower=1, overwrite_c=True)
        if info:
            raise ArithmeticError("filter inverse")
        # dpotri writes only the lower triangle. Include the nonzero regional diagonal once.
        inv[np.diag_indices(self.n)] *= .5
        adjoint = (w * d)[:, None] * (tangent - u) - (row / norm**2)[:, None] * m
        for i, matrix in enumerate((self.graph, self.regional), 3):
            grad[i] = np.einsum("ij,ij->", adjoint + 2 * inv, matrix)
        return value, grad

    def fit(self, ly, null=False, warm=None):
        slope, intercept = np.polyfit(self.t, ly, 1)
        starts = [
            np.array([intercept + .04, slope, q, .14, regional, .12] + [0.] * (len(self.fields) - 6))
            for q, regional in ((0., .6), (.35, 1.3), (-.1, .2))
        ] if warm is None else [warm]
        bounds = self.bounds.copy()
        if null:
            bounds[1] = (1., 1.)
        opts = dict(maxiter=300, ftol=1.e-13, gtol=2.e-7, maxcor=20, maxls=40)
        fits = [optimize.minimize(self.nll, start, args=(ly,), method="L-BFGS-B",
                                  bounds=bounds, jac=True, options=opts) for start in starts]
        valid = [f for f in fits if f.success and np.isfinite(f.fun)]
        if not valid:
            raise RuntimeError([(f.message, f.fun) for f in fits])
        best = min(valid, key=lambda f: f.fun)
        k = sum(a is None or a != b for a, b in bounds)
        return best.x, dict(nll=best.fun, k=k, bic=2 * best.fun + k * np.log(self.n),
                            **{f"start_{i}": f.fun for i, f in enumerate(fits)})

    def scores(self, ly, p):
        q = p[2]
        *_, d, b, psi, chol = self.terms(p)
        u = linalg.cho_solve((chol, True), (ly - p[0] - p[1] * self.t + psi) / d)
        shape, rate = (1., LOGISTIC) if self.logistic else (.5, np.pi)
        left, right = shape + q / rate, shape - q / rate
        lower = special.betainc(left, right, special.expit(rate * u))
        upper = special.betainc(right, left, special.expit(-rate * u))
        z = np.where(lower <= .5, special.ndtri(lower), -special.ndtri(upper))
        if not np.all(np.isfinite(z)):
            raise ArithmeticError("nonfinite innovation")
        return z

    def simulate(self, p, rng):
        *_, b, psi, _ = self.terms(p)
        shape, rate = (1., LOGISTIC) if self.logistic else (.5, np.pi)
        left, right = shape + p[2] / rate, shape - p[2] / rate
        # The log ratio avoids rounded beta variates at 0 or 1.
        u = (np.log(rng.gamma(left, size=self.n)) - np.log(rng.gamma(right, size=self.n))) / rate
        return p[0] + p[1] * self.t - psi + b @ u

    def diagnostics(self, ly, p):
        z = self.scores(ly, p)
        diag = compatibility(self.x, z)
        mu = np.exp(p[0] + p[1] * self.t)
        y = np.exp(ly)
        diag.update(ad=stats.anderson(z).statistic, ks=stats.kstest(z, "norm").statistic,
                    size_variance=abs(stats.spearmanr(self.x, z**2).statistic),
                    max_abs=np.max(abs(z)), pearson=np.sum((y - mu)**2 / mu),
                    neyman=np.sum((y - mu)**2 / y))
        for tag, vec in (("signed", z), ("squared", z**2)):
            v = vec - vec.mean()
            for k in (1, 4, 8, 16):
                moran = (v @ v[self.nn[:, :k]].mean(axis=1)) / (v @ v)
                diag[f"{tag}_I{k}"] = abs(moran + 1 / (self.n - 1))
        return diag


def get_field(radius, design):
    path = Path("evidence/metro_2013.csv")
    expected = "a1ee70522610140edd0eb8cdd40bb3aa1501071f89baaa1965e14687996e5189"
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected US metro table")
    with path.open() as f:
        rows = list(csv.DictReader(f))
    x, y, lat, lon = [np.array([float(r[key]) for r in rows])
                      for key in ("pop", "gdp_musd", "lat", "lon")]
    coord = np.column_stack((lat, lon))
    dist = distances(coord)
    return Field(x, coord, dist, local_graph(dist), radius, design), np.log(y)


def simulate_batch(params):
    radius, design, p, seed, indices = params
    field, _ = get_field(radius, design)
    rows = []
    for i in indices:
        rng = np.random.default_rng([seed, i])
        ly = field.simulate(p, rng)
        fitted, values = field.fit(ly, warm=p)
        rows.append(dict(i=i, **values, **dict(zip(field.fields, fitted)), **field.diagnostics(ly, fitted)))
    return rows


def run(args):
    out = OUT / f"{args.design}_{args.radius}"
    out.mkdir(parents=True, exist_ok=True)
    field, ly = get_field(args.radius, args.design)
    rows = []
    for null in (False, True):
        fitted, metrics = field.fit(ly, null)
        if not null:
            p = fitted
        diag = field.diagnostics(ly, fitted)
        rows.append(dict(null=int(null), **metrics, **dict(zip(field.fields, fitted)), **diag))
        print(rows[-1], flush=True)
    write_rows(out / "fit.csv", rows)
    if not args.draws:
        return
    batches = [(args.radius, args.design, p, args.seed, range(i, min(i + 10, args.draws + 1)))
               for i in range(1, args.draws + 1, 10)]
    draws = []
    # Spawn so workers never share the cached ZipFile's underlying read offset.
    with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context("spawn")) as executor:
        for block in executor.map(simulate_batch, batches):
            draws.extend(block)
            write_rows(out / f"draws_{args.seed}.csv", draws)
            if len(draws) % 50 == 0:
                print("completed", len(draws), flush=True)
    stats_rows = []
    for key in ("k3", "ad", "ks", "size_variance", "max_abs", "pearson", "neyman",
                *[f"{s}_I{k}" for s in ("signed", "squared") for k in (1, 4, 8, 16)]):
        observed = rows[0][key]
        values = np.array([r[key] for r in draws])
        exceed = int(np.sum(values >= observed))
        stats_rows.append(dict(metric=key, observed=observed, draws=len(draws), exceed=exceed,
                               p=(exceed + 1) / (len(draws) + 1), median=np.median(values)))
    write_rows(out / f"tests_{args.seed}.csv", stats_rows)
    print([(r["metric"], round(r["p"], 5)) for r in stats_rows])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--radius", type=int, default=500)
    parser.add_argument("--design", choices=["full", "size", "flat", "quadratic", "logistic"],
                        default="full")
    parser.add_argument("--draws", type=int, default=0)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--seed", type=int, default=6727401)
    run(parser.parse_args())
