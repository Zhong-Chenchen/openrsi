"""Parametric refit diagnostics. Reproducible independent streams for each replicate."""
import argparse
import csv
from time import monotonic

import numpy as np
from scipy import linalg, stats

from audit_americas import us_gdp
from classical import compatibility
from gdp import OUT
from gdp_graph import GRAPH_PARAMS, load_fit
from series import write_rows
from spatial import Model, distances, local_graph


def diagnostics(m, p, orders, neighbors):
    z, eps = m.scores(p)
    r = m.correlation(p)
    vals, u = linalg.eigh(r)
    symmetric = u @ ((u.T @ z) / np.sqrt(vals))
    scores = {'marginal': z, 'ascending': eps, 'symmetric': symmetric}
    for tag, order in orders.items():
        root = linalg.cholesky(r[np.ix_(order, order)], lower=True)
        scores[tag] = linalg.solve_triangular(root, z[order], lower=True)[np.argsort(order)]
    row = {f'k3_{tag}': compatibility(m.x, vec)['k3'] for tag, vec in scores.items()}
    row['max_whitened'] = max(v for k, v in row.items() if k != 'k3_marginal')
    row['ks'] = stats.kstest(eps, 'norm').statistic
    row['ad'] = stats.anderson(eps).statistic
    row['max_abs'] = np.abs(eps).max()
    row['size_variance'] = abs(stats.spearmanr(m.x, eps**2).statistic)
    mu = np.exp(m.log_mean(p))
    row['pearson'] = np.sum((m.y - mu)**2 / mu)
    row['neyman'] = np.sum((m.y - mu)**2 / m.y)
    for kind, residual in [('signed', eps), ('squared', eps**2)]:
        v = residual - residual.mean()
        for k in (1, 4, 8, 16):
            stat = (v @ v[neighbors[:, :k]].mean(axis=1)) / (v @ v)
            row[f'{kind}_I{k}'] = abs(stat + 1 / (m.n - 1))
    return row


def summarize(rows, measures):
    result = []
    for key in measures:
        observed = rows[0][key]
        sims = np.array([r[key] for r in rows[1:]])
        count = int(np.sum(sims >= observed))
        ci = stats.binomtest(count, len(sims)).proportion_ci()
        low, median, high = np.quantile(sims, [.025, .5, .975])
        result.append(dict(measure=key, value=observed, simulations=len(sims), q025=low,
                           median=median, q975=high, exceed=count, p=(1 + count) / (len(sims) + 1),
                           mc_lo=ci.low, mc_hi=ci.high))
    return result


def simulate(shape, seed, count):
    start = monotonic()
    data, loc, _ = us_gdp()
    x, y = data.x, data.y
    d = distances(loc)
    graph = local_graph(d)
    p, _ = load_fit(shape)
    model = Model(x, y, d, shape=shape, graph=graph)
    orders = {'descending': np.argsort(-x), 'lat': np.argsort(loc[:, 0]), 'lon': np.argsort(loc[:, 1])}
    neighbors = np.argsort(d, axis=1)[:, 1:17]
    target = OUT / f'bootstrap_{shape}_{seed}'
    target.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(count + 1):
        if i == 0:
            fitted = model
            estimation = model.fit(starts=[p])
        else:
            rng = np.random.default_rng([seed, i])
            y_star = model.generate(p, rng.standard_normal(len(x)))
            fitted = Model(x, y_star, d, shape=shape, graph=graph)
            # Opposite starting intercept shifts check two competing spatial modes.
            start2 = p.copy()
            start2[0] = np.mean(fitted.ly - p[1] * model.t)
            start2[5] = .25
            start2[6] = np.log(300.)
            estimation = fitted.fit(starts=[p, start2])
        values = diagnostics(fitted, estimation.params, orders, neighbors)
        rows.append(dict(replicate=i, ll=estimation.ll, gradient=estimation.grad_max,
                         **dict(zip(GRAPH_PARAMS, estimation.params)), **values))
        if i % 20 == 0 or i == count:
            write_rows(target / 'draws.csv', rows)
            print('completed', i, 'elapsed', round(monotonic() - start, 1), flush=True)
    summary = summarize(rows, values.keys())
    write_rows(target / 'tests.csv', summary)
    print([(r['measure'], round(r['p'], 4)) for r in summary])
    print('beta quantiles', np.quantile([r['beta'] for r in rows[1:]], [.025, .5, .975]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--shape', choices=['symmetric', 'skew'], default='symmetric')
    parser.add_argument('--seed', type=int, default=6727301)
    parser.add_argument('--count', type=int, default=200)
    args = parser.parse_args()
    simulate(args.shape, args.seed, args.count)
