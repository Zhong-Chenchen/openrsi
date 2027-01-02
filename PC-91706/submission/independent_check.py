#!/usr/bin/env python3
"""Independent midpoint checks of moments and the full angular energy kernel."""
import math


def bump(s):
    if s >= 1:
        return 0.0
    return math.exp(-1 / (1 - s))


def main():
    # Midpoint integration directly over a square in rescaled Cartesian coordinates.
    n = 600
    h = 2.0 / n
    mass = 0.0
    horizontal_second = 0.0
    for i in range(n):
        x = -1 + (i + 0.5)*h
        for j in range(n):
            y = -1 + (j + 0.5)*h
            value = bump(x*x+y*y)
            mass += value*h*h
            horizontal_second += x*x*value*h*h
    i0 = 0.148495506776
    beta = 0.130655601710
    print('independent midpoint grid = %d x %d' % (n, n))
    print('disk integral / (pi I0) = %.12f' % (mass/(math.pi*i0)))
    print('beta from disk integral = %.12f' % (horizontal_second/mass))
    assert abs(mass/(math.pi*i0)-1) < 1e-7
    assert abs(horizontal_second/mass-beta) < 1e-7
    for eps in (0.01, 0.1, 0.5):
        rho = eps/4
        offset = eps/3
        a = math.sqrt(1-beta*rho*rho)
        computed_m2 = a*a + rho*rho*horizontal_second/mass
        support_bound = abs(1-a)+offset+rho
        print('epsilon %.2f: numerical M2 %.12f, support bound %.12f' % (eps, computed_m2, support_bound))
        assert abs(computed_m2-1) < 1e-8 and support_bound < eps

    # Independent equality of (1.4)'s dimensionless kernel and the physical
    # distance kernel used by check.py, at generic separated points.
    r, rp, z, zp = 0.97, 1.02, 0.03, -0.01
    distance_sq = (r-rp)**2 + (z-zp)**2
    s = distance_sq/(r*rp)
    angular_n = 20000
    dimensionless = 0.0
    physical = 0.0
    for i in range(angular_n):
        angle = math.pi*(i+0.5)/angular_n
        cosine = math.cos(angle)
        dimensionless += math.sqrt(r*rp)*cosine/math.sqrt(s+2-2*cosine)
        physical += r*rp*cosine/math.sqrt(distance_sq+2*r*rp*(1-cosine))
    print('kernel prefactor residual = %.3e' % abs(dimensionless-physical))
    assert abs(dimensionless-physical) < 1e-8
    print('PASS: independent moment and kernel checks')


if __name__ == '__main__':
    main()
