#!/usr/bin/env python3
"""Reproduce the Gaussian-vacuum second-variation spectrum in a Fock cutoff."""
import numpy as np
from numpy.polynomial.hermite import hermgauss

N = 16
nodes, weights = hermgauss(100)
weights = weights / np.sqrt(np.pi)
h = np.empty((len(nodes), N + 1))
h[:, 0] = 1
h[:, 1] = np.sqrt(2) * nodes
for n in range(1, N):
    h[:, n + 1] = np.sqrt(2 / (n + 1)) * nodes * h[:, n] - np.sqrt(n / (n + 1)) * h[:, n - 1]

# Multiplication is performed in a larger space before restriction, so the
# upper Fock boundary does not alter second moments.
a = np.diag(np.sqrt(np.arange(1, N + 3)), 1)
q = (a + a.T) / np.sqrt(2)
p = (a - a.T) / (1j * np.sqrt(2))
dim = N + 1
basis = np.zeros((dim, 2 * N), dtype=complex)
for n in range(1, dim):
    basis[n, n - 1] = 1
    basis[n, N + n - 1] = 1j
vac = np.zeros(dim, dtype=complex)
vac[0] = 1

def correction(state, ops):
    X, P, X2, P2, XP = ops
    def mean(op):
        return np.real(np.vdot(state, op @ state))
    vx = mean(X2) - mean(X) ** 2
    vp = mean(P2) - mean(P) ** 2
    cov = mean(XP) - mean(X) * mean(P)
    delta = np.sqrt(vx * vp) - abs(cov)
    return np.log(delta + 1 / (4 * delta))

def matrix(r, eps):
    theta = np.arctan(np.tanh(r))
    scale = np.sqrt(np.cosh(2 * r))
    x = scale * (q * np.cos(theta) + p * np.sin(theta))
    y = scale * (q * np.sin(theta) + p * np.cos(theta))
    ops = tuple(z[:dim, :dim] for z in (x, y, x @ x, y @ y, (x @ y + y @ x) / 2))
    angles = (theta, np.pi / 2 - theta)
    modes = np.arange(1, dim)
    entropy = np.zeros((2 * N, 2 * N))
    for angle in angles:
        quadrature = q * np.cos(angle) + p * np.sin(angle)
        second_moment = (quadrature @ quadrature)[:dim, :dim] - np.eye(dim) / 2
        entropy += np.real(basis.conj().T @ second_moment @ basis)
        z = h[:, 1:] * np.exp(-1j * modes * angle)
        real_basis = np.concatenate((z.real, -z.imag), axis=1)
        entropy -= 2 * (real_basis.T * weights) @ real_basis
    def c(v):
        state = (vac + eps * (basis @ v)) / np.sqrt(1 + eps**2 * np.dot(v, v))
        return correction(state, ops)
    zero = np.zeros(2 * N)
    base = c(zero)
    unit = np.eye(2 * N)
    diagonal = np.array([(c(e) + c(-e) - 2 * base) / (2 * eps**2) for e in unit])
    cm = np.diag(diagonal)
    for j in range(2 * N):
        for k in range(j):
            e = unit[j] + unit[k]
            mixed = (c(e) + c(-e) - 2 * base) / (2 * eps**2)
            cm[j, k] = cm[k, j] = (mixed - diagonal[j] - diagonal[k]) / 2
    return entropy - cm

print('Fock cutoff 16; eigenvalues of m/(1-F_vac), with F_vac=1/(1+eps^2)')
print('r       delta          four near-zero eigenvalues                    first positive   analytic       max diff eps')
for r in np.linspace(0.05, 2.0, 8):
    coarse = np.linalg.eigvalsh(matrix(r, 1e-4))
    fine = np.linalg.eigvalsh(matrix(r, 5e-5))
    t = np.tanh(2 * r)
    alpha = np.arccos(t)
    predicted = sorted([2 * (1 + t) * n - 2 + sign * 2 * np.cos(n * alpha)
                        for n in range(3, N + 1) for sign in (-1, 1)])
    error = np.max(np.abs(fine[4:] - predicted))
    print(f'{r:5.3f}  {np.exp(-2*r)/2:.9f}  {np.array2string(fine[:4], precision=6, suppress_small=True):48s} {fine[4]:.8f}   {predicted[0]:.8f}   {np.max(np.abs(coarse-fine)):.2e}  formula_error={error:.2e}')

# Direct entropy evaluations for two finite-amplitude Fock perturbations.
print('direct finite-epsilon m/eps^2 versus second variation')
for r, n, phase in ((0.05, 3, 0.0), (1.0, 3, 0.7), (2.0, 4, 1.1)):
    theta = np.arctan(np.tanh(r))
    scale = np.sqrt(np.cosh(2 * r))
    x = scale * (q * np.cos(theta) + p * np.sin(theta))
    y = scale * (q * np.sin(theta) + p * np.cos(theta))
    ops = tuple(z[:dim, :dim] for z in (x, y, x @ x, y @ y, (x @ y + y @ x) / 2))
    v = np.zeros(2 * N)
    v[n - 1], v[N + n - 1] = np.cos(phase), np.sin(phase)
    expected = v @ matrix(r, 1e-4) @ v
    values = []
    for eps in (0.002, 0.001):
        state = (vac + eps * basis @ v) / np.sqrt(1 + eps**2)
        entropy_sum = 0.0
        for angle in (theta, np.pi / 2 - theta):
            ratio = np.abs(1 + eps * np.exp(1j * (phase - n * angle)) * h[:, n])**2 / (1 + eps**2)
            entropy_sum += np.sum(weights * ratio * (nodes**2 - np.log(ratio))) + 0.5 * np.log(np.pi)
        margin = entropy_sum - np.log(np.pi * np.e) + 2 * np.log(scale) - correction(state, ops)
        values.append(margin / eps**2)
    print(f'r={r:.2f} n={n} phase={phase:.1f} eps=.002/.001 {values[0]:.8f} {values[1]:.8f} quadratic={expected:.8f}')
