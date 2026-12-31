#!/usr/bin/env python3
"""Independent log/mean slope, clustered SE and bootstrap-draw verification."""
import csv
import hashlib
import json
import math
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import linregress
from numpy.polynomial.hermite import hermgauss

SALT = 'PC15986-gdp-state-20261231:'


def independent(method, x, y):
    if method == 'log_ols':
        v = linregress(x, np.log(y))
        return float(v.intercept), float(v.slope)
    yscale = y.mean()
    v = y/yscale
    if method == 'poisson_qmle':
        def profile(b):
            a = np.log(len(x)/np.exp(b*x).sum())
            mu = np.exp(a+b*x)
            return float(np.sum(mu-v*(a+b*x)))
        b = minimize_scalar(profile, method='bounded', bounds=(-1, 3),
                            options={'xatol': 1e-11}).x
        a = math.log(yscale*len(x)/np.exp(b*x).sum())
    else:
        def profile(b):
            a = np.log(np.mean(v*np.exp(-b*x)))
            eta = a+b*x
            return float(np.sum(eta+v*np.exp(-eta)))
        b = minimize_scalar(profile, method='bounded', bounds=(-1, 3),
                            options={'xatol': 1e-11}).x
        a = math.log(yscale*np.mean(v*np.exp(-b*x)))
    return float(a), float(b)


def cluster_se(method, x, y, labels, a, b):
    xx = np.column_stack((np.ones(len(x)), x))
    mu = np.exp(a+b*x)
    if method == 'log_ols':
        residual, weights = np.log(y)-a-b*x, np.ones(len(x))
    elif method == 'gamma_qmle':
        residual, weights = y/mu-1, y/mu
    else:
        residual, weights = y-mu, mu
    bread = np.linalg.inv((xx*weights[:, None]).T@xx)
    state_scores = np.array([np.sum(xx[labels == g]*residual[labels == g, None], axis=0)
                             for g in sorted(set(labels))])
    g = len(state_scores)
    correction = g/(g-1)*(len(x)-1)/(len(x)-2)
    return float(np.sqrt((correction*bread@state_scores.T@state_scores@bread)[1, 1]))


def main():
    rows = list(csv.DictReader(open('.private/inputs/metro_2013.csv', newline='')))
    states = np.array([re.search(r',_?([A-Z]{2})(?:-|$)', r['city']).group(1) for r in rows])
    dev = np.array([int.from_bytes(hashlib.sha256((SALT+s).encode()).digest()[:8], 'big')
                    < 7*(2**64)//10 for s in states])
    x = np.log(np.array([float(r['pop']) for r in rows])/1e6)
    y = np.array([float(r['gdp_musd']) for r in rows])
    original = json.loads(Path('results/gdp_bounds.json').read_text())
    max_slope, max_se = 0., 0.
    results = {}
    for group, use in [('development', dev), ('holdout', ~dev), ('all', np.ones(len(x), bool))]:
        gx, gy, gs = x[use], y[use], states[use]
        assert len(gx) == original['groups'][group]['metros']
        results[group] = {}
        for model in ('log_ols', 'gamma_qmle', 'poisson_qmle'):
            a, b = independent(model, gx, gy)
            se = cluster_se(model, gx, gy, gs, a, b)
            rec = original['groups'][group]['models'][model]
            max_slope = max(max_slope, abs(b-rec['slope']))
            max_se = max(max_se, abs(se-rec['cluster_se_cr1']))
            results[group][model] = {'slope': b, 'state_cluster_se': se}
    assert max_slope < 1e-6 and max_se < 1e-6, (max_slope, max_se)

    # Reconstruct the random stream as used for development-state and development-grid draws.
    rng = np.random.default_rng(1598605)
    for groups in (original['groups']['development']['states'],
                   original['groups']['development']['spatial_500km_blocks']):
        for _ in range(2000):
            rng.integers(0, groups, size=groups)
    groups = np.array(sorted(set(states[~dev])))
    hx, hy, hs = x[~dev], y[~dev], states[~dev]
    saved = list(csv.DictReader(open('results/gdp_bootstrap_holdout_states.csv', newline='')))
    max_boot = 0.
    for i in range(25):
        picked = rng.integers(0, len(groups), size=len(groups))
        indices = np.concatenate([np.flatnonzero(hs == groups[k]) for k in picked])
        for model in ('log_ols', 'gamma_qmle', 'poisson_qmle'):
            b = independent(model, hx[indices], hy[indices])[1]
            max_boot = max(max_boot, abs(b-float(saved[i][model])))
    assert max_boot < 2e-6, max_boot

    max_quantile_error = 0.
    for group in ('development', 'holdout', 'all'):
        for suffix, lookup in [('states', 'bootstrap_by_state'), ('blocks', 'bootstrap_by_500km_block')]:
            path = f'results/gdp_bootstrap_{group}_{suffix}.csv'
            draws = list(csv.DictReader(open(path, newline='')))
            assert len(draws) == 2000
            for model in ('log_ols', 'gamma_qmle', 'poisson_qmle'):
                q = np.quantile([float(r[model]) for r in draws], [.025, .975, .95])
                rec = original['groups'][group][lookup][model]
                exp = np.array(rec['percentile_95']+[rec['one_sided_upper_95']])
                max_quantile_error = max(max_quantile_error, float(np.max(np.abs(q-exp))))
    sensitivity = json.loads(Path('results/gdp_geography_sensitivity.json').read_text())
    for width in (250, 1000):
        draws = list(csv.DictReader(open(f'results/gdp_bootstrap_holdout_blocks_{width}km.csv', newline='')))
        assert len(draws) == 2000
        for model in ('log_ols', 'gamma_qmle', 'poisson_qmle'):
            q = np.quantile([float(r[model]) for r in draws], [.025, .975, .95])
            rec = sensitivity['block_bootstrap'][str(width)]['models'][model]
            exp = np.array(rec['percentile_95']+[rec['one_sided_upper_95']])
            max_quantile_error = max(max_quantile_error, float(np.max(np.abs(q-exp))))
    assert max_quantile_error < 1e-12, max_quantile_error
    max_loo_error = 0.
    for model in ('log_ols', 'gamma_qmle', 'poisson_qmle'):
        values = [independent(model, hx[hs != state], hy[hs != state])[1] for state in groups]
        expected = sensitivity['leave_one_cluster_out']['state']['slope_min_max'][model]
        max_loo_error = max(max_loo_error, abs(min(values)-expected[0]), abs(max(values)-expected[1]))
    assert max_loo_error < 2e-6, max_loo_error

    assert Fraction(1, 1)+Fraction(1, 2*(2+1)) == Fraction(7, 6)
    assert Fraction(1, 1)+Fraction(2, 2*(2+2)) == Fraction(5, 4)
    # Mean-power law and log-mean power law can have distinct exponents.
    nodes, weights = hermgauss(80)
    z, w = np.sqrt(2)*nodes, weights/np.sqrt(np.pi)
    beta, kappa = 7/6, .04
    for q in (0., 1., 2.):
        variance = .2+2*kappa*q
        log_y = beta*q+np.sqrt(variance)*z-variance/2
        assert abs(np.dot(w, np.exp(log_y))-np.exp(beta*q)) < 1e-12
        assert abs(np.dot(w, log_y)-(beta*q-variance/2)) < 1e-12
    # SI length conversion with a reference scale for H != 1.
    h, ell0, G, eps = 1.5, 10., 21., 3.
    alpha = 2/(2+h)
    area_m = (G/(eps*ell0**(1-h)))**alpha
    area_km = ((G/1e6)/((eps*1000)*(ell0/1000)**(1-h)))**alpha
    assert abs(area_km*1e6/area_m-1) < 1e-12
    print(json.dumps({'groups': results, 'max_abs_slope_difference': max_slope,
                      'max_abs_state_cluster_se_difference': max_se,
                      'bootstrap_draws_checked': 25,
                      'max_abs_bootstrap_slope_difference': max_boot,
                      'saved_bootstrap_values_checked': 48000,
                      'max_abs_bootstrap_quantile_difference': max_quantile_error,
                      'leave_one_state_out_refits_checked': 33,
                      'max_abs_leave_one_state_slope_difference': max_loo_error,
                      'planar_exponent_endpoints': ['7/6', '5/4'],
                      'mean_vs_logmean_counterexample_beta': beta,
                      'mean_vs_logmean_counterexample_log_slope': beta-kappa,
                      'length_unit_conversion_relative_error': abs(area_km*1e6/area_m-1)}, indent=2))


if __name__ == '__main__':
    main()
