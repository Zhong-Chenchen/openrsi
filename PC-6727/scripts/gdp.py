"""US 2013 GDP: exact spatial likelihoods and prespecified diagnostics."""
import argparse
from pathlib import Path
import numpy as np
from scipy import linalg, stats

from audit_americas import us_gdp
from classical import compatibility, fit as old_fit
from series import RESULTS, write_rows
from spatial import Model, distances, log_moment

NAMES = ['c', 'beta', 'log_scale', 'log_delta', 'skew', 'rho', 'log_range']
OUT = RESULTS / 'us_gdp'


def moran(z, dist, k, permutations, seed):
    """Directed row-normalized kNN. Monte Carlo permutation diagnostic, two tails."""
    neighbors = np.argsort(dist, axis=1)[:, 1:k + 1]
    v = z - z.mean()
    n = len(v)
    ss = v @ v
    obs = (v @ v[neighbors].mean(axis=1)) / ss
    rng = np.random.default_rng(seed)
    exceed = 0
    for j in range(0, permutations, 64):
        count = min(64, permutations - j)
        p = rng.permuted(np.broadcast_to(v, (count, n)), axis=1)
        stats_i = np.einsum('ij,ij->i', p, p[:, neighbors].mean(axis=2)) / ss
        exceed += np.count_nonzero(np.abs(stats_i + 1 / (n - 1)) >= abs(obs + 1 / (n - 1)))
    return obs, (exceed + 1) / (permutations + 1)


def record(label, z, x, dist, nperm, seed):
    row = dict(score=label, **compatibility(x, z), mean=z.mean(), sd=z.std(),
               ks_stat=stats.kstest(z, 'norm').statistic, ad_stat=stats.anderson(z).statistic)
    for k in (1, 4, 8, 16):
        row[f'I{k}'], row[f'perm{k}'] = moran(z, dist, k, nperm, seed)
    return row


def investigate(nperm=999, seed=6727300):
    cities, loc, _ = us_gdp()
    x, y = cities.x, cities.y
    dist = distances(loc)
    fits, diag = [], []
    for kernel in ('iid', 'matern', 'exp', 'gauss'):
        for shape in ('normal', 'symmetric', 'skew'):
            if kernel in ('exp', 'gauss') and shape != 'skew':
                continue
            model = Model(x, y, dist, shape=shape, kernel=kernel)
            res = model.fit()
            p = res.params
            if kernel == 'iid' and shape == 'normal':
                assert abs(res.ll - old_fit(x, y, 'L2').loglik) < 1e-7
            null = model.fit(fixed=1., starts=[p, *model.starts(1.)])
            moment = log_moment(np.exp(p[2]), np.exp(p[3]), p[4])
            coef = np.exp(p[0] + moment - model.center * p[1])
            label = f'{kernel}_{shape}'
            row = dict(model=label, n=len(y), k=res.k, ll=res.ll, bic=res.bic,
                       delta_bic=null.bic - res.bic, ll_b1=null.ll, bic_b1=null.bic,
                       **dict(zip(NAMES, p)), scale=np.exp(p[2]), delta=np.exp(p[3]),
                       range_km=np.exp(p[6]) if kernel != 'iid' else np.nan,
                       alpha=coef, grad=res.grad_max, grad_b1=null.grad_max,
                       **{'null_' + s: v for s, v in zip(NAMES, null.params)})
            fits.append(row)
            z, e = model.scores(p)
            diag.append(record(label + '_marginal', z, x, dist, nperm, seed))
            if kernel != 'iid':
                diag.append(record(label + '_innovation', e, x, dist, nperm, seed))
            print(label, 'b,BIC,gain', np.round([p[1], res.bic, null.bic - res.bic], 5),
                  'K3p,marginal,innov', [round(compatibility(x, a)['p'], 5) for a in (z, e)],
                  'I4,p', round(diag[-1]['I4'], 4), diag[-1]['perm4'], flush=True)
            if label == 'matern_skew':
                v, u = linalg.eigh(model.correlation(p))
                sym = u @ ((u.T @ z) / np.sqrt(v))
                diag.append(record('matern_skew_symmetric_root', sym, x, dist, nperm, seed))
                for tag, order in [('decreasing_x', np.argsort(-x)), ('latitude', np.argsort(loc[:, 0])),
                                   ('longitude', np.argsort(loc[:, 1]))]:
                    other = model.scores(p, order)[1]
                    diag.append(record('matern_skew_' + tag, other, x, dist, nperm, seed))
    write_rows(OUT / 'fits.csv', fits)
    write_rows(OUT / 'diagnostics.csv', diag)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--permutations', type=int, default=999)
    parser.add_argument('--seed', type=int, default=6727300)
    args = parser.parse_args()
    investigate(args.permutations, args.seed)
