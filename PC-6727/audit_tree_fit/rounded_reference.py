"""Refit the four continuous references after a specified rounding channel."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, special

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from audit_americas import brazil
from classical import fit


def log_interval_normal(low, high):
    """Stable log probability of a standard normal interval."""
    use_sf = low > 0
    big = np.where(use_sf, special.log_ndtr(-low), special.log_ndtr(high))
    small = np.where(use_sf, special.log_ndtr(-high), special.log_ndtr(low))
    with np.errstate(divide='ignore', invalid='ignore'):
        return big + np.log(-np.expm1(small - big))


def conditional_ll(p, family, t, y):
    c, b, h, d = p
    log_mu = c + b*t
    if family.startswith('L'):
        var = np.logaddexp(0., h + (d-2.)*b*t)
        sd = np.sqrt(var)
        loc = log_mu - var/2.
        low = (np.log(y-.5)-loc)/sd
        high = (np.log(y+.5)-loc)/sd
        threshold = (np.log(.5)-loc)/sd
    else:
        mu = np.exp(log_mu)
        sd = np.exp((h+d*b*t)/2.)
        low = (y-.5-mu)/sd
        high = (y+.5-mu)/sd
        threshold = (.5-mu)/sd
    return float(np.sum(log_interval_normal(low, high) - special.log_ndtr(-threshold)))


def main():
    data, _ = brazil()
    sel = data['aids'] > 0
    x, y = data['pop'][sel], data['aids'][sel]
    t = np.log(x)-np.log(x).mean()
    results = []
    for family in ('L2','L','G1','G'):
        ref = fit(x, y, family)
        b = ref.beta
        central_mu = np.exp(np.log(ref.alpha)+b*np.log(x).mean())
        if family.startswith('L'):
            h = np.log(ref.gamma)+(ref.delta-2.)*np.log(central_mu)
            d_bounds = (2.,2.) if family == 'L2' else (1.,3.)
        else:
            h = np.log(ref.gamma)+ref.delta*np.log(central_mu)
            d_bounds = (1.,1.) if family == 'G1' else (1.,2.)
        initial = [np.log(central_mu), b, h, ref.delta]
        bounds = [(-15.,15.),(.01,3.),(-25.,30.),d_bounds]
        starts = [initial, [np.log(central_mu), 1., h, ref.delta]]
        fits = []
        for start in starts:
            result = optimize.minimize(lambda z: -conditional_ll(z, family, t, y)/len(y), start,
                                       method='L-BFGS-B', bounds=bounds,
                                       options={'maxiter': 500, 'maxls': 40, 'ftol': 1e-13,
                                                'gtol': 1e-8, 'eps': 1e-6})
            fits.append({'params': result.x.tolist(), 'loglik': float(-result.fun*len(y)),
                         'success': bool(result.success), 'message': str(result.message),
                         'evaluations': int(result.nfev)})
        best = max((r for r in fits if r['success']),key=lambda r:r['loglik'])
        k = 3 if family in ('L2','G1') else 4
        results.append({'family':family, 'n': len(y), 'k':k, 'best':best, 'runs':fits,
                        'bic':float(-2*best['loglik']+k*np.log(len(y))),
                        'continuous_paper_bic':float(ref.bic(len(y)))})
    output = {'channel':'round to nearest integer, retain integer >= 1',
              'n':len(y), 'results':results}
    (OUT/'rounded_reference.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')
    print(json.dumps(output,indent=2,allow_nan=False))


if __name__ == '__main__':
    main()
