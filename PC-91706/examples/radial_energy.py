#!/usr/bin/env python3
"""Reproduce radial log energies and GJZ initial-energy quadratures."""
import argparse
import math
import sys

import numpy as np
import scipy
from scipy.integrate import quad, cumulative_trapezoid
from scipy.optimize import brentq
from scipy.special import ellipkm1, ellipe
from scipy.stats import qmc


def bump(t, j):
    t = np.asarray(t)
    result = np.zeros_like(t, dtype=float)
    mask = t < 1
    result[mask] = np.exp(-j / (1 - t[mask]))
    return result


def shape(j, grid_size):
    norm = quad(lambda t: float(bump(t, j)), 0, 1, epsabs=1e-13)[0]
    def cdf(t):
        return quad(lambda s: float(bump(s, j)), 0, t, epsabs=1e-12)[0] / norm
    h = quad(lambda t: -float(bump(t, j)) * cdf(t) * math.log(t) / norm,
             0, 1, epsabs=2e-11)[0]
    grid = np.linspace(0, 1, grid_size)
    cumulative = cumulative_trapezoid(bump(grid, j), grid, initial=0)
    cumulative /= cumulative[-1]
    # np.interp requires increasing abscissas; remove rounded-off tail plateaus.
    keep = np.r_[True, np.diff(cumulative) > 0]
    return norm, h, grid[keep], cumulative[keep]


def points(j, m, seed, inverse):
    grid, cumulative = inverse
    x = qmc.Sobol(4, scramble=True, seed=seed).random_base2(m)
    t1 = np.interp(x[:, 0], cumulative, grid)
    t2 = np.interp(x[:, 2], cumulative, grid)
    angle1 = 2 * np.pi * x[:, 1]
    angle2 = 2 * np.pi * x[:, 3]
    return (np.sqrt(t1) * np.cos(angle1), np.sqrt(t1) * np.sin(angle1),
            np.sqrt(t2) * np.cos(angle2), np.sqrt(t2) * np.sin(angle2))


def energy(eps, b, sample):
    x1, y1, x2, y2 = sample
    r1 = np.sqrt(1 + 2 * eps * b * x1)
    r2 = np.sqrt(1 + 2 * eps * b * x2)
    p = np.sqrt(r1 * r2)
    dr = 2 * eps * b * (x1 - x2) / (r1 + r2)
    dz = eps * b * (y1 - y2)
    s2 = (dr * dr + dz * dz) / (p * p)
    q = s2 / (s2 + 4)
    # F = integral_0^pi cos(alpha)/sqrt(s^2+2(1-cos(alpha))) d alpha.
    f = (2 * (1 + s2 / 2) * ellipkm1(q) - (s2 + 4) * ellipe(1-q)) / np.sqrt(s2 + 4)
    return np.mean(p * f)  # 2*pi*E


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--power', type=int, default=17)
    parser.add_argument('--replicates', type=int, default=8)
    parser.add_argument('--grid', type=int, default=65537)
    parser.add_argument('--seed', type=int, default=91706)
    args = parser.parse_args()
    print('Python', sys.version.split()[0], 'NumPy', np.__version__, 'SciPy', scipy.__version__)
    print('Sobol power', args.power, 'replicates', args.replicates, 'inverse-CDF grid', args.grid, 'seed', args.seed)
    print('Randomized QMC uncertainty is replicate standard error, not a rigorous bound.')
    shapes = {j: shape(j, args.grid) for j in (1, 2)}
    h0 = max(shapes[j][1] for j in shapes) + math.log(8)
    c = math.log(8) - 2
    print(f'c={c:.12f} H0={h0:.12f} threshold=max(H_j)+log(4)={max(shapes[j][1] for j in shapes)+math.log(4):.12f}')
    for j in (1, 2):
        norm, h, grid, cumulative = shapes[j]
        b0 = math.exp(h - h0)
        print(f'j={j} integral_bump={norm:.12f} H={h:.12f} b0={b0:.12f} bracket=[{b0/2:.12f}, {2*b0:.12f}]')
        samples = [points(j, args.power, args.seed + k, (grid, cumulative)) for k in range(args.replicates)]
        for eps in (0.2, 0.05, 0.01):
            target = -math.log(eps) + c + h0
            print(f'  epsilon={eps:g} target_2piE={target:.12f}')
            for factor in (0.5, 1.0, 2.0):
                b = b0 * factor
                vals = np.array([energy(eps, b, sample) for sample in samples])
                mean = vals.mean()
                se = vals.std(ddof=1) / math.sqrt(args.replicates)
                pred = -math.log(eps) + c + h - math.log(b)
                print(f'    factor={factor:g} b={b:.12f} E2pi={mean:.9f} SE={se:.3g} asymptotic={pred:.9f} error={mean-pred:+.6g} residual_to_target={mean-target:+.6g}')
            def mean_residual(b):
                return np.mean([energy(eps, b, sample) for sample in samples]) - target
            root = brentq(mean_residual, b0/2, 2*b0, xtol=1e-11)
            print(f'    estimated_root_b={root:.12f} relative_to_b0={root/b0:.9f}')


if __name__ == '__main__':
    main()
