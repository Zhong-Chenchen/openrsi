"""Profile challenges to the GDP slope under enlarged parameter boxes and mean curves."""
import numpy as np
from scipy.special import expit, logit

from classical import compatibility
from gdp import OUT
from gdp_hierarchy import parameters, sample
from hierarchy import FIELDS, Hierarchy
from series import write_rows


def expand(model):
    # Finite exploratory bounds. Both logit axes now cover probabilities above 1/2.
    model.bounds[3] = (logit(.0001), logit(.9999))
    model.bounds[5] = (-8., 8.)
    model.bounds[9] = (logit(.0001), logit(.9999))
    model.bounds[10] = (0., 50.)


def stationary(model, p, fixed):
    score = model.objective(p)[1]
    if fixed:
        score[1] = 0.
    projected = [v if lo is None else x - np.clip(x - v, lo, hi)
                 for x, v, (lo, hi) in zip(p, score, model.bounds)]
    return np.max(np.abs(projected))


def run():
    cities, coord, dist, graph, groups = sample()
    x, y = cities.x, cities.y
    t = np.log(x) - np.log(x).mean()
    fits, trials = [], []
    for kernel, kind in [('matern', 'expanded'), ('exp', 'expanded'), ('matern', 'hetero'),
                         ('matern', 'quadratic'), ('matern', 'hinge')]:
        hetero = kind == 'hetero'
        col = {'quadratic': t*t, 'hinge': np.maximum(t, 0)}.get(kind)
        extra = None if col is None else col[:, None]
        m = Hierarchy(x, y, dist, graph, groups, kernel=kernel, hetero=hetero, extra=extra)
        expand(m)
        more = int(hetero or col is not None)
        free, linear = [np.r_[v, np.zeros(more)] for v in parameters(kernel + '_jump')]
        second = free.copy()
        second[3] = logit(.7)
        second[9] = logit(.85)
        second[5] = -2.
        starts = [free, second, list(m.starts())[1]]
        for constraint in ('free', 'linear'):
            if col is not None and constraint == 'linear':
                # This nested straight-line null is the expanded fit already recorded.
                continue
            fixed = constraint == 'linear'
            if fixed:
                starts = [linear, second, p, starts[-1]]
            p, ll, k, nlls = m.fit(fixed=1. if fixed else None, starts=starts)
            for i, value in enumerate(nlls):
                trials.append(dict(kernel=kernel, kind=kind, constraint=constraint, attempt=i, nll=value))
            z = m.scores(p)
            bic = k*np.log(len(y)) - 2*ll
            row = dict(kernel=kernel, kind=kind, constraint=constraint, n=len(y), k=k, ll=ll, bic=bic,
                       **dict(zip(FIELDS, p)), extra=p[-1] if more else 0., jump=expit(p[9]),
                       regional=expit(p[3]), grad=stationary(m, p, fixed),
                       **{'stat_' + key: val for key, val in compatibility(x, z).items()})
            fits.append(row)
            write_rows(OUT / 'sensitivity.csv', fits)
            write_rows(OUT / 'sensitivity_starts.csv', trials)
            print(kernel, kind, constraint, 'beta, BIC, jump prob, extra, grad, K3 p',
                  np.round([p[1], bic, row['jump'], row['extra'], row['grad'], row['stat_p']], 7), flush=True)


if __name__ == '__main__':
    run()
