#!/usr/bin/env python3
"""State-held-out conditional test of the planar-path SST exponent interval."""
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy.optimize import brentq
from scipy.special import logsumexp
from scipy.stats import t

SEED = 1598605
B = 2000
LOW, HIGH = 7/6, 5/4
SALT = 'PC15986-gdp-state-20261231:'
METHODS = ('log_ols', 'gamma_qmle', 'poisson_qmle')


def state_split(state):
    h = int.from_bytes(hashlib.sha256((SALT+state).encode()).digest()[:8], 'big')
    return 'development' if h < 7*(2**64)//10 else 'holdout'


def coeff(method, x, y, w):
    if method == 'log_ols':
        z = np.log(y)
        mx, my = np.average(x, weights=w), np.average(z, weights=w)
        b = np.sum(w*(x-mx)*(z-my)) / np.sum(w*(x-mx)**2)
        return float(my-b*mx), float(b)
    if method == 'poisson_qmle':
        target = np.sum(w*y*x)/np.sum(w*y)
        def score(b):
            wt = w*np.exp(b*x - np.max(b*x))
            return np.sum(wt*x)/np.sum(wt)-target
        b = brentq(score, -5, 5)
        active = w > 0
        a = np.log(np.sum(w*y))-logsumexp(b*x[active], b=w[active])
        return float(a), float(b)
    if method == 'gamma_qmle':
        target = np.average(x, weights=w)
        def score(b):
            wt = w*y*np.exp(-b*x - np.max(-b*x))
            return np.sum(wt*x)/np.sum(wt)-target
        b = brentq(score, -5, 5)
        a = np.log(np.sum(w*y*np.exp(-b*x))/np.sum(w))
        return float(a), float(b)
    raise ValueError(method)


def cluster_inference(method, x, y, labels):
    a, b = coeff(method, x, y, np.ones(len(x)))
    X = np.column_stack((np.ones(len(x)), x))
    mu = np.exp(a+b*x)
    if method == 'log_ols':
        score_factor = np.log(y)-(a+b*x)
        bread = X.T @ X
    elif method == 'poisson_qmle':
        score_factor = y-mu
        bread = X.T @ (mu[:, None]*X)
    else:
        score_factor = y/mu-1
        bread = X.T @ ((y/mu)[:, None]*X)
    unique, inv = np.unique(labels, return_inverse=True)
    sums = np.zeros((len(unique), 2))
    np.add.at(sums, inv, X*score_factor[:, None])
    inverse = np.linalg.inv(bread)
    correction = len(unique)/(len(unique)-1)*(len(x)-1)/(len(x)-2)
    cov = correction*inverse@(sums.T@sums)@inverse.T
    se = math.sqrt(cov[1, 1])
    critical = t.ppf(.975, len(unique)-1)
    return {'intercept_at_1m_population': a, 'slope': b, 'clusters': len(unique),
            'cluster_se_cr1': se, 'cluster_t_95': [float(b-critical*se), float(b+critical*se)],
            'one_sided_cluster_t_p_below_7_over_6': float(t.cdf((b-LOW)/se, len(unique)-1)),
            'one_sided_cluster_t_p_above_5_over_4': float(t.sf((b-HIGH)/se, len(unique)-1))}


def boot(x, y, labels, rng, path):
    unique, inv = np.unique(labels, return_inverse=True)
    g = len(unique)
    curves = {m: [] for m in METHODS}
    failures = 0
    for _ in range(B):
        selected = rng.integers(0, g, size=g)
        weights = np.bincount(selected, minlength=g)[inv].astype(float)
        try:
            values = [coeff(m, x, y, weights)[1] for m in METHODS]
        except (ValueError, ZeroDivisionError, FloatingPointError):
            failures += 1
            continue
        for m, value in zip(METHODS, values):
            curves[m].append(value)
    assert failures == 0, failures
    with open(path, 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['replicate'] + list(METHODS))
        wr.writerows((i, *row) for i, row in enumerate(zip(*(curves[m] for m in METHODS))))
    return {m: {'percentile_95': np.quantile(curves[m], [.025, .975]).tolist(),
                'one_sided_upper_95': float(np.quantile(curves[m], .95)),
                'replicates': len(curves[m])} for m in METHODS}


def main():
    with open('.private/inputs/metro_2013.csv', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 381
    states = np.array([re.search(r',_?([A-Z]{2})(?:-|$)', r['city']).group(1) for r in rows])
    splits = np.array([state_split(s) for s in states])
    n = np.array([float(r['pop']) for r in rows])
    y = np.array([float(r['gdp_musd']) for r in rows])
    assert np.all(n > 0) and np.all(y > 0)
    x = np.log(n/1e6)
    lon = np.array([float(r['lon']) for r in rows])
    lat = np.array([float(r['lat']) for r in rows])
    px, py = Transformer.from_crs(4326, 2163, always_xy=True).transform(lon, lat)
    cells = np.array([f'{math.floor(a/500000)}:{math.floor(b/500000)}' for a, b in zip(px, py)])
    with open('results/gdp_state_split.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['first_listed_state', 'split', 'number_of_metros'])
        for state, count in sorted(Counter(states).items()):
            w.writerow([state, state_split(state), count])
    rng = np.random.default_rng(SEED)
    out = {'scope': 'conditional scaling comparison, 2013 MSA GDP', 'observations': len(rows),
           'seed': SEED, 'bootstrap_replicates': B, 'split_salt': SALT,
           'bound': [LOW, HIGH], 'groups': {}}
    for group in ('development', 'holdout', 'all'):
        take = np.ones(len(rows), dtype=bool) if group == 'all' else splits == group
        xx, yy, ss, cc = x[take], y[take], states[take], cells[take]
        item = {'metros': int(take.sum()), 'states': len(set(ss)), 'spatial_500km_blocks': len(set(cc)),
                'models': {m: cluster_inference(m, xx, yy, ss) for m in METHODS}}
        item['bootstrap_by_state'] = boot(xx, yy, ss, rng, f'results/gdp_bootstrap_{group}_states.csv')
        item['bootstrap_by_500km_block'] = boot(xx, yy, cc, rng, f'results/gdp_bootstrap_{group}_blocks.csv')
        out['groups'][group] = item
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
