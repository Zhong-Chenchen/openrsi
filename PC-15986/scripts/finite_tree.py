#!/usr/bin/env python3
"""Exact finite hierarchical series over the held-out population design only."""
import csv
import json
import re
import numpy as np
from gdp_bounds import state_split


def main():
    rows = csv.DictReader(open('.private/inputs/metro_2013.csv', newline=''))
    # Only identifiers and population enter; GDP is deliberately unused.
    n = np.array([float(r['pop']) for r in rows
                  if state_split(re.search(r',_?([A-Z]{2})(?:-|$)', r['city']).group(1)) == 'holdout'])
    x = np.log(n)
    out = {'scope': 'finite network series on held-out population design, without GDP',
           'heldout_metros': len(n), 'population_min_max': [float(n.min()), float(n.max())], 'cases': {}}
    for hdim in (1., 2.):
        delta = hdim/(2*(2+hdim))
        for branch in (2., 4., 10.):
            q = (branch*n)**(-delta)
            values = (1+delta)*x - np.log1p(-q)
            slope = np.dot(x-x.mean(), values-values.mean())/np.dot(x-x.mean(), x-x.mean())
            local = 1+delta-delta*q/(1-q)
            out['cases'][f'H{int(hdim)}_b{int(branch)}'] = {
                'asymptotic_beta': 1+delta,
                'finite_curve_ols_slope_on_observed_population_design': float(slope),
                'local_slope_min_max': [float(local.min()), float(local.max())]}
            ratio = branch**(-delta)
            for depth in range(1, 20):
                direct = sum(ratio**i for i in range(depth+1))
                closed = (1-ratio**(depth+1))/(1-ratio)
                assert abs(direct-closed) < 1e-12
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
