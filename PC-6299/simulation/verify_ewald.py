#!/usr/bin/env python3
"""Independent small-system checks of the planar 1/r Ewald kernel.

Requires NumPy and SciPy.  Lengths are in the ion-sphere radius a=1.
The simulated charges and their compensating sheet lie in z=0; the field is 3D.
"""
import math
import numpy as np
from scipy.special import erfc

PI = math.pi


class Ewald2D:
    def __init__(self, lx, ly, alpha, nreal=4, nk=12):
        self.lx, self.ly, self.alpha = lx, ly, alpha
        self.area = lx * ly
        rv = np.array([(i * lx, j * ly) for i in range(-nreal, nreal + 1)
                       for j in range(-nreal, nreal + 1)], dtype=float)
        kv = np.array([(2 * PI * i / lx, 2 * PI * j / ly)
                       for i in range(-nk, nk + 1) for j in range(-nk, nk + 1)
                       if i or j], dtype=float)
        km = np.linalg.norm(kv, axis=1)
        self.rv, self.kv = rv, kv
        self.kweight = 2 * PI / self.area * erfc(km / (2 * alpha)) / km
        self.background = -2 * math.sqrt(PI) / (self.area * alpha)

    def potential(self, r):
        r = np.asarray(r, dtype=float)
        # Centering guarantees equal truncation errors for wrapped arguments.
        r -= np.rint(r / (self.lx, self.ly)) * (self.lx, self.ly)
        d = self.rv + r
        mag = np.linalg.norm(d, axis=1)
        if np.min(mag) < 1e-14:
            raise ValueError("coincident charges")
        return float(np.sum(erfc(self.alpha * mag) / mag)
                     + np.dot(self.kweight, np.cos(self.kv @ r)) + self.background)

    def force(self, r):
        r = np.asarray(r, dtype=float)
        r -= np.rint(r / (self.lx, self.ly)) * (self.lx, self.ly)
        d = self.rv + r
        mag = np.linalg.norm(d, axis=1)
        a = self.alpha
        w = erfc(a * mag) / mag**3 + 2 * a / math.sqrt(PI) * np.exp(-(a * mag)**2) / mag**2
        return np.sum(w[:, None] * d, axis=0) + np.sum(
            (self.kweight * np.sin(self.kv @ r))[:, None] * self.kv, axis=0)

    def self_term(self):
        mag = np.linalg.norm(self.rv, axis=1)
        mag = mag[mag > 1e-14]
        return float(np.sum(erfc(self.alpha * mag) / mag) + np.sum(self.kweight)
                     + self.background - 2 * self.alpha / math.sqrt(PI))

    def energy(self, x):
        x = np.asarray(x)
        s = len(x) * self.self_term() / 2
        for i in range(len(x)):
            for j in range(i):
                s += self.potential(x[i] - x[j])
        return s


def lattice(nx, ny):
    if ny % 2:
        raise ValueError("ny must be even for a triangular periodic lattice")
    b = math.sqrt(2 * PI / math.sqrt(3))
    lx, ly = nx * b, ny * b * math.sqrt(3) / 2
    pts = [[(i + 0.5 * (j % 2)) * b, j * b * math.sqrt(3) / 2]
           for j in range(ny) for i in range(nx)]
    return lx, ly, np.array(pts)


def main():
    lx, ly, pos = lattice(8, 8)
    alphas = [2.0 / min(lx, ly), 3.0 / min(lx, ly), 4.5 / min(lx, ly)]
    es = [Ewald2D(lx, ly, a).energy(pos) / len(pos) for a in alphas]
    for a, e in zip(alphas, es):
        print(f"triangular N=64 alpha={a:.12g} E/N={e:.12f}")
    assert max(es) - min(es) < 2e-11
    # Gann et al., Table I and triangular static energy: -1.106103 e^2/a, rounded.
    assert abs(es[1] - (-1.106103)) < 6e-7
    ew = Ewald2D(lx, ly, alphas[1])
    r = np.array([1.19, -0.77])
    v = ew.potential(r)
    assert abs(v - ew.potential(r + [lx, -ly])) < 1e-13
    assert abs(v - ew.potential(-r)) < 1e-13
    eps = 1e-5
    f_fd = np.array([-(ew.potential(r + eps * np.eye(2)[i])
                       - ew.potential(r - eps * np.eye(2)[i])) / (2 * eps)
                     for i in range(2)])
    f = ew.force(r)
    ferr = max(abs(f - f_fd))
    print(f"pair potential={v:.12f}; force={f}; finite-difference max error={ferr:.3g}")
    assert ferr < 1e-9
    rsmall = np.array([1e-5, 0.0])
    residual = ew.potential(rsmall) - 1 / np.linalg.norm(rsmall) - ew.self_term()
    print(f"small-r potential - 1/r - self={residual:.3g}")
    assert abs(residual) < 2e-9
    scaled = Ewald2D(2 * lx, 2 * ly, alphas[1] / 2)
    scale_error = abs(scaled.potential(2 * r) * 2 - v)
    print(f"1/r simultaneous length-scaling error={scale_error:.3g}")
    assert scale_error < 1e-13
    print("PASS: lattice, Ewald alpha, periodicity, inversion, force, singularity, scaling")


if __name__ == '__main__':
    main()
