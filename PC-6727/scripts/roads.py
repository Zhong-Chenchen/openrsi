"""Repeat the spatial fits on the original 459-road sample using audited UA locations."""
import csv
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy import linalg

from gdp import record
from gdp_graph import GRAPH_PARAMS
from series import RESULTS, paper, write_rows
from spatial import Model, distances, local_graph

OUTPUT = RESULTS / 'us_roads'


def roads():
    path = Path('.cache/audit_roads/roads459.csv')
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != 'e3d067ae2fcd2b72e80b74b167538957037125ddc4771e6ba340769b275c2080':
        raise ValueError('Check changes to the geocoding audit before use')
    lookup = list(csv.DictReader(path.open()))
    sample = paper('usa_miles')
    assert [(k, int(x), float(y)) for k, x, y in zip(sample.key, sample.x, sample.y)] == [
        (r['key'], int(r['x']), float(r['y'])) for r in lookup]
    return sample, lookup


def proxies(lookup, year):
    suffix = {2019: '', 2017: '17'}[year]
    return np.array([[float(r['lat' + suffix]), float(r['lon' + suffix])] for r in lookup])


def run():
    data, lookup = roads()
    x, y = data.x, data.y
    fits, diagnostics = [], []
    configurations = [('skew', 'matern', 1), ('skew', 'matern', 0), ('skew', 'iid', 0),
                      ('normal', 'matern', 1), ('symmetric', 'matern', 1)]
    for year in (2019, 2017):
        coords = proxies(lookup, year)
        d = distances(coords)
        for shape, kernel, k in configurations:
            if year == 2017 and (shape != 'skew' or k != 1):
                continue
            tag = f'{year}_{kernel}_{shape}_k{k}'
            graph = local_graph(d, k) if k else None
            model = Model(x, y, d, shape=shape, kernel=kernel, graph=graph)
            result = model.fit()
            p = result.params
            null = model.fit(fixed=1., starts=[p, *model.starts(1.)])
            gain = null.bic - result.bic
            alpha = np.exp(model.log_mean(p)[0] - p[1] * np.log(x[0]))
            fits.append(dict(model=tag, n=len(x), k=result.k, ll=result.ll, bic=result.bic, ll_b1=null.ll,
                             delta_bic=gain, alpha=alpha, scale=np.exp(p[2]), delta=np.exp(p[3]),
                             range_km=np.exp(p[6]), grad=result.grad_max, grad_b1=null.grad_max,
                             **dict(zip(GRAPH_PARAMS, p)), **{'null_' + key: val for key, val in
                                                           zip(GRAPH_PARAMS, null.params)}))
            z, eps = model.scores(p)
            scores = [('marginal', z)]
            if kernel != 'iid':
                vals, q = linalg.eigh(model.correlation(p))
                scores += [('ascending', eps), ('symmetric_root', q @ ((q.T @ z) / np.sqrt(vals)))]
                for label, order in [('descending', np.argsort(-x)), ('latitude', np.argsort(coords[:, 0])),
                                     ('longitude', np.argsort(coords[:, 1]))]:
                    scores.append((label, model.scores(p, order)[1]))
            ps = []
            for label, a in scores:
                row = record(tag + '_' + label, a, x, d, 999, 6727400)
                var = record(tag + '_' + label, a**2, x, d, 999, 6727400)
                row.update({'squared_' + key: v for key, v in var.items() if key.startswith(('I', 'perm'))})
                ps.append(row['p'])
                diagnostics.append(row)
            write_rows(OUTPUT / 'fits.csv', fits)
            write_rows(OUTPUT / 'diagnostics.csv', diagnostics)
            print(tag, np.round([p[1], result.bic, gain, p[5], p[6]], 5), 'K3 p', np.round(ps, 5), flush=True)


if __name__ == '__main__':
    run()
