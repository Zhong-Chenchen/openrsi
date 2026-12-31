"""Person model conditioned on a positive mask and its fixed total.

Uses an exponentially tilted zero-truncated Poisson representation and a
roots-of-unity calculation for its total-count probability.
"""
import json
import itertools
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, special

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'scripts'))
from audit_americas import brazil


def conditional_score(beta, t, y, grid=2048):
    weights = special.softmax(beta*t)
    total = int(y.sum())
    def expected(scale):
        q = scale*weights
        return np.sum(q/(-np.expm1(-q))) - total
    scale = optimize.brentq(expected, 1.e-10, float(total), xtol=1e-10)
    q = scale*weights
    log_marginals = np.sum(y*np.log(q)-q-special.gammaln(y+1)-np.log(-np.expm1(-q)))
    freq = 2j*np.pi*np.arange(grid)/grid
    accum = np.zeros(grid, dtype=complex)
    # Sum log characteristic functions in bounded-size chunks.
    # The difference is stable at the fitted beta, including the high-count cities.
    for block in np.array_split(q, max(1, int(np.ceil(len(q)/100)))):
        v = block[:,None]
        z = np.exp(freq)[None,:]
        with np.errstate(divide='ignore', invalid='ignore', under='ignore'):
            phi = (np.exp(v*(z-1))-np.exp(-v)) / (-np.expm1(-v))
            accum += np.log(phi).sum(axis=0)
    coeff = np.mean(np.exp(accum-freq*total))
    prob_total = float(coeff.real)
    if prob_total <= 0 or abs(coeff.imag) > 1e-8*prob_total:
        raise ArithmeticError((beta, grid, coeff))
    return float(log_marginals-np.log(prob_total)), prob_total, float(scale)


def alias_tail_bound(beta, t, total, scale, grid):
    q = scale*special.softmax(beta*t)
    def log_mgf(s):
        shifted = q*np.exp(s)
        return float(np.sum(q*np.expm1(s)+np.log(-np.expm1(-shifted))
                            -np.log(-np.expm1(-q))))
    bounds = []
    for target, interval in ((total-grid, (-3., 0.)), (total+grid, (0., 2.))):
        fit = optimize.minimize_scalar(lambda s: log_mgf(s)-s*target,
                                       bounds=interval, method='bounded')
        if not fit.success:
            raise ArithmeticError(fit.message)
        bounds.append(float(np.exp(fit.fun)))
    return sum(bounds)


def finite_enumeration_check():
    t = np.array([-1., .1, .9])
    y = np.array([1., 3., 4.])
    beta = 1.1
    weights = special.softmax(beta*t)
    log_masses = []
    for a, b in itertools.product(range(1, 7), repeat=2):
        c = 8-a-b
        if c < 1:
            continue
        v = np.array([a,b,c])
        log_masses.append(float(v@np.log(weights)-special.gammaln(v+1).sum()))
    exact = float(y@np.log(weights)-special.gammaln(y+1).sum()
                  -special.logsumexp(log_masses))
    fft_value = conditional_score(beta,t,y,grid=512)[0]
    return {'positive_compositions':len(log_masses), 'enumerated_loglik':exact,
            'fft_loglik':fft_value, 'abs_difference':abs(fft_value-exact)}


def main():
    data, _ = brazil()
    take = data['aids'] > 0
    y = data['aids'][take]
    logx = np.log(data['pop'][take])
    t = logx-logx.mean()
    result = optimize.minimize_scalar(lambda b: -conditional_score(b,t,y)[0],
                                      bounds=(.01,3.), method='bounded',
                                      options={'xatol':1e-7,'maxiter':100})
    if not result.success:
        raise ArithmeticError(result.message)
    beta = float(result.x)
    ll, probability, scale = conditional_score(beta,t,y)
    ll_double, probability_double, _ = conditional_score(beta,t,y,grid=4096)
    out = {'conditional_person_beta':beta, 'conditional_person_loglik':ll,
           'conditional_person_bic':float(-2*ll+np.log(len(y))),
           'n_positive':len(y), 'total':int(y.sum()), 'tilt_scale':scale,
           'tilted_total_probability_grid_2048':probability,
           'tilted_total_probability_grid_4096':probability_double,
           'grid_2048_alias_absolute_probability_bound':alias_tail_bound(beta,t,int(y.sum()),scale,2048),
           'loglik_grid_difference':ll_double-ll,
           'finite_enumeration':finite_enumeration_check(),
           'optimizer_evaluations':int(result.nfev), 'optimizer_success':bool(result.success)}
    (OUT/'person_reference.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__ == '__main__':
    main()
