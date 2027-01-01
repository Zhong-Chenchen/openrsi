#!/usr/bin/env python3
"""Independent direct angle integration and seeded isolation-event audit.

No code from shape_isolation.py is imported.  Numerical quadrature and the
random simulation corroborate, but are not substitutes for, the proof.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import dblquad, quad


def x_unit(a, b):
    return 2 * math.sin(a) * math.sin(b) * math.sin(a + b)


def integrate(fn):
    # Acute region: 0<a,b<pi/2, a+b>pi/2. Deliberately uses direct
    # two-dimensional angle integration, unlike the analytic (t,v) reduction.
    return dblquad(lambda b, a: fn(x_unit(a, b)), 0, math.pi / 2,
                   lambda a: math.pi / 2 - a, lambda a: math.pi / 2,
                   epsabs=1e-10, epsrel=1e-10)[0]


def main(out, seed, proposals):
    i1, i2, i3 = (integrate(lambda x, k=k: x**k) for k in (1, 2, 3))
    assert abs(i1 - 3 * math.pi / 8) < 1e-10
    assert abs(i2 - (3 * math.pi**2 / 64 + .75)) < 1e-10
    assert abs(i3 - 53 * math.pi / 128) < 1e-10
    log_mean = integrate(lambda x: x * math.log(x) if x > 0 else 0) / i1
    log2_mean = integrate(lambda x: x * math.log(x)**2 if x > 0 else 0) / i1
    log_var = log2_mean - log_mean**2
    c_quad = (i3 / i1 - (i2 / i1)**2) / (27 / 16)
    assert .02647 < c_quad < .02648
    r0 = 1 / math.sqrt(math.pi)
    bands = []
    for eps in (.04, .08, .12):
        lo, hi = math.pi * (r0 - eps)**2, math.pi * (r0 + eps)**2
        n = quad(lambda z: z * math.exp(-2*z), lo, hi, epsabs=1e-13)[0]
        d = quad(lambda z: z * math.exp(-z), lo, hi, epsabs=1e-13)[0]
        bands.append({'epsilon': eps, 'quadrature_bound': c_quad*n/d})
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, math.pi / 2, proposals)
    b = rng.uniform(0, math.pi / 2, proposals)
    x = 2*np.sin(a)*np.sin(b)*np.sin(a+b)
    accepted = (a+b > math.pi/2) & (rng.random(proposals) < x/(3*math.sqrt(3)/4))
    logx = np.log(x[accepted])
    # At rho*pi*R^2=1 the annulus has Poisson mean 1, independent of angles.
    isolated = rng.poisson(1., size=logx.size) == 0
    observed_p = float(np.mean(isolated))
    observed_var = float(np.var(logx[isolated]))
    assert abs(observed_p-math.exp(-1)) < .01
    assert abs(observed_var-log_var) < .01
    data = {'generated_utc': datetime.now(timezone.utc).isoformat(),
            'method': 'independent direct scipy double quadrature in acute triangle angles and seeded rejection sample',
            'seed': seed, 'uniform_square_proposals': proposals,
            'accepted_shapes': int(logx.size), 'isolated_shapes': int(isolated.sum()),
            'I1_I2_I3_direct': [i1, i2, i3], 'C_direct': c_quad,
            'log_shape_variance_quadrature': log_var,
            'isolation_probability_mc': observed_p,
            'log_shape_variance_isolated_mc': observed_var,
            'rho1_bands': bands,
            'qualification': 'Monte Carlo and numerical quadrature are cross-checks, not the rigorous inequality'}
    text = json.dumps(data, indent=2) + chr(10)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(text)
    print(text, end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='results/shape_isolation_independent.json')
    parser.add_argument('--seed', type=int, default=46570101)
    parser.add_argument('--proposals', type=int, default=300000)
    args = parser.parse_args()
    main(args.out, args.seed, args.proposals)
