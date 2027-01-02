"""Numerical illustrations of the Gaussian baseline and the partial bound."""
import math
import platform
import numpy as np
import scipy
from scipy.integrate import quad


def check(widths, weights, delta):
    widths = np.asarray(widths, dtype=float)
    weights = np.asarray(weights, dtype=float)
    pair = widths[:, None] + widths[None, :]
    products = weights[:, None] * weights[None, :]
    norm = np.sum(products * np.sqrt(2 * np.pi / pair))
    variance = np.sum(products * np.sqrt(2 * np.pi) / pair**1.5) / norm
    widths = widths * (2 * variance)
    norm = np.sum(products * np.sqrt(2 * np.pi / (widths[:, None] + widths[None, :])))
    coeff = weights / np.sqrt(norm)
    overlap = np.pi**(-0.25) * np.sum(coeff * np.sqrt(2 * np.pi / (widths + 1)))
    fidelity = overlap**2
    theta = np.arctan(2 * delta)
    phi = np.pi / 2 - theta
    z = (widths * np.cos(phi) + 1j * np.sin(phi)) / (np.cos(phi) + 1j * widths * np.sin(phi))
    prefactor = coeff / np.sqrt(np.cos(phi) + 1j * widths * np.sin(phi))

    def density(x):
        return abs(np.sum(prefactor * np.exp(-z * x*x / 2)))**2

    def integrand(x):
        p = density(x)
        return -p * np.log(p) if p > 0 else 0.0

    mass = quad(density, -np.inf, np.inf, epsabs=2e-11)[0]
    entropy = quad(integrand, -np.inf, np.inf, epsabs=2e-11)[0]
    margin = 2 * entropy - math.log(math.pi * math.e)
    weight = 2 * (1 - 4 * delta**2) / (1 + 4 * delta**2)
    rhs = weight * (-math.log(fidelity))
    return mass, fidelity, margin, weight, rhs


print('Python', platform.python_version(), 'NumPy', np.__version__, 'SciPy', scipy.__version__)
for delta in (0.01, 0.1, 0.3, 0.49):
    mass, fidelity, margin, weight, rhs = check([1], [1], delta)
    assert abs(mass - 1) < 1e-9 and abs(margin) < 1e-9 and abs(fidelity - 1) < 1e-9
    print(f'Gaussian delta={delta:.2f} mass={mass:.12f} fidelity={fidelity:.12f} m={margin:.3e}')
for delta in (0.01, 0.1, 0.3, 0.49):
    mass, fidelity, margin, weight, rhs = check([1, 3], [1, 0.7], delta)
    assert abs(mass - 1) < 1e-9 and margin + 1e-9 >= rhs > 0
    print(f'Mixture delta={delta:.2f} mass={mass:.12f} fidelity_ref={fidelity:.12f} m={margin:.12f} w={weight:.12f} w*(-log F_ref)={rhs:.12f}')
print('PASS: Gaussian baseline and illustrative partial bounds')
