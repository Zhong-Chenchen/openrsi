#!/usr/bin/env python3
"""Small, ordinary-viscosity, dealiased 3-D periodic NSE experiment.

Fourier coefficients use scipy's forward-normalized transform.  This code is
intended for finite-grid diagnostics, not a claim of high-Reynolds-number DNS.
"""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import fft

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from forcing.triad import triad_groups


def cross(a, b):
    return np.stack((a[1] * b[2] - a[2] * b[1],
                     a[2] * b[0] - a[0] * b[2],
                     a[0] * b[1] - a[1] * b[0]))


class NSE:
    def __init__(self, n, kf, nu, amp, forcing, relative_phase=None, shift=(0., 0., 0.),
                 phase_axis=None):
        self.n, self.kf, self.nu = n, kf, nu
        # FFT frequencies are mathematically integers on a 2*pi box.  Round
        # before masks and spherical comparisons: for N=40, raw float values
        # put six |k|=3 lattice points spuriously outside the low sphere.
        q = np.rint(fft.fftfreq(n) * n).astype(int)
        self.k = np.stack(np.meshgrid(q, q, q, indexing='ij'))
        self.k2 = np.sum(self.k * self.k, axis=0)
        self.mask = np.all(np.abs(self.k) < n / 3, axis=0)
        self.mask[0, 0, 0] = False
        self.inv_k2 = np.divide(1., self.k2, out=np.zeros_like(self.k2, dtype=float), where=self.k2 != 0)
        self.low = (self.k2 > 0) & (self.k2 <= (kf - 1) ** 2) & self.mask
        self.high = self.mask & ~self.low
        self.edge = self.mask & np.any(np.abs(self.k) > 2 * n / 9, axis=0)
        if not kf < n / 3:
            raise ValueError('forcing must be strictly inside the dealiased grid')
        coord = 2 * np.pi * np.arange(n) / n
        x, y, z = np.meshgrid(coord, coord, coord, indexing='ij')
        if relative_phase is None:
            relative_phase = 0. if forcing == 'ABC' else np.pi / 2
        phases = [relative_phase]*3 if phase_axis is None else phase_axis
        x = kf*(x+shift[0]); y = kf*(y+shift[1]); z = kf*(z+shift[2])
        f = amp * np.stack((np.sin(z+phases[2])+np.cos(y),
                            np.sin(x+phases[0])+np.cos(z),
                            np.sin(y+phases[1])+np.cos(x)))
        self.f = self.project(fft.fftn(f, axes=(-3, -2, -1), norm='forward', workers=1))
        self.force_kind = forcing
        self.amp = amp
        self.shift = np.asarray(shift)

    def project(self, a):
        dot = np.sum(self.k * a, axis=0) * self.inv_k2
        a = (a - self.k * dot) * self.mask
        return a

    def curl(self, a):
        return 1j * cross(self.k, a)

    def nl(self, a):
        u = fft.ifftn(a, axes=(-3, -2, -1), norm='forward', workers=1).real
        w = fft.ifftn(self.curl(a), axes=(-3, -2, -1), norm='forward', workers=1).real
        nonlinear = fft.fftn(cross(u, w), axes=(-3, -2, -1), norm='forward', workers=1)
        return self.project(nonlinear)

    def rhs(self, a):
        return self.nl(a) - self.nu * self.k2 * a + self.f

    def step(self, a, dt):
        x1 = self.rhs(a)
        x2 = self.rhs(a + 0.5 * dt * x1)
        x3 = self.rhs(a + 0.5 * dt * x2)
        x4 = self.rhs(a + dt * x3)
        return self.project(a + dt * (x1 + 2*x2 + 2*x3 + x4) / 6)

    def initial(self, seed, energy):
        rng = np.random.default_rng(seed)
        x = rng.normal(size=(3, self.n, self.n, self.n))
        a = self.project(fft.fftn(x, axes=(-3, -2, -1), norm='forward', workers=1))
        a *= (self.k2 <= (self.kf + 2)**2)
        a *= np.sqrt(energy / (0.5 * np.sum(np.abs(a)**2)))
        a *= np.exp(1j*np.einsum('i,ixyz->xyz', self.shift, self.k))
        return a

    def measure(self, a):
        n = self.nl(a)
        da = n - self.nu*self.k2*a + self.f
        sq = np.sum(abs(a)**2, axis=0)
        e = 0.5*np.sum(sq)
        h = 0.5*np.real(np.vdot(a, self.curl(a)))
        inj = np.real(np.vdot(a, self.f))
        diss = self.nu*np.sum(self.k2*sq)
        nonlinear_work = np.real(np.vdot(a, n))
        elow = 0.5*np.sum(sq[self.low])
        hlow = 0.5*np.real(np.vdot(a*self.low, self.curl(a*self.low)))
        eedge = 0.5*np.sum(sq[self.edge])
        divergence = np.sqrt(np.sum(abs(np.sum(self.k*a, axis=0))**2))
        modes = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=int)
        idx = tuple(modes.T)
        uk = a[(slice(None),)+idx].T
        dk = da[(slice(None),)+idx].T
        nk = n[(slice(None),)+idx].T
        return (np.array([e, h, inj, diss, nonlinear_work, elow, hlow, eedge, divergence]),
                uk, dk, nk)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n', type=int, default=24)
    p.add_argument('--kf', type=int, default=4)
    p.add_argument('--nu', type=float, default=0.025)
    p.add_argument('--amp', type=float, default=0.32)
    p.add_argument('--force', choices=['ABC', 'CBA'], default='ABC')
    p.add_argument('--relative-phase', type=float, default=None,
                   help='radians between the sine and cosine parts; overrides ABC/CBA')
    p.add_argument('--phase-axis', type=float, nargs=3, default=None,
                   help='x,y,z relative phases; overrides both --force and --relative-phase')
    p.add_argument('--shift', type=float, nargs=3, default=[0., 0., 0.])
    p.add_argument('--dt', type=float, default=0.02)
    p.add_argument('--steps', type=int, default=100)
    p.add_argument('--stride', type=int, default=10)
    p.add_argument('--seed', type=int, default=3960)
    p.add_argument('--initial-grid', type=int, default=None,
                   help='embed a seed generated on this smaller grid for resolution comparisons')
    p.add_argument('--energy', type=float, default=0.6)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--restart', type=Path)
    p.add_argument('--triads', action='store_true')
    p.add_argument('--source-sign-every', type=int, default=5,
                   help='resolve both source helicities every N diagnostic samples')
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError('refusing to overwrite preserved output: '+str(args.output))
    if args.steps <= 0 or args.stride <= 0 or args.source_sign_every <= 0:
        raise ValueError('steps, stride and source-sign-every must be positive')
    model = NSE(args.n, args.kf, args.nu, args.amp, args.force,
                args.relative_phase, args.shift, args.phase_axis)
    if args.restart:
        old = np.load(args.restart, allow_pickle=False)
        old_args = json.loads(str(old['parameters']))
        for name in ('n', 'kf', 'nu', 'amp', 'force', 'relative_phase', 'shift', 'phase_axis'):
            if old_args.get(name) != getattr(args, name):
                raise ValueError('restart parameter mismatch: '+name)
        a = old['final_state']
        t0 = float(old['time'][-1])
        if a.shape != (3, args.n, args.n, args.n):
            raise ValueError('restart grid mismatch')
    else:
        if args.initial_grid is None or args.initial_grid == args.n:
            a = model.initial(args.seed, args.energy)
        else:
            if args.initial_grid > args.n or args.initial_grid < 2:
                raise ValueError('initial grid must not exceed the target grid')
            source = NSE(args.initial_grid, args.kf, args.nu, args.amp, args.force,
                         args.relative_phase, args.shift, args.phase_axis)
            old_state = source.initial(args.seed, args.energy)
            old_k = np.rint(fft.fftfreq(args.initial_grid)*args.initial_grid).astype(int)
            idx = old_k % args.n
            a = np.zeros((3, args.n, args.n, args.n), dtype=complex)
            a[:, idx[:,None,None], idx[None,:,None], idx[None,None,:]] = old_state
        t0 = 0.
    args.output.parent.mkdir(parents=True, exist_ok=True)
    ts, m, u, d, nonlinear = [], [], [], [], []
    groups, sign_groups, sign_times = [], [], []
    tstart = time.monotonic()
    print('start_utc', datetime.now(timezone.utc).isoformat(), flush=True)
    print('parameters', json.dumps({k: str(v) if isinstance(v, Path) else v
                                  for k, v in vars(args).items()}, sort_keys=True), flush=True)
    for step in range(args.steps + 1):
        if step % args.stride == 0 or step == args.steps:
            obs, uk, dk, nk = model.measure(a)
            ts.append(t0 + step * args.dt)
            m.append(obs); u.append(uk); d.append(dk); nonlinear.append(nk)
            if args.triads:
                do_signs = (len(ts)-1) % args.source_sign_every == 0
                triads = triad_groups(a, args.kf, source_helicity=do_signs)
                err = np.max(np.abs(triads['total']-nk))
                if err > 1e-10 * max(1., np.max(np.abs(nk))):
                    raise ArithmeticError('FFT and direct triads disagree: '+str(err))
                groups.append(triads['groups'])
                if do_signs:
                    sign_groups.append(triads['source_helicity'])
                    sign_times.append(ts[-1])
            if step % (args.stride * 50) == 0 or step == args.steps:
                print(f'step={step} t={ts[-1]:.6g} E={obs[0]:.6g} inject={obs[2]:.6g} '
                      f'diss={obs[3]:.6g} E_low={obs[5]:.6g} wall_s={time.monotonic()-tstart:.2f}', flush=True)
        if step < args.steps:
            a = model.step(a, args.dt)
    np.savez_compressed(args.output, time=np.array(ts), measures=np.array(m),
                        uk=np.array(u), duk=np.array(d), nonlinear=np.array(nonlinear),
                        groups=np.array(groups), sign_groups=np.array(sign_groups),
                        sign_times=np.array(sign_times),
                        final_state=a, parameters=json.dumps({k: str(v) if isinstance(v, Path) else v
                                                            for k, v in vars(args).items()}, sort_keys=True))
    print('finish_utc', datetime.now(timezone.utc).isoformat(), flush=True)
    print('output', args.output, 'seconds', round(time.monotonic()-tstart, 3), flush=True)


if __name__ == '__main__':
    main()
