"""Calibration for the two-level GDP fit, with deterministic resumable draws."""
import argparse
import csv
from time import monotonic

import numpy as np
from scipy import stats

from classical import compatibility
from gdp import OUT
from gdp_bootstrap import summarize
from gdp_hierarchy import parameters, sample
from hierarchy import FIELDS, Hierarchy
from series import write_rows


def stats_for(m, p, orders, nb):
    scores = {name: m.scores(p, order) for name, order in orders.items()}
    z = scores['ascending']
    values = {'k3_' + key: compatibility(m.x, eps)['k3'] for key, eps in scores.items()}
    values['max_whitened'] = max(values.values())
    values['ks'] = stats.kstest(z, 'norm').statistic
    values['ad'] = stats.anderson(z).statistic
    values['max_abs'] = np.max(np.abs(z))
    values['size_variance'] = abs(stats.spearmanr(m.x, z**2).statistic)
    y = np.exp(m.ly)
    mu = np.exp(m.log_mean(p))
    values['pearson'] = np.sum((y - mu)**2 / mu)
    values['neyman'] = np.sum((y - mu)**2 / y)
    for tag, vec in [('signed', z), ('squared', z**2)]:
        v = vec - vec.mean()
        for k in (1, 4, 8, 16):
            i = v @ v[nb[:, :k]].mean(axis=1) / (v @ v)
            values[f'{tag}_I{k}'] = abs(i + 1 / (m.n - 1))
    return values


def run(seed, count):
    start = monotonic()
    data, coord, dist, graph, groups = sample()
    target = OUT / f'hierarchy_mc_{seed}'
    target.mkdir(exist_ok=True, parents=True)
    p, _ = parameters()
    source = Hierarchy(data.x, data.y, dist, graph, groups)
    orders = dict(ascending=np.argsort(data.x), descending=np.argsort(-data.x),
                  lat=np.argsort(coord[:, 0]), lon=np.argsort(coord[:, 1]))
    nb = np.argsort(dist, axis=1)[:, 1:17]
    checkpoint = target / 'draws.csv'
    rows = []
    if checkpoint.exists():
        with checkpoint.open() as f:
            for i, row in enumerate(csv.DictReader(f)):
                assert int(row['replicate']) == i
                rows.append({k: int(v) if k in ('replicate', 'starts') else float(v)
                             for k, v in row.items()})
    for i in range(len(rows), count + 1):
        if i == 0:
            fit = source
            param = p
            ll = -fit.objective(p)[0]
            starts = [p]
            trials = [-ll]
        else:
            rng = np.random.default_rng([seed, i])
            y = source.generate(p, rng)
            fit = Hierarchy(data.x, y, dist, graph, groups)
            starts = [p]
            if i % 10 == 0:
                starts.append(list(fit.starts())[1])
            param, ll, _, trials = fit.fit(starts=starts)
        values = stats_for(fit, param, orders, nb)
        row = dict(replicate=i, ll=ll, starts=len(starts), added_ll=trials[0] + ll,
                   **dict(zip(FIELDS, param)), **values)
        rows.append(row)
        if i % 10 == 0 or i == count:
            partial = target / 'running.csv'
            write_rows(partial, rows)
            partial.replace(checkpoint)
            print('completed', i, 'elapsed', round(monotonic() - start, 2), flush=True)
    measures = list(rows[0])[list(rows[0]).index('k3_ascending'):]
    output = summarize(rows[:count + 1], measures)
    write_rows(target / 'tests.csv', output)
    print([(r['measure'], round(r['p'], 4)) for r in output])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=6727311)
    parser.add_argument('--count', type=int, default=200)
    args = parser.parse_args()
    run(args.seed, args.count)
