#!/usr/bin/env python3
"""Numerical sanity check of the explicit smooth reflected initial data.

The energy comparison is an algebraic symmetry, not a Monte Carlo test of
long-time Euler dynamics. The displayed energy is a rough quadrature estimate.
"""
import math
import random


def bump(s):
    return math.exp(-1.0 / (1.0 - s)) if s < 1.0 else 0.0


def simpson(f, n=10000):
    h = 1.0 / n
    return h / 3.0 * (f(0.0) + f(1.0) + 4 * sum(f(i*h) for i in range(1, n, 2)) + 2 * sum(f(i*h) for i in range(2, n, 2)))


def main():
    eps = 0.1
    rho = eps / 4.0
    offset = eps / 3.0
    norm = simpson(bump)
    beta = simpson(lambda s: s*bump(s)) / (2*norm)
    center = math.sqrt(1-beta*rho*rho)
    amplitude = 1/(math.pi*rho*rho*norm)
    print('epsilon =', eps)
    print('profile integral = %.12f' % norm)
    print('beta = %.12f' % beta)
    print('radial center = %.12f' % center)
    print('M0 = 1 by normalization')
    print('M2 = a^2 + beta*rho^2 = %.15f' % (center**2+beta*rho**2))
    print('support radius bound = %.12f < epsilon' % (abs(1-center)+offset+rho))
    print('epsilon^2 * max(w) = %.12f' % (eps**2*amplitude/math.e))
    print('initial medians = %.12f, %.12f' % (offset, -offset))
    print('initial median difference = %.12f' % (2*offset))
    random.seed(91706)
    samples = 400000
    weights = 0.0
    energies = [0.0, 0.0]
    for _ in range(samples):
        s1, theta1, s2, theta2, angle = [random.random() for _ in range(5)]
        r1 = center + rho*math.sqrt(s1)*math.cos(2*math.pi*theta1)
        r2 = center + rho*math.sqrt(s2)*math.cos(2*math.pi*theta2)
        dz = rho*(math.sqrt(s1)*math.sin(2*math.pi*theta1)-math.sqrt(s2)*math.sin(2*math.pi*theta2))
        c = math.cos(math.pi*angle)
        denominator = math.sqrt((r1-r2)**2+dz**2+2*r1*r2*(1-c))
        weight = bump(s1)*bump(s2)
        term = r1*r2*c/denominator
        weights += weight
        energies[0] += weight*term
        # Reflection changes dz to -dz; energy is unchanged sample by sample.
        reflected_denominator = math.sqrt((r1-r2)**2+(-dz)**2+2*r1*r2*(1-c))
        energies[1] += weight*r1*r2*c/reflected_denominator
    # K = pi * E_paper, and E_paper is half the weighted angular mean.
    print('samples =', samples)
    print('rough K estimates = %.9f, %.9f' % tuple(math.pi*value/(2*weights) for value in energies))
    print('matched K exactly by reflection =', energies[0] == energies[1])
    print('No long-time evolution computed; no verdict on PC-91706.')


if __name__ == '__main__':
    main()
