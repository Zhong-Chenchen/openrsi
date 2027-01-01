#!/usr/bin/env python3
"""Outward-rounded evaluation of the analytic isolated-basin bound.

The proof and the elementary integrals are in submission/solution.md.  This
script checks the displayed decimal inequalities, not the geometric theorem.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path

from mpmath import iv

iv.dps = 60


def bounds(x):
    """Return floating endpoints rounded outwards once more for JSON."""
    return [math.nextafter(float(x.a), -math.inf),
            math.nextafter(float(x.b), math.inf)]


def lower(x):
    return float(x.a)


def band_average(zlo, zhi):
    # E[exp(-Z) | zlo <= Z <= zhi], Z ~ Gamma(2,1).
    def primitive(z, a):
        return -(z / a + 1 / a**2) * iv.exp(-a * z)
    return (primitive(zhi, iv.mpf(2)) - primitive(zlo, iv.mpf(2))) / (
        primitive(zhi, iv.mpf(1)) - primitive(zlo, iv.mpf(1)))


def main(out):
    pi = iv.pi
    one = iv.mpf(1)
    i1 = 3 * pi / 8
    i2 = 3 * pi**2 / 64 + 3 * one / 4
    i3 = 53 * pi / 128
    mean_x = i2 / i1
    var_x = i3 / i1 - mean_x**2
    c = 16 * var_x / 27
    assert lower(c) > 0.02647
    density_mode = c * iv.exp(-one)
    radius_mode = c * iv.exp(-iv.mpf('1.5'))
    assert lower(density_mode) > 0.00973
    rows = []
    # rho=1; the mode is of density proportional to R^2, not of R.
    r_star = 1 / iv.sqrt(pi)
    for eps_text, claim in [('0.04', '0.00972'),
                            ('0.08', '0.00967'),
                            ('0.12', '0.00958')]:
        eps = iv.mpf(eps_text)
        zlo, zhi = pi * (r_star - eps)**2, pi * (r_star + eps)**2
        avg = band_average(zlo, zhi)
        value = c * avg
        assert lower(value) > float(claim)
        rows.append({'epsilon': eps_text, 'E_exp_minus_Z': bounds(avg),
                     'variance_bound': bounds(value),
                     'rounded_down_claim': claim})
    data = {
        'generated_utc': datetime.now(timezone.utc).isoformat(),
        'arithmetic': 'mpmath.iv outward-rounded, 60 decimal digits',
        'shape_integrals': {'I1': '3*pi/8', 'I2': '3*pi^2/64+3/4',
                            'I3': '53*pi/128'},
        'mean_area_unit': bounds(mean_x), 'variance_area_unit': bounds(var_x),
        'X_max_squared': '27/16',
        'C_exact': '(16/27)*(53/48-(pi/8+2/pi)^2)',
        'C_interval': bounds(c), 'C_claim': '>0.02647',
        'exact_radius_bound': 'C*exp(-rho*pi*R^2), for almost every R>0',
        'rho_1_density_mode_r': bounds(r_star),
        'rho_1_density_mode_bound': bounds(density_mode),
        'rho_1_radius_mode_bound': bounds(radius_mode),
        'unconditional_bound': bounds(c / 4),
        'rho_1_radius_bands': rows,
        'qualification': 'state-intensity Palm law of stable Delaunay triangles; not volume-weighted',
    }
    text = json.dumps(data, indent=2) + chr(10)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(text)
    print(text, end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='results/shape_isolation.json')
    main(parser.parse_args().out)
