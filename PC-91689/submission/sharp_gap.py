#!/usr/bin/env python3
"""Check the sharp n=3 eigenphase and finite-amplitude entropy ratios."""
import numpy as np
from numpy.polynomial.hermite import hermgauss

nodes, weights = hermgauss(160)
weights /= np.sqrt(np.pi)
h3 = (2 * nodes**3 - 3 * nodes) / np.sqrt(3)
a = np.diag(np.sqrt(np.arange(1, 7)), 1)
q = (a + a.T) / np.sqrt(2)
p = (a - a.T) / (1j * np.sqrt(2))

print('r       gap        min_n<=60  phase      m/eps^2 (eps=.002,.001)')
for r in (0.025, 0.1, 0.4, 0.8, 2.0):
    t = np.tanh(2 * r)
    alpha = np.arccos(t)
    theta = np.arctan(np.tanh(r))
    cubic = 4 * t**3 - 3 * t
    phase = np.pi / 4 if cubic < 0 else 3 * np.pi / 4
    gap = 4 + 6 * t - 2 * abs(cubic)
    numerical_min = min(2 * (1 + t) * n - 2 - 2 * abs(np.cos(n * alpha))
                        for n in range(3, 61))
    scale = np.sqrt(np.cosh(2 * r))
    x = scale * (q * np.cos(theta) + p * np.sin(theta))
    y = scale * (q * np.sin(theta) + p * np.cos(theta))
    ops = (x, y, x @ x, y @ y, (x @ y + y @ x) / 2)
    ratios = []
    for eps in (0.002, 0.001):
        state = np.zeros(7, dtype=complex)
        state[0], state[3] = 1, eps * np.exp(1j * phase)
        state /= np.sqrt(1 + eps**2)
        means = [np.vdot(state, op @ state).real for op in ops]
        vx = means[2] - means[0]**2
        vp = means[3] - means[1]**2
        covariance = means[4] - means[0] * means[1]
        delta = np.sqrt(vx * vp) - abs(covariance)
        correction = np.log(delta + 1 / (4 * delta))
        entropies = 0.0
        for angle in (theta, np.pi / 2 - theta):
            density_ratio = abs(1 + eps * np.exp(1j * (phase - 3 * angle)) * h3)**2 / (1 + eps**2)
            entropies += np.sum(weights * density_ratio * (nodes**2 - np.log(density_ratio))) + np.log(np.pi) / 2
        margin = entropies - np.log(np.pi * np.e) + 2 * np.log(scale) - correction
        ratios.append(margin / eps**2)
    print(f'{r:5.3f}  {gap:9.6f}  {numerical_min:9.6f}  {phase/np.pi:.2f} pi    {ratios[0]:9.6f}  {ratios[1]:9.6f}')
    assert abs(numerical_min - gap) < 1e-11
