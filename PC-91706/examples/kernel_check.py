#!/usr/bin/env python3
"""Compare the elliptic expression to direct GJZ angular quadrature."""
import math
from scipy.integrate import quad
from scipy.special import ellipkm1, ellipe

for s in (1e-3, 0.01, 0.1, 1.0, 3.0):
    s2 = s * s
    q = s2 / (s2 + 4)
    elliptic = (2 * (1 + s2 / 2) * ellipkm1(q) - (s2 + 4) * ellipe(1-q)) / math.sqrt(s2 + 4)
    direct, error = quad(lambda a: math.cos(a) / math.sqrt(s2 + 4 * math.sin(a/2)**2),
                         0, math.pi, epsabs=1e-12, epsrel=1e-12)
    print(f's={s:g} direct={direct:.12g} elliptic={elliptic:.12g} difference={elliptic-direct:+.3g} quad_error={error:.3g}')
