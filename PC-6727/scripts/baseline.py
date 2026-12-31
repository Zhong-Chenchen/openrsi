"""Recreate Table 1, retaining discrepant fits and both compatibility conventions."""
import argparse
import json
from time import monotonic

import numpy as np

from classical import compatibility, fit, population_test, released_bic
from series import MODELS, RESULTS, TABLE, paper, read, write_rows

CACHED = {'L2': 'LogNormalFixedDAnalysis', 'L': 'LogNormalAnalysis', 'G1': 'FixedDAnalysis',
          'G': 'ConstrainedDAnalysis', 'P': 'PopulationAnalysis'}


def cached(name, model):
    try:
        source = json.loads(read(f'_results/mle_{CACHED[model]}_{name}_512_100.json'))
    except KeyError:
        return np.nan, np.nan, np.nan
    i = 0 if model == 'P' else 1
    return source['params'][i], source['errors'][i], -source['-log_likelihood']


def decision(delta_bic, b):
    if delta_bic < 0:
        return '='
    if delta_bic < 6:
        return '?'
    return '+' if b > 1 else '-'


def reproduce(seed, size, dest):
    fits, tests, sims = [], [], []
    for index, (name, ref) in enumerate(TABLE.items()):
        data = paper(name).positive()
        x, y = data.x, data.y
        n = len(x)
        rows = []
        for j, model in enumerate(MODELS):
            free = fit(x, y, model)
            fixed = fit(x, y, model, fixed_beta=True)
            cached_b, cached_error, cached_ll = cached(name, model)
            if model == 'P':
                test = population_test(x, y, free, seed + index, samples=size)
                sims.append(dict(series=name, **test))
                p = test['p']
                p_standard = np.nan
                obj = free.score_ll
            else:
                test = compatibility(x, free.residuals(y, released=True))
                alt = compatibility(x, free.residuals(y))
                tests.append(dict(series=name, model=model, **test, sd_k3=alt['k3'], sd_p=alt['p']))
                p = test['p']
                p_standard = alt['p']
                obj = free.loglik
            bic = released_bic(free, y)
            delta = released_bic(fixed, y) - bic
            b_pub = float(ref[model])
            rows.append(dict(series=name, model=model, n=n, beta=free.beta, printed=b_pub,
                             diff=free.beta - b_pub, cached_beta=cached_b, cache_diff=free.beta - cached_b,
                             printed_bar=float(ref['se' + model]), cached_bar=cached_error,
                             delta=free.delta, alpha=free.alpha, gamma=free.gamma,
                             k=free.k, ll=free.loglik, ll_b1=fixed.loglik, ll_gain_over_cache=obj - cached_ll,
                             bic_release=bic, bic_n=free.bic(n), delta_bic_release=delta,
                             delta_bic_n=fixed.bic(n) - free.bic(n),
                             p_release=p, p_sd=p_standard, passes=bool(p > .05),
                             star=model in ref['passes'].split(), decision=decision(delta, free.beta),
                             printed_decision=ref['decision'][j], printed_best=ref['best']))
        best = min(rows, key=lambda r: r['bic_release'])['model']
        for row in rows:
            row['best'] = best
        fits.extend(rows)
        print(name, n, best, ''.join(r['decision'] for r in rows),
              'passes', [r['model'] for r in rows if r['passes']], flush=True)
    write_rows(dest / 'fits.csv', fits)
    write_rows(dest / 'k3.csv', tests)
    write_rows(dest / 'person_mc.csv', sims)
    print('Within 0.005', sum(abs(r['diff']) <= .005 for r in fits), '/', len(fits))
    for row in fits:
        if abs(row['diff']) > .005:
            print(row['series'], row['model'], row['beta'], row['printed'], row['cached_beta'])
    print('Matches (star, decision, winner)', sum(r['passes'] == r['star'] for r in fits),
          sum(r['decision'] == r['printed_decision'] for r in fits),
          sum(r['best'] == r['printed_best'] for r in fits[::5]))


def bootstrap(seed, size, dest):
    summaries, draws = [], []
    for index, (name, ref) in enumerate(TABLE.items()):
        data = paper(name).positive()
        n = len(data.y)
        rng = np.random.default_rng(seed + index)
        base = np.array([fit(data.x, data.y, m).beta for m in MODELS])
        bs = np.empty((size, len(MODELS)))
        for i in range(size):
            take = rng.integers(n, size=n)
            x, y = data.x[take], data.y[take]
            bs[i] = [fit(x, y, m, thorough=False).beta for m in MODELS]
            draws.append(dict(series=name, replicate=i, **dict(zip(MODELS, bs[i]))))
        for j, model in enumerate(MODELS):
            v = bs[:, j]
            bar = 2 * np.sqrt(np.mean((v - base[j])**2))
            ref_bar = float(ref['se' + model])
            summaries.append(dict(series=name, model=model, seed=seed + index, n_draw=size,
                                  std=v.std(ddof=1), twice_rms=bar, q025=np.quantile(v, .025),
                                  q975=np.quantile(v, .975), printed=ref_bar, diff=bar - ref_bar))
        print(name, np.round([r['twice_rms'] for r in summaries[-5:]], 4), flush=True)
        write_rows(dest / 'bootstrap.csv', summaries)
        write_rows(dest / 'bootstrap_draws.csv', draws)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--bootstrap', action='store_true')
    parser.add_argument('--seed', type=int, default=6727100)
    parser.add_argument('--size', type=int)
    parser.add_argument('--folder', default='baseline')
    args = parser.parse_args()
    start = monotonic()
    if args.bootstrap:
        bootstrap(args.seed, args.size or 100, RESULTS / args.folder)
    else:
        reproduce(args.seed, args.size or 200, RESULTS / args.folder)
    print('Elapsed seconds', round(monotonic() - start, 2))
