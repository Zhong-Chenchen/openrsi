"""Independent negative-binomial likelihood checks for PC-6728 #8638 §5 on 2010 AIDS."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, gammaln
from scipy.stats import nbinom

from audit_americas import brazil
from classical import person_prob
from series import RESULTS, write_rows


def fit_mean(z, y, form):
    means = {'power': [-.8, 1.2], 'quadratic': [-.8, 1.2, 0.], 'iso': [-.8],
             'transition': [-1.8, .3, 1.5, -.3]}

    def predictions(par):
        main = par[:-2]
        if form == 'transition':
            v = expit((z - main[2]) * np.exp(-main[3]))
            mu = np.exp(z) * ((1 - v) * np.exp(main[0]) + v * np.exp(main[1]))
        elif form == 'iso':
            mu = np.exp(main[0] + z)
        else:
            mu = np.exp(np.polynomial.polynomial.polyval(z, main))
        r = np.exp(-par[-2] - par[-1] * z)
        return mu, r

    def negative_ll(par):
        mu, r = predictions(par)
        return -np.sum(gammaln(y + r) - gammaln(r) - gammaln(y + 1)
                       - r * np.log1p(mu / r) - y * np.log1p(r / mu))

    initial = means[form] + [-.3, -.2]
    res = minimize(negative_ll, initial, method='Nelder-Mead',
                   options={'xatol': 1e-7, 'fatol': 1e-8, 'maxiter': 4000})
    if not res.success:
        raise RuntimeError(res.message)
    mu, r = predictions(res.x)
    check = nbinom.logpmf(y, r, r / (r + mu)).sum()
    assert abs(check + res.fun) < 1e-7
    return res.x, check


def recheck():
    frame, _ = brazil()
    aids = frame['aids']
    subsets = [('positive', aids > 0, (.867, .1553)), ('in_file', frame['in_file'], (1.257, .0027)),
               ('census', frame['pop'] > 0, (1.320, -.0313))]
    targets = {'iso': -5551.81, 'power': -5317.66, 'quadratic': -5309.49, 'transition': -5300.67}
    for subset, take, (beta, curvature) in subsets:
        x, y = frame['pop'][take], aids[take]
        z = np.log(x) - np.log(x).mean()
        poisson, _ = person_prob(z, y)
        power, ll0 = fit_mean(z, y, 'power')
        quad, ll1 = fit_mean(z, y, 'quadratic')
        row = dict(subset=subset, n=len(y), zero=int(np.sum(y == 0)), poisson=poisson,
                   power_b=power[1], power_ref=beta, quadratic_b2=quad[2], b2_ref=curvature,
                   ll_power=ll0, ll_quad=ll1, lrt_quad=2 * (ll1 - ll0),
                   ll_iso=np.nan, ll_transition=np.nan, lrt_transition=np.nan)
        if subset == 'census':
            _, ll_iso = fit_mean(z, y, 'iso')
            _, ll_trans = fit_mean(z, y, 'transition')
            row.update(ll_iso=ll_iso, ll_transition=ll_trans, lrt_transition=2 * (ll_trans - ll0))
            for reported, observed in zip(targets.values(), [ll_iso, ll0, ll1, ll_trans]):
                assert abs(reported - observed) <= .005, (reported, observed)
        yield row


if __name__ == '__main__':
    output = RESULTS / 'baseline/recheck_8638.csv'
    write_rows(output, recheck())
    print(output.read_text(), end='')
