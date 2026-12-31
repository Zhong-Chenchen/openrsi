"""Compare regional/city mixtures with fixed and free jump spread."""
import csv
import numpy as np
from scipy import special

from audit_americas import us_gdp
from gdp import OUT, record
from hierarchy import FIELDS, Hierarchy
from series import write_rows
from shocks import regions
from spatial import distances, local_graph


def sample():
    data, coord, _ = us_gdp()
    dist = distances(coord)
    graph = local_graph(dist)
    groups = regions(data.key, 'state')
    return data, coord, dist, graph, groups


def parameters(tag='matern_jump'):
    with (OUT / 'hierarchy_fits.csv').open() as f:
        row = next(r for r in csv.DictReader(f) if r['model'] == tag)
    return tuple(np.array([float(row[prefix + k]) for k in FIELDS]) for prefix in ('', 'null_'))


def fit_all():
    data, loc, dist, graph, groups = sample()
    x, y = data.x, data.y
    fits, diagnostics = [], []
    for kernel, spread in [('matern', True), ('matern', False), ('exp', True), ('gauss', True)]:
        m = Hierarchy(x, y, dist, graph, groups, jump_var=spread, kernel=kernel)
        label = kernel + ('_jump' if spread else '_point')
        p, ll, k, runs = m.fit()
        null, null_ll, k0, runs0 = m.fit(fixed=1., starts=[p, *m.starts()])
        bic = k * np.log(len(y)) - 2 * ll
        gain = k0 * np.log(len(y)) - 2 * null_ll - bic
        row = dict(model=label, n=len(y), k=k, ll=ll, ll_b1=null_ll, bic=bic, delta_bic=gain,
                   **dict(zip(FIELDS, p)), **{'null_' + f: a for f, a in zip(FIELDS, null)},
                   alpha=np.exp(p[0] - m.center * p[1]), s=np.exp(p[2]), prob=special.expit(p[3]),
                   ratio=np.exp(p[4]), range_km=np.exp(p[7]), jump=special.expit(p[9]),
                   **{f'nll_start{i}': f for i, f in enumerate(runs)},
                   **{f'nll1_start{i}': f for i, f in enumerate(runs0)})
        fits.append(row)
        print(label, 'beta/BIC/gain', np.round([p[1], bic, gain], 6), flush=True)
        for tag, order in [('ascending', np.argsort(x)), ('descending', np.argsort(-x)),
                           ('latitude', np.argsort(loc[:, 0])), ('longitude', np.argsort(loc[:, 1]))]:
            z = m.scores(p, order)
            result = record(label + '_' + tag, z, x, dist, 999, 6727300)
            squared = record(label + '_' + tag + '_squared', z**2, x, dist, 999, 6727300)
            for field in ('I1', 'perm1', 'I4', 'perm4', 'I8', 'perm8', 'I16', 'perm16'):
                result['squared_' + field] = squared[field]
            diagnostics.append(result)
            print(tag, 'K3 p, spatial min p', round(result['p'], 5),
                  min(v for key, v in result.items() if 'perm' in key), flush=True)
        write_rows(OUT / 'hierarchy_fits.csv', fits)
        write_rows(OUT / 'hierarchy_diagnostics.csv', diagnostics)


if __name__ == '__main__':
    fit_all()
