#!/usr/bin/env python3
"""Interval certificate for the planar TV and fixed-radius bounds.

The input singleton-event gap is certified independently by the retained
midpoint/interval-derivative code.  Rectangles below bound the additional
positive tail in the exact Gamma integral; see submission/solution.md.
"""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from mpmath import iv

iv.dps = 50


def outward(v):
    return [math.nextafter(float(v.a), -math.inf),
            math.nextafter(float(v.b), math.inf)]


def lower_tail(n):
    pi = iv.pi
    b = 1 + pi / (6 * iv.sqrt(3))
    total = iv.mpf(0)
    for i in range(n):
        s = iv.mpf([i / n, (i + 1) / n])
        t = (pi / 2) * s
        for j in range(n):
            w = iv.mpf([j / n, (j + 1) / n])
            x = iv.sin(t) * (iv.cos(t * w) + iv.cos(t))
            # Interval overestimation may include zero at a boundary.  The
            # exact integrand is nonnegative, so zero is a valid lower bound.
            if x.a <= 0:
                continue
            f = iv.exp(-b - pi / x) * (1 + 2*x/(pi + b*x)) / (1+b*x/pi)**2
            integrand = (2*pi/3) * s * x * f
            total += integrand.a / (n*n)
    return total


def main(n, gap_path, out):
    if n < 2 or n & (n - 1):
        raise ValueError('grid must be a power of two (exact binary endpoints)')
    pi = iv.pi
    mu = pi/8 + 2/pi
    C = pi*pi/6 - 2 + 2*iv.ln(2) - 2*iv.ln(2)**2
    b = 1 + pi/(6*iv.sqrt(3))
    rate = b*(iv.mpf(53)/48 + 1 - 2*mu)/(pi*C)
    mode = C*iv.exp(-rate)
    gap = json.loads(Path(gap_path).read_text())
    gaplo = iv.mpf(str(gap['interval'][0]))
    correction = lower_tail(n)
    tv_lower = gaplo + correction
    assert tv_lower.a > iv.mpf('0.295').a
    assert mode.a > iv.mpf('0.05376954').a
    widths = ['0.04', '0.08', '0.12']
    r0 = 1/iv.sqrt(pi)
    def integral_tail(z,c):
        return (1+c*z)*iv.exp(-c*z)/(c*c)
    bands=[]
    for width in widths:
        r = iv.mpf(width)
        zm,zp = pi*(r0-r)**2,pi*(r0+r)**2
        band = C*(integral_tail(zm,1+rate)-integral_tail(zp,1+rate)) / (integral_tail(zm,1)-integral_tail(zp,1))
        bands.append({'half_width':width,'interval':outward(band)})
    answer = {
        'generated_utc':datetime.now(timezone.utc).isoformat(),
        'method':'50-digit outward-rounded rectangle lower sum; binary-exact grid endpoints',
        'grid_per_axis':n, 'gap_input':gap_path, 'gap_interval':gap['interval'],
        'additional_tail_lower_interval':outward(correction),
        'combined_tv_lower_interval':outward(tv_lower),
        'certified_tv_claim':'>0.295',
        'shape_log_variance_interval':outward(C),
        'jensen_rate_interval':outward(rate), 'fixed_Z_1_bound_interval':outward(mode),
        'rho_1_radius_bands':bands,
        'scope':'unconditional scalar basin-volume TV and complete marked-law TV, equal by size bias',
        'boundary_rule':'zero lower bound on boxes whose X interval contains zero',
        'note':'interval encloses a rigorous lower-sum expression, not the true TV itself'
    }
    text=json.dumps(answer,indent=2)+'\n'
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text)
    print(text,end='')


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--grid',type=int,default=128)
    p.add_argument('--gap',default='results/check_marked_tv_taylor.json')
    p.add_argument('--out',default='results/check_log_area_certificate.json')
    a=p.parse_args()
    main(a.grid,a.gap,a.out)
