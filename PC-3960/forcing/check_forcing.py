#!/usr/bin/env python3
"""Independent spectral check of the published and cyclic ABC/CBA forcing.

No data files, simulations, or random numbers are needed.  Uses the 2*pi cube
and NumPy's ordinary FFT, normalized by N**3.  The exact integer triad count
does not use the sampled FFT and is therefore independent of grid aliasing.
"""
import argparse
from itertools import product

import numpy as np


def velocity(n, kf, kind, printed):
    axis = 2 * np.pi * np.arange(n) / n
    x, y, z = np.meshgrid(axis, axis, axis, indexing='ij', sparse=True)
    first = np.sin if kind == 'ABC' else np.cos
    last_axis = y if printed else x
    fx = first(kf*z) + np.cos(kf*y)
    fy = first(kf*x) + np.cos(kf*z)
    fz = first(kf*y) + np.cos(kf*last_axis)
    return np.array(np.broadcast_arrays(fx, fy, fz))


def spectral_force_checks(n, kf, kind, printed):
    force = velocity(n, kf, kind, printed)
    fk = np.fft.fftn(force, axes=(1, 2, 3)) / n**3
    wave = np.fft.fftfreq(n, d=1/n)
    kx, ky, kz = np.meshgrid(wave, wave, wave, indexing='ij', sparse=True)
    div = 1j * (kx*fk[0] + ky*fk[1] + kz*fk[2])
    curl = 1j * np.array([ky*fk[2]-kz*fk[1], kz*fk[0]-kx*fk[2],
                          kx*fk[1]-ky*fk[0]])
    norm = np.sum(abs(fk)**2).real
    energy = norm / 2
    hel = np.sum(np.conj(fk)*curl).real
    beltrami = np.sqrt(np.sum(abs(curl-kf*fk)**2).real / norm)
    div_rms = np.sqrt(np.sum(abs(div)**2).real)
    plus = np.sum(abs((fk+curl/kf)/2)**2).real / 2
    minus = np.sum(abs((fk-curl/kf)/2)**2).real / 2
    actual = set()
    for i, j, k in np.argwhere(np.sum(abs(fk)**2, axis=0) > 1e-24):
        actual.add((int(wave[i]), int(wave[j]), int(wave[k])))
    return dict(E=energy, h_over_k_u2=hel/(kf*norm), Eplus=plus, Eminus=minus,
                beltrami_rel=beltrami, div_rms=div_rms, support=sorted(actual))


def integer_triads(kf):
    support = []
    for a, sign in product(range(3), (-1, 1)):
        p = [0, 0, 0]
        p[a] = sign*kf
        support.append(tuple(p))
    hist = {}
    for p, q in product(support, repeat=2):
        s = tuple(p[i]+q[i] for i in range(3))
        k2 = sum(i*i for i in s)
        hist[k2] = hist.get(k2, 0) + 1
    assert all(k2 == 0 or k2 >= kf*kf for k2 in hist)
    return hist


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--grid', type=int, default=64)
    parser.add_argument('--kf', type=int, default=20)
    args = parser.parse_args()
    if not 0 < args.kf < args.grid/2:
        parser.error('kf must fit strictly below the grid Nyquist frequency')
    print('numpy=%s grid=%d kf=%d A=B=C=F0=1 domain=[0,2pi)^3' %
          (np.__version__, args.grid, args.kf))
    results = {}
    for printed in (False, True):
        for kind in ('ABC', 'CBA'):
            label = ('printed' if printed else 'cyclic')+'_'+kind
            v = spectral_force_checks(args.grid, args.kf, kind, printed)
            results[label] = v
            print(label, ' '.join('%s=%.14g' % (key, v[key]) for key in
                  ('E','h_over_k_u2','Eplus','Eminus','beltrami_rel','div_rms')))
            print(' support:', v['support'])
            assert len(v['support']) == 6
            assert v['div_rms'] < 1e-10
    assert abs(results['cyclic_ABC']['E']-1.5) < 1e-12
    assert abs(results['cyclic_CBA']['E']-1.5) < 1e-12
    assert abs(results['printed_ABC']['E']-1.5) < 1e-12
    assert abs(results['printed_CBA']['E']-2.0) < 1e-12
    assert abs(results['cyclic_ABC']['h_over_k_u2']-1) < 1e-12
    assert abs(results['printed_ABC']['h_over_k_u2']-2/3) < 1e-12
    assert abs(results['cyclic_CBA']['h_over_k_u2']) < 1e-12
    hist = integer_triads(args.kf)
    print('exact ordered FF sum counts by |q|^2:', sorted(hist.items()))
    print('nonzero FF outputs 0 < |q| < kf:',
          sum(c for k2,c in hist.items() if 0 < k2 < args.kf**2))
    print('ALL CHECKS PASS')


if __name__ == '__main__':
    main()
