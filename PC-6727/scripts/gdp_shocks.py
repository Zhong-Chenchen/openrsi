"""Fit both independent-city and regional volatility variants on the US GDP series."""
import csv
import numpy as np
from scipy import special

from audit_americas import us_gdp
from gdp import OUT, record
from series import write_rows
from shocks import PARAMS, Shocks, regions
from spatial import distances, local_graph


def get_parameters(tag):
    with (OUT / 'shock_fits.csv').open() as f:
        row = next(r for r in csv.DictReader(f) if r['model'] == tag)
    return tuple(np.array([float(row[prefix + k]) for k in PARAMS]) for prefix in ('', 'null_'))


def investigate():
    data, coord, _ = us_gdp()
    x, y = data.x, data.y
    dist = distances(coord)
    graph = local_graph(dist)
    fits, diags = [], []
    for region, skew in [('state', False), ('city', False), ('state', True), ('city', True)]:
        label = region + ('_shift' if skew else '_symmetric')
        model = Shocks(x, y, dist, graph, regions(data.key, region), skew=skew)
        p, ll, k, runs = model.fit()
        b1, ll1, k1, runs1 = model.fit(fixed=1., starts=[p, *model.starts()])
        bic = k * np.log(len(x)) - 2 * ll
        row = dict(model=label, n=len(x), k=k, groups=len(model.states), ll=ll, bic=bic, ll_b1=ll1,
                   delta_bic=k1 * np.log(len(x)) - 2 * ll1 - bic,
                   **dict(zip(PARAMS, p)), **{'null_' + s: v for s, v in zip(PARAMS, b1)},
                   alpha=np.exp(p[0] - model.center * p[1]), s=np.exp(p[2]), prob=special.expit(p[3]),
                   ratio=np.exp(p[4]), range_km=np.exp(p[7]),
                   **{f'nll_start{i}': f for i, f in enumerate(runs)},
                   **{f'nll1_start{i}': f for i, f in enumerate(runs1)})
        fits.append(row)
        orders = [('ascending', np.argsort(x))]
        if region == 'state':
            orders.extend([('descending', np.argsort(-x)), ('latitude', np.argsort(coord[:, 0])),
                           ('longitude', np.argsort(coord[:, 1]))])
        for tag, order in orders:
            eps = model.scores(p, order)
            result = record(label + '_' + tag, eps, x, dist, 999, 6727300)
            volatility = record(label + '_' + tag + '_squared', eps**2, x, dist, 999, 6727300)
            for field in ('I1','perm1','I4','perm4','I8','perm8','I16','perm16'):
                result['squared_' + field] = volatility[field]
            diags.append(result)
            print(result['score'], 'b / BIC / gain / p',
                  np.round([p[1], bic, row['delta_bic'], result['p']], 5),
                  'min signed/squared spatial p',
                  min(v for key, v in result.items() if 'perm' in key), flush=True)
        write_rows(OUT / 'shock_fits.csv', fits)
        write_rows(OUT / 'shock_diagnostics.csv', diags)


if __name__ == '__main__':
    investigate()
