"""Padded instantaneous budgets from centered, normalized Fourier coefficients.

Compute both full-output transfers and the transfers of the actual Galerkin
process, plus the continuous-time Ito pump. The trajectory is read in a stream.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy import fft


CUTOFFS = [2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40]
OBS = ['E', 'Z', 'C', 'B', 'S', 'S_pair']
TERMS = ['value', 'I', 'D', 'Pi', 'Pi_solver']
EXTRA = ['M', 'Z4', 'D0', 'full_drift', 'solver_drift', 'enstrophy_diss', 'energy_diss']
PAIRS = ['M_G', 'q_G', 'd_qM', 'R0']


def forward(x):
    return fft.rfft2(x, norm='forward', workers=1)


def overlap(a, b):
    return a.real*b.real + a.imag*b.imag


class Budgets:
    """One set of geometry and filters reused for all frames in a run."""

    def __init__(self, M, nu, alpha, q, kmin, kmax, cutoffs=CUTOFFS, size=None):
        self.M, self.nu, self.alpha, self.q = M, nu, alpha, q
        if M < 1 or min(nu, alpha, q, kmin) < 0 or not 0 < kmax <= M or kmin > kmax:
            raise ValueError('Require nonnegative rates and the entire force band in the disk')
        if not len(cutoffs) or np.any(np.asarray(cutoffs) <= 0):
            raise ValueError('Positive filter radii required')
        n = fft.next_fast_len(5*M+1, real=True) if size is None else size
        if n <= 5*M:
            raise ValueError('A full-output quartic variation needs n > 5M here')
        self.shape = n, n
        kx = ((np.arange(n) + n//2) % n - n//2)[:, None]
        ky = np.arange(n//2+1)[None, :]
        k2 = kx*kx + ky*ky
        self.k2 = k2
        self.inv = 1/np.maximum(k2, 1)
        self.inv[0, 0] = 0
        self.disk = k2 <= M*M
        self.damp = -alpha - nu*k2
        self.deriv = 1j*np.array([ky*self.inv, -kx*self.inv,
                                  np.broadcast_to(kx, k2.shape), np.broadcast_to(ky, k2.shape)])
        self.mult = np.full(ky.shape, 2.0)
        self.mult[0, 0] = 1.0
        if n % 2 == 0:
            self.mult[0, -1] = 1.0
        self.x, self.y = np.mgrid[-M:M+1, 0:M+1]
        ring = (kmin*kmin <= k2) & (k2 <= kmax*kmax) & self.disk & (k2 > 0)
        if not ring.any():
            raise ValueError('Empty force ring')
        self.noise = ring*(q/np.sum(ring*self.mult))
        self.cutoffs = np.asarray(cutoffs)
        self.ncut = len(cutoffs)
        self.h = self.filters(k2)
        self.g = self.h*self.h
        self.weights = self.h*self.mult
        self.weights2 = self.g*self.mult
        self.mean_g = self.sum_g(self.noise)
        self.mean_h = self.sum_h(self.noise)
        self.mean_e = self.sum_g(self.noise*self.inv)/2
        # Use every signed force mode, including negative ky, for the shifted
        # spectrum in B. Reflection is valid only after this full sum.
        px, py = np.mgrid[-M:M+1, -M:M+1]
        pp = px*px + py*py
        forced = (kmin**2 <= pp) & (pp <= min(M, kmax)**2) & (pp > 0)
        shifted = np.zeros((len(self.h), *self.x.shape))
        for i, j in zip(px[forced], py[forced]):
            shifted += self.filters((self.x+i)**2 + (self.y+j)**2)**2
        self.shift = shifted*(q/np.sum(forced))*self.mult[:, :M+1]

    def filters(self, k2):
        ratio = k2[None, :, :]/self.cutoffs[:, None, None]**2
        return np.concatenate([ratio <= 1, np.exp(-ratio/2)])

    def back(self, x):
        return fft.irfft2(x, s=self.shape, norm='forward', workers=1)

    def sum_h(self, field):
        return np.einsum('kij,ij->k', self.weights, field)

    def sum_g(self, field):
        return np.einsum('kij,ij->k', self.weights2, field)

    def integral(self, field):
        return np.sum(field*self.mult)

    def evaluate(self, coeff):
        M, k2 = self.M, self.k2
        w = np.zeros(k2.shape, dtype=complex)
        w[self.x, self.y] = coeff[:, M:]
        vort = self.back(w)
        ux, uy, wx, wy = self.back(self.deriv*w)
        nl = -ux*wx-uy*wy
        nlf = forward(nl)
        projected = nlf*self.disk
        dn = w*self.damp
        pnl, damp = self.back(np.stack([projected, dn]))
        square = vort*vort
        sq, cube = forward(np.stack([square, square*vort]))
        m = overlap(w, w)
        m0 = self.integral(m)
        moment4 = self.integral(overlap(sq, sq))
        d0 = self.integral((4*self.alpha+3*self.nu*k2)*overlap(sq, sq))
        extras = np.array([m0, moment4, d0, 4*self.integral(overlap(cube, nlf)),
                           4*self.integral(overlap(cube, projected)),
                           -self.integral(m*self.damp), -self.integral(m*self.damp*self.inv)])
        mg = self.sum_g(m)
        shifted = np.einsum('kij,ij->k', self.shift, m[self.x, self.y])
        r0 = self.sum_g((4*self.alpha+3*self.nu*k2)*overlap(sq, sq))
        pairs = np.stack([mg, self.mean_g, shifted, r0], axis=1)
        table = np.empty((len(self.h), len(OBS), len(TERMS)))
        energy, enstrophy, c, b, s, paired_s = table.transpose(1, 0, 2)
        energy[:, 0] = self.sum_g(m*self.inv)/2
        energy[:, 1] = self.mean_e
        enstrophy[:, 0] = mg/2
        enstrophy[:, 1] = self.mean_g/2
        c[:, 1] = 6*self.mean_g*mg
        b[:, 0] = self.sum_g(overlap(sq, sq))
        b[:, 1] = 2*self.q*m0+4*shifted
        s[:, 0] = self.sum_h(overlap(cube, w))
        s[:, 1] = 3*(self.mean_h*m0 + self.q*self.sum_h(m))
        paired_s[:, 0] = self.sum_g(overlap(cube, w))
        paired_s[:, 1] = 3*(self.mean_g*m0 + self.q*mg)
        directions = [(dn, damp, 1), (nlf, nl, -1), (projected, pnl, -1)]
        for col, (rhs, physical, sign) in enumerate(directions, 2):
            first, second = forward(np.stack([vort*physical, square*physical]))
            energy[:, col] = sign*self.sum_g(overlap(rhs, w)*self.inv)
            enstrophy[:, col] = sign*self.sum_g(overlap(rhs, w))
            b[:, col] = sign*4*self.sum_g(overlap(sq, first))
            shell = sign*(overlap(rhs, cube)+3*overlap(w, second))
            s[:, col] = self.sum_h(shell)
            paired_s[:, col] = self.sum_g(shell)
        # C needs its filtered vorticity before taking the cube.
        for start in range(0, len(self.h), 4):
            ix = slice(start, start+4)
            z = self.back(self.h[ix]*w)
            grad = forward(z*z*z)*self.weights[ix]
            c[ix, 0] = np.sum(overlap(grad, w), axis=(1, 2))
            for col, (rhs, _, sign) in enumerate(directions, 2):
                c[ix, col] = sign*4*np.sum(overlap(grad, rhs), axis=(1, 2))
        # A pointwise dissipative Gram test. Only spatially positive Gaussian
        # kernels admit this argument. Its scale is rate squared.
        gauss = slice(self.ncut, None)
        lhs = (d0+r0[gauss])*(-3*b[gauss, 2]-r0[gauss])
        gap = lhs-4*paired_s[gauss, 2]**2
        if np.any(gap < -1e-9*(1+d0*d0)):
            raise ArithmeticError('Dissipation Gram test failed')
        if not np.all(np.isfinite(table)):
            raise FloatingPointError('Nonfinite diagnostic')
        return table, pairs, extras


def frames(path, count):
    with ZipFile(path) as archive, archive.open('w.npy') as stream:
        assert np.lib.format.read_magic(stream) == (2, 0)
        shape, fortran, dtype = np.lib.format.read_array_header_2_0(stream)
        assert dtype == np.complex128 and not fortran and shape[0] >= count
        bytes_per_frame = int(np.prod(shape[1:]))*dtype.itemsize
        for _ in range(count):
            yield np.frombuffer(stream.read(bytes_per_frame), dtype=dtype).reshape(shape[1:])


def diagnose(path, output, count=None, size=None, cutoffs=CUTOFFS):
    with np.load(path) as archive:
        params = {key: archive[key].item() for key in ['M','nu','alpha','q','kmin','kmax']}
        run = dict(params, seed=archive['seed'].item(), dt=archive['dt'].item())
        t = archive['t'][:count]
    ops = Budgets(**params, cutoffs=cutoffs, size=size)
    rows = [ops.evaluate(frame) for frame in frames(path, len(t))]
    values, pair, extra = map(np.stack, zip(*rows))
    out = dict(t=t, cutoffs=cutoffs, obs=OBS, terms=TERMS, pair_names=PAIRS, extra_names=EXTRA,
               table=values, pair=pair, extra=extra, size=ops.shape[0], **run)
    np.savez(output, **out)
    print(json.dumps(dict(run=run, frames=len(t), grid=ops.shape[0],
                          max_full_drift=float(np.abs(extra[:, 3]).max()),
                          max_solver_drift=float(np.abs(extra[:, 4]).max()))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('path', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--count', type=int)
    parser.add_argument('--size', type=int)
    args = parser.parse_args()
    diagnose(args.path, args.output, args.count, args.size)
