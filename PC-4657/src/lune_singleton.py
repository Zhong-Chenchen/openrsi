#!/usr/bin/env python3
"""Exact three-lune formulas, Palm quadrature, and interval-safe bounds."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path

import numpy as np
from mpmath import iv
from scipy.integrate import dblquad

iv.dps = 60


def interval(x):
    return [math.nextafter(float(x.a), -math.inf),
            math.nextafter(float(x.b), math.inf)]


def g(a):
    return math.pi * math.sin(a)**2 / 2 - a + math.sin(a)*math.cos(a)


def shape(a, b):
    return 2*math.sin(a)*math.sin(b)*math.sin(a+b)


def pgf_probs(a, b, z):
    p = np.array([1.0])
    for angle in (a, b, math.pi-a-b):
        empty = math.exp(-z*g(angle)/math.pi)
        p = np.convolve(p, [empty, 1-empty])
    return p


def integrate_shape(f):
    i1 = 3*math.pi/8
    return dblquad(lambda b, a: shape(a, b)*f(a, b)/i1,
                   0, math.pi/2, lambda a: math.pi/2-a, lambda a: math.pi/2,
                   epsabs=5e-10, epsrel=5e-10)[0]


def band_average(zlo, zhi, rate):
    def primitive(z, a):
        return -(z/a + 1/a**2)*iv.exp(-a*z)
    return (primitive(zhi, rate)-primitive(zlo, rate))/(primitive(zhi, iv.mpf(1))-primitive(zlo, iv.mpf(1)))


def main(out):
    pi = iv.pi
    gmax = pi/8+3*iv.sqrt(3)/4
    c = (16*iv.mpf(1)/27)*(iv.mpf(53)/48-(pi/8+2/pi)**2)
    t = gmax/pi
    mode_bound = c*iv.exp(-t)
    whole_bound = c/(1+t)**2
    rows = []
    r0 = 1/iv.sqrt(pi)
    for eps_text in ('0.04', '0.08', '0.12'):
        e = iv.mpf(eps_text)
        zlo, zhi = pi*(r0-e)**2, pi*(r0+e)**2
        rows.append({'epsilon': eps_text,
                     'bound_interval': interval(c*band_average(zlo, zhi, 1+t))})
    # Shape averages are numerical integrations, not interval certificates.
    p_single = integrate_shape(lambda a,b: (1+sum(map(g, (a,b,math.pi-a-b)))/math.pi)**-2)
    fixed_z_one = [integrate_shape(lambda a,b,k=k: pgf_probs(a,b,1.0)[k]) for k in range(4)]
    assert abs(sum(fixed_z_one)-1) < 1e-9
    assert float(c.a) > .02647 and float(mode_bound.a) > .0154
    data = {
        'generated_utc': datetime.now(timezone.utc).isoformat(),
        'arithmetic': 'mpmath.iv outward-rounded 60 digits; independent SciPy angular quadrature',
        'g_formula': '(pi/2)*sin(A)^2-A+sin(A)*cos(A)',
        'G_formula': 'pi*cos(A)*cos(B)*cos(C)+2*sin(A)*sin(B)*sin(C)',
        'G_max_exact': 'pi/8+3*sqrt(3)/4', 'G_max_interval': interval(gmax),
        'C_exact': '(16/27)*(53/48-(pi/8+2/pi)^2)', 'C_interval': interval(c),
        'exact_R_lower_bound': 'C*exp(-rho*R^2*G_max), almost every R>0',
        'rho1_density_mode_bound_interval': interval(mode_bound),
        'unconditional_variance_bound_interval': interval(whole_bound),
        'rho1_radius_bands': rows,
        'unconditional_singleton_fraction_shape_quadrature': p_single,
        'at_rho_pi_R2_1_neighbor_count_probabilities_shape_quadrature': fixed_z_one,
        'notes': 'The singleton fraction and neighbor-count probabilities are floating-point quadrature; variance bounds use interval arithmetic.'}
    text = json.dumps(data, indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(text)
    print(text,end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='results/lune_singleton.json')
    main(parser.parse_args().out)
