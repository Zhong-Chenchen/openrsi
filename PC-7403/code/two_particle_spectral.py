#!/usr/bin/env python3
"""Two independent deterministic discretizations of the two-particle Euler invariant law."""
import csv
import math
from pathlib import Path
import statistics

import numpy as np
from scipy.linalg import solve
from scipy.special import iv, jv

ROOT = Path(__file__).resolve().parents[1]
G = 1.4
HS = (.05, .025, .0125, .00625, .0025)


def fourier(h, K):
    # m_k = exp(-2*k^2*h) * sum_j J_(j-k)(-2*k*g*h) m_j.
    ks = np.r_[np.arange(-K, 0), np.arange(1, K+1)]
    rows, cols = ks[:, None], ks[None, :]
    decay = np.exp(-2*h*rows**2)
    transition = decay*jv(cols-rows, -2*rows*G*h)
    rhs = (decay*jv(-rows, -2*rows*G*h))[:, 0]
    moments = solve(np.eye(len(ks))-transition, rhs)
    return float(moments[np.flatnonzero(ks == 1)[0]])


def quadrature(h, M):
    # Independently discretize the wrapped-normal transition density in position.
    x = 2*np.pi*np.arange(M)/M
    phase = x[None, :] - (x-2*G*h*np.sin(x))[:, None]
    P = np.ones((M, M))
    nterms = math.ceil(math.sqrt(38/(2*h)))
    for k in range(1, nterms+1):
        P += 2*np.exp(-2*k*k*h)*np.cos(k*phase)
    P /= M
    matrix = np.eye(M)-P.T
    matrix[-1, :] = 1.
    rhs = np.zeros(M)
    rhs[-1] = 1.
    mass = solve(matrix, rhs)
    if abs(mass.sum()-1) > 1e-12 or mass.min() < -1e-12:
        raise AssertionError('invalid quadrature stationary measure')
    return float(mass @ np.cos(x))


with (ROOT/'results/two_particle_replicates.csv').open() as f:
    old = list(csv.DictReader(f))
with (ROOT/'results/two_particle_spectral.csv').open('w', newline='') as f:
    fields = ['h', 'fourier_K64', 'fourier_K128', 'quadrature_M256', 'continuous',
              'old_mc_mean', 'old_mc_se', 'mc_z_vs_discrete']
    writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    continuous = float(iv(1, G)/iv(0, G))
    print(f'continuous exact I1/I0={continuous:.12f}')
    for h in HS:
        f64, f128, q256 = fourier(h, 64), fourier(h, 128), quadrature(h, 256)
        mismatch = max(abs(f64-f128), abs(f128-q256))
        if mismatch > 2e-10:
            raise AssertionError(f'spectral versus quadrature mismatch h={h}: {mismatch}')
        data = [float(r['mean_cos_delta']) for r in old if float(r['dt']) == h]
        if data:
            mean = statistics.mean(data)
            se = statistics.stdev(data)/math.sqrt(len(data))
            z = (mean-f128)/se
            if abs(z) > 4:
                raise AssertionError(f'baseline Monte Carlo deviates by {z} standard errors')
        else:
            mean = se = z = None
        writer.writerow(dict(h=h, fourier_K64=f64, fourier_K128=f128, quadrature_M256=q256,
                             continuous=continuous, old_mc_mean=mean, old_mc_se=se,
                             mc_z_vs_discrete=z))
        print(f'h={h:g} Euler={f128:.12f} bias={f128-continuous:+.12f} '
              f'cross_error={mismatch:.3g} old_MC_z={z if z is not None else "NA"}')
print('PASS Fourier truncation and independent wrapped-normal quadrature')
