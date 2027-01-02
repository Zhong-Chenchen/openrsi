#!/usr/bin/env python3
"""Deterministic angular quadrature checks for the thin-ring virial identities."""
import math


def simpson(f, left, right, tolerance=1e-11):
    def panel(a, b, fa, fm, fb):
        return (b - a) * (fa + 4 * fm + fb) / 6

    def refine(a, b, fa, fm, fb, whole, tol, depth):
        m = (a + b) / 2
        lmid, rmid = (a + m) / 2, (m + b) / 2
        fl, fr = f(lmid), f(rmid)
        first = panel(a, m, fa, fl, fm)
        second = panel(m, b, fm, fr, fb)
        diff = first + second - whole
        if depth == 0 or abs(diff) <= 15 * tol:
            return first + second + diff / 15
        return (refine(a, m, fa, fl, fm, first, tol / 2, depth - 1)
                + refine(m, b, fm, fr, fb, second, tol / 2, depth - 1))

    middle = (left + right) / 2
    fa, fm, fb = f(left), f(middle), f(right)
    return refine(left, right, fa, fm, fb, panel(left, right, fa, fm, fb), tolerance, 30)


def kernels(s):
    def denominator(a):
        return s * s + 4 * math.sin(a / 2) ** 2
    F = simpson(lambda a: math.cos(a) / math.sqrt(denominator(a)), 0, math.pi)
    F1 = simpson(lambda a: math.cos(a) / denominator(a) ** 1.5, 0, math.pi)
    F2 = simpson(lambda a: 2 * math.sin(a / 2) ** 2 / denominator(a) ** 1.5, 0, math.pi)
    return F, F1, F2


print('Angular integral asymptotics, F~log(1/s)+log(8)-2')
for s in (0.1, 0.03, 0.01):
    F, F1, F2 = kernels(s)
    print(f's={s:.2g}  2F2-F={2*F2-F:.9f}  s²F1={s*s*F1:.9f}')

print('\nPointwise virial residual, deliberately asymmetric pair')
print('delta     residual       residual/(delta*(1+abs(log(delta))))')
for delta in (0.1, 0.03, 0.01, 0.003):
    r, rp = 1 + 0.7 * delta, 1 - 0.5 * delta
    z, zp = 0.8 * delta, -0.6 * delta
    R, B = 1 + 0.1 * delta, 0.2 * delta
    dr, dz = r - rp, z - zp
    p = r * rp
    d2 = dr * dr + dz * dz
    F, F1, F2 = kernels(math.sqrt(d2 / p))
    energy = math.sqrt(p) * F / (2 * math.pi)
    bary = (dr * dr * F1 / (p * math.sqrt(p))
            + math.sqrt(p) * (1 / r**2 + 1 / rp**2) * F2) / (4 * math.pi)
    cross = (F1 / math.sqrt(p) * (((z-B)/r-(zp-B)/rp)*dz - R*dr*dr/p)
             + math.sqrt(p) * ((r-R)/r**2 + (rp-R)/rp**2) * F2) / (4 * math.pi)
    residual = bary + cross / 2 - energy / 2 - 3 / (8 * math.pi)
    print(f'{delta:<9g} {residual:+.9e} {residual/(delta*(1+abs(math.log(delta)))):+.9e}')

print('\nUniform unit disk: mean pair log distance = -1/4')
print('E=(2*pi)^-1*(log(8/eps)-7/4)+o(1)')
print('virial speed=(4*pi)^-1*(log(8/eps)-1/4)+o(1)')
