"""Shared nearest-neighbor shocks in addition to a continuous Gaussian field."""
import csv
import numpy as np
from scipy import linalg

from audit_americas import us_gdp
from classical import compatibility
from gdp import NAMES, OUT, record
from series import write_rows
from spatial import Model, distances, local_graph, log_moment

GRAPH_PARAMS = NAMES + ['lambda']


def load_fit(shape='symmetric', kernel='matern', neighbors=1):
    name = f'{kernel}_{shape}_k{neighbors}'
    with (OUT / 'graph_fits.csv').open() as f:
        row = next(r for r in csv.DictReader(f) if r['model'] == name)
    return tuple(np.array([float(row[prefix + key]) for key in GRAPH_PARAMS]) for prefix in ['', 'null_'])


def main():
    data, loc, _ = us_gdp()
    x, y = data.x, data.y
    dist = distances(loc)
    fits, diag = [], []
    for kernel, shape, k in [('matern', 'normal', 1), ('matern', 'symmetric', 1),
                             ('matern', 'skew', 1), ('exp', 'symmetric', 1), ('gauss', 'symmetric', 1),
                             ('matern', 'symmetric', 2), ('matern', 'symmetric', 4)]:
        graph = local_graph(dist, k)
        model = Model(x, y, dist, shape=shape, kernel=kernel, graph=graph)
        res = model.fit()
        p = res.params
        null = model.fit(fixed=1., starts=[p, *model.starts(1.)])
        label = f'{kernel}_{shape}_k{k}'
        moment = log_moment(np.exp(p[2]), np.exp(p[3]), p[4])
        row = dict(model=label, n=len(x), k=res.k, ll=res.ll, bic=res.bic, delta_bic=null.bic - res.bic,
                   ll_b1=null.ll, bic_b1=null.bic, **dict(zip(GRAPH_PARAMS, p)),
                   scale=np.exp(p[2]), delta=np.exp(p[3]), range_km=np.exp(p[6]),
                   alpha=np.exp(p[0] + moment - p[1] * model.center), grad=res.grad_max,
                   grad_b1=null.grad_max, **{'null_' + s: v for s, v in zip(GRAPH_PARAMS, null.params)})
        fits.append(row)
        z, e = model.scores(p)
        vals, u = linalg.eigh(model.correlation(p))
        sym = u @ ((u.T @ z) / np.sqrt(vals))
        scores = [('marginal', z), ('innovation', e), ('symmetric_root', sym)]
        if label in ('matern_symmetric_k1', 'matern_skew_k1'):
            for tag, order in [('decreasing_x', np.argsort(-x)), ('latitude', np.argsort(loc[:, 0])),
                               ('longitude', np.argsort(loc[:, 1]))]:
                scores.append((tag, model.scores(p, order)[1]))
        for tag, value in scores:
            diag.append(record(label + '_' + tag, value, x, dist, 999, 6727300))
        print(label, 'BIC / gain / beta', np.round([res.bic, null.bic - res.bic, p[1]], 6),
              'p', np.round([compatibility(x, s)['p'] for _, s in scores], 4), flush=True)
    write_rows(OUT / 'graph_fits.csv', fits)
    write_rows(OUT / 'graph_diagnostics.csv', diag)


if __name__ == '__main__':
    main()
