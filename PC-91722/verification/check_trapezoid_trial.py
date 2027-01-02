"""Test the proposed bounds by tensor quadrature directly in physical coordinates."""
from collections import Counter
from math import hypot, sqrt
from pathlib import Path
import platform
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rectangle_baseline import root


def integrate(height, beta, left, right, a, b, order):
    z, wt = np.polynomial.legendre.leggauss(order)
    y = z * (height / 2)
    wy = wt * (height / 2)
    half_width = 0.5 / height
    x0, x1 = -half_width - left * y, half_width + right * y
    assert np.all(x1 > x0)
    mid, half = (x1 + x0) / 2, (x1 - x0) / 2
    x = mid[:, None] + half[:, None] * z
    measure = wy[:, None] * half[:, None] * wt
    gx, gy = np.cosh(a * x), np.cosh(b * y[:, None])
    norm = np.sum(measure * (gx * gy)**2)
    energy = np.sum(measure * ((a * np.sinh(a * x) * gy)**2 + (b * gx * np.sinh(b * y[:, None]))**2))
    boundary = 0.0
    for edge, slope in ((x0, left), (x1, right)):
        boundary += hypot(1, slope) * np.sum(wy * (np.cosh(a * edge) * np.cosh(b * y))**2)
    for level in (-height / 2, height / 2):
        low, high = -half_width - left * level, half_width + right * level
        values = (high + low) / 2 + (high - low) * z / 2
        boundary += (high - low) / 2 * np.sum(wt * (np.cosh(a * values) * np.cosh(b * level))**2)
    return (energy - beta * boundary) / norm


def check():
    print("Python", platform.python_version(), "NumPy", np.__version__, "Gauss orders 48 and 72")
    counts, worst, smallest = Counter(), 0.0, float('inf')
    for height in (0.4, 0.8, 1, 1.2, 1.8, 2, 2.05, 2.5, 3.0, 5.0):
        for beta in (0.01, 0.1, 1, 2.5, 4, 6, 10):
            q, b = root(1, beta), root(height, beta)
            a = sqrt(2*q*q-b*b) if height >= 1 else root(1 / height, beta)
            branch = "short" if height <= 1 else "intermediate"
            if height >= 2:
                if a*a <= 2*beta*height:
                    a, branch = 0.0, "vertical"
                else:
                    branch = "tall paired"
            for skew, taper in ((0.0,0.0), (0.0,0.99), (0.63,-0.87), (-1.9,0.28), (1.24,0.0)):
                left, right = taper / height**2 - skew, taper / height**2 + skew
                counts[branch] += 1
                coarse, fine = [integrate(height, beta, left, right, a, b, order) for order in (48,72)]
                worst = max(worst, abs(coarse-fine) / max(1, abs(fine)))
                if height == 1 and skew == taper == 0:
                    assert abs(fine+2*q*q) < 1e-10
                else:
                    gap = -2*q*q - fine
                    assert gap > 0, (height, beta, left, right, gap)
                    smallest = min(smallest,gap)
    assert len(counts) == 4 and worst < 1e-9
    print("Cases by rate choice", dict(counts))
    print("Minimum sampled strict gap", smallest)
    print("Maximum quadrature change divided by max(1, |quotient|)", worst)
    print("PASS direct integral cross-check of the trial functions")


if __name__ == "__main__":
    check()
