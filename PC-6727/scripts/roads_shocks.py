"""Apply the exact independent city shock filter to both audited US road frames."""
import numpy as np
from scipy.special import expit

from gdp import record
from roads import OUTPUT, proxies, roads
from series import write_rows
from shocks import PARAMS, Shocks
from spatial import distances, local_graph


def run():
    cities, lookup = roads()
    rows, diag = [], []
    for year, skew, pairs in [(2019, False, False), (2019, True, False),
                              (2019, True, True), (2017, True, False)]:
        d = distances(proxies(lookup, year))
        label = f'{year}_' + ('skew' if skew else 'symmetric') + ('_pairs' if pairs else '')
        m = Shocks(cities.x, cities.y, d, local_graph(d), np.arange(len(d)), skew=skew)
        if not pairs:
            m.bounds[8] = (0., 0.)
        p, ll, k, runs = m.fit()
        b1, ll1, k1, runs1 = m.fit(fixed=1., starts=[p, *m.starts()])
        bic = k * np.log(m.n) - 2 * ll
        gain = k1 * np.log(m.n) - 2 * ll1 - bic
        rows.append(dict(model=label, n=m.n, k=k, ll=ll, bic=bic, ll_b1=ll1, delta_bic=gain,
                         **dict(zip(PARAMS, p)), **{'null_' + s: v for s, v in zip(PARAMS, b1)},
                         alpha=np.exp(p[0] - m.center * p[1]), s=np.exp(p[2]), prob=expit(p[3]),
                         ratio=np.exp(p[4]), range_km=np.exp(p[7]),
                         **{f'nll_start{i}': f for i, f in enumerate(runs)},
                         **{f'nll1_start{i}': f for i, f in enumerate(runs1)}))
        eps = m.scores(p)
        result = record(label, eps, m.x, d, 999, 6727400)
        square = record(label, eps**2, m.x, d, 999, 6727400)
        result.update({'squared_' + s: v for s, v in square.items() if s.startswith(('I', 'perm'))})
        diag.append(result)
        print(label, 'beta/BIC/gain/p', np.round([p[1], bic, gain, result['p']], 6),
              'min spatial p', min(v for s, v in result.items() if 'perm' in s), flush=True)
        write_rows(OUTPUT / 'shock_fits.csv', rows)
        write_rows(OUTPUT / 'shock_diagnostics.csv', diag)


if __name__ == '__main__':
    run()
