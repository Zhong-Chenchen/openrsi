#!/usr/bin/env python3
"""Inspect conditioning of the discrete-S Ornstein-Zernike inversion.

This is a diagnostic, not a bridge reconstruction.  It subtracts the exact
infinite-plane 1/k Coulomb singularity but does not invent missing wave numbers,
extrapolate a thermodynamic limit, or log a zero radial histogram bin.
"""
import argparse
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gamma', type=float, required=True)
    ap.add_argument('--hnc', help='optional NPZ with 1D arrays k and sk')
    ap.add_argument('prefix', nargs='+')
    args = ap.parse_args()
    arrays = [np.genfromtxt(p+'_sk.csv', names=True, delimiter=',') for p in args.prefix]
    first = arrays[0][arrays[0]['block'] == 0]
    ks = first['k']
    # Degeneracies reflect the rectangular cell, not a continuous angle average.
    distinct = np.unique(np.round(ks, 10))
    wanted = set(distinct[:6])
    for target in (1, 2, 3, 3.7, 5):
        wanted.add(distinct[np.argmin(abs(distinct-target))])
    blocks = []
    for a in arrays:
        for b in np.unique(a['block']):
            piece = a[a['block'] == b]
            if len(piece) != len(ks) or not np.allclose(piece['k'], ks, atol=1e-12):
                raise ValueError('input sizes/grids differ; run each size separately')
            blocks.append(piece['S'])
    blocks = np.array(blocks)
    if len(blocks) < 2:
        raise ValueError('at least two blocks are required')
    ref = np.load(args.hnc) if args.hnc else None
    print('k,halfplane_vectors,S_mean,S_block_SEM,c_short,c_short_jackknife_SEM,HNC_c_short')
    for value in sorted(wanted):
        mask = abs(ks-value) < 1e-9
        k = ks[mask].mean()
        b = blocks[:,mask].mean(axis=1)
        s = b.mean()
        if s <= 0:
            raise ValueError('nonpositive sampled structure factor')
        # n=1/pi: c_sr(k)=(1-1/S)/n + 2*pi*Gamma/k.
        fn = lambda z: np.pi*(1-1/z)+2*np.pi*args.gamma/k
        loo = (b.sum()-b)/(len(b)-1)
        theta = fn(loo)
        stderr = np.sqrt((len(b)-1)/len(b)*np.sum((theta-theta.mean())**2))
        hncc = np.nan
        if ref is not None:
            hnc_s = np.interp(k,ref['k'],ref['sk'])
            hncc = fn(hnc_s)
        print(f'{k:.8f},{mask.sum()},{s:.8g},{b.std(ddof=1)/np.sqrt(len(b)):.4g},'
              f'{fn(s):.6g},{stderr:.4g},{hncc:.6g}')


if __name__ == '__main__':
    main()
