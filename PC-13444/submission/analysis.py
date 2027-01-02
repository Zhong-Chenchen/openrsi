#!/usr/bin/env python3
"""Independent low-multipole analysis of the public Nofi and Herold maps."""
import argparse
from math import comb
from pathlib import Path
import numpy as np
import healpy as hp
from scipy.stats import beta

NAMES = ['70GHz', '94GHz', '100GHz', '143GHz', 'commander', 'nilc', 'sevem', 'smica']
FILES = ['map_cleaned_70GHz_v9_nside_128.fits', 'map_cleaned_94GHz_v9_nside_128.fits',
         'map_cleaned_100GHz_v9_nside_128.fits', 'map_cleaned_143GHz_v9_nside_128.fits',
         'map_commander_nside_128.fits', 'map_nilc_nside_128.fits',
         'map_sevem_nside_128.fits', 'map_smica_nside_128.fits']
MASKS = ['fullsky', 'stdmask', 'commask']

def vecalm(alm, ell):
    pos = np.array([alm[hp.Alm.getidx(3, ell, m)] for m in range(ell+1)])
    return np.array([((-1)**m * pos[-m].conjugate()) if m < 0 else pos[m]
                     for m in range(-ell, ell+1)])

def operators(ell):
    ms = np.arange(-ell, ell+1)
    plus = np.diag(np.sqrt(ell*(ell+1)-ms[:-1]*(ms[:-1]+1)), -1)
    minus = plus.T
    return np.array([(plus+minus)/2, (plus-minus)/(2j), np.diag(ms)])

OPS = {ell: operators(ell) for ell in (2, 3)}

def axis_vectors(a):
    results = []
    for ell in (2, 3):
        v = vecalm(a, ell)
        jv = np.einsum('ijk,k->ij', OPS[ell], v)
        tensor = np.real(jv.conj() @ jv.T)
        results.append(np.linalg.eigh(tensor)[1][:, -1])
    return results

def axes(a):
    return abs(np.dot(*axis_vectors(a)))

def mvs(a, ell):
    v = vecalm(a, ell)
    coef = [(-1.0)**m * np.sqrt(comb(2*ell, ell+m))*v[m+ell] for m in range(-ell, ell+1)]
    roots = list(np.roots(coef[::-1]))
    directions = []
    while roots:
        z = roots.pop(0)
        target = -1/z.conjugate()
        partner = np.argmin([abs(x-target) for x in roots])
        roots.pop(partner)
        den = 1 + abs(z)**2
        directions.append(np.array([2*z.real/den, 2*z.imag/den, (1-abs(z)**2)/den]))
    return directions

def sqo(a):
    u, v = mvs(a, 2), mvs(a, 3)
    w = np.cross(*u)
    return np.mean([abs(np.dot(w, np.cross(v[i], v[j]))) for i in range(3) for j in range(i+1, 3)])

def interval(k, n):
    return (beta.ppf(.025, k, n-k+1) if k else 0.,
            beta.ppf(.975, k+1, n-k) if k < n else 1.)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', type=Path, required=True)
    ap.add_argument('--sims', type=int, default=100000)
    ap.add_argument('--seed', type=int, default=13444)
    args = ap.parse_args()
    base = args.data / 'CMBanom/data'
    real = np.load(base/'stats/SQO_real.npy')
    assert real.shape == (3,8)
    print('BASELINE: saved Herold SQO statistics; counts / 100000, PTE percent')
    references = []
    for i, mask in enumerate(MASKS):
        sim = np.loadtxt(base/f'stats/SQO_sims_{mask}_Nsims_100000.npy')
        assert sim.shape == (100000,)
        references.append(sim)
        print(mask, ' '.join(f'{name}={int(np.count_nonzero(sim>=val))}/100000 ({100*np.mean(sim>=val):.3f}%)' for name,val in zip(NAMES,real[i])))
    masks = [np.ones(hp.nside2npix(128))] + [hp.read_map(base/'masks'/f, dtype=np.float64) for f in
        ['1percent_mask.fits', 'com_mask_cutoff_0.9_nside_128.fits']]
    print('\nMAP ESTIMATES: mask, map, axis separation deg, ideal-full-sky axis tail %, SQO, delta published SQO')
    observed = {}
    for j,mask in enumerate(masks):
        for i,(name,filename) in enumerate(zip(NAMES,FILES)):
            data = hp.read_map(base/'real'/filename, dtype=np.float64)
            a = hp.map2alm(data*mask, lmax=3, iter=3)
            c, s = axes(a), sqo(a)
            observed[j,i] = (c,s,a)
            assert abs(s-real[j, i]) < 1e-8
            assert np.count_nonzero(references[j] >= s) == np.count_nonzero(references[j] >= real[j, i])
            print(f'{MASKS[j]:7s} {name:9s} {np.degrees(np.arccos(np.clip(c,0,1))):9.4f} {100*(1-c):9.5f} {s:.8f} {s-real[j,i]:+.8f}')
    print('\n94 GHz sensitivity to an additive fraction of the kinematic template')
    print('The delivered map is already corrected; alpha is a counterfactual residual, not a new correction.')
    sky = hp.read_map(base/'real'/FILES[1], dtype=np.float64)
    template = 1000*hp.read_map(args.data/'ELC/Templates/kinquad_ns128_sm1degatns512_mk.fits', dtype=np.float64)
    for j,mask in enumerate(masks):
        for alpha in (-1.0, -0.5, 0., 0.5, 1.0):
            a = hp.map2alm((sky + alpha*template)*mask, lmax=3, iter=3)
            c = axes(a)
            print(f'{MASKS[j]:7s} alpha={alpha:+.1f} separation_deg={np.degrees(np.arccos(np.clip(c,0,1))):.4f} SQO={sqo(a):.6f}')
    print('\nFull-sky joint simulation of two alignment statistics')
    rng = np.random.default_rng(args.seed)
    both = []
    for _ in range(args.sims):
        a = np.zeros(hp.Alm.getsize(3), complex)
        for ell in (2,3):
            a[hp.Alm.getidx(3,ell,0)] = rng.normal()
            for m in range(1,ell+1):
                a[hp.Alm.getidx(3,ell,m)] = (rng.normal()+1j*rng.normal())/np.sqrt(2)
        both.append((axes(a),sqo(a)))
    both = np.array(both)
    print(f'seed={args.seed} N={args.sims}; fraction c>=0.99 = {np.mean(both[:,0]>=.99):.6f}; isotropic exact 0.01')
    sim_sq = references[0]
    sorted_sq = np.sort(sim_sq)
    # Form the integer exceedance counts first so ties have identical rounding.
    null_ps = (len(sorted_sq)-np.searchsorted(sorted_sq, both[:,1], side='left'))/len(sorted_sq)
    for i,name in enumerate(NAMES):
        c,s,_ = observed[0,i]
        pa = 1-c
        ps = np.mean(sim_sq >= s)
        # Empirical CDF is evaluated on an independent published null sample.
        # Taking the smaller one-sided p corresponds to trying both tests.
        threshold = min(pa, ps)
        k = int(np.count_nonzero(np.minimum(1-both[:,0],null_ps)<=threshold))
        lo,hi = interval(k,args.sims)
        print(f'{name:9s} axis_p={100*pa:.4f}% SQO_p_reference={100*ps:.4f}% chosen_min={100*threshold:.4f}% two_test_P={100*k/args.sims:.4f}% 95%CI=[{100*lo:.4f},{100*hi:.4f}]% count={k}')

    print('\nExchangeable two-statistic rank calibration (one observed sky plus simulations)')
    for i, name in enumerate(NAMES):
        c, s, _ = observed[0, i]
        full = np.vstack(((c, s), both))
        ranks = []
        for values in full.T:
            ranks.append(len(values) - np.searchsorted(np.sort(values), values, side='left'))
        best = np.minimum(*ranks)
        hits = np.count_nonzero(best <= best[0])
        assert best[0] <= hits <= 2 * best[0]
        print(f'{name:9s} ranks=({ranks[0][0]},{ranks[1][0]}) joint={hits}/{len(best)} p={100*hits/len(best):.5f}%')

if __name__ == '__main__':
    main()
