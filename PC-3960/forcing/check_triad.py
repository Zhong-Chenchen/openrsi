#!/usr/bin/env python3
"""Independently compare finite integer triad sums with a pseudospectral RHS."""
import numpy as np
from scipy.fft import fftn, ifftn
from triad import triad_groups


def grid(n):
    w = np.rint(np.fft.fftfreq(n)*n).astype(int)
    return np.array(np.meshgrid(w, w, w, indexing='ij'))


def random_solenoidal(n, seed):
    rng = np.random.default_rng(seed)
    u = fftn(rng.normal(size=(3, n, n, n)), axes=(1,2,3), norm='forward')
    k = grid(n)
    k2 = np.sum(k*k, axis=0)
    denom = np.where(k2, k2, 1)
    u -= k*np.sum(k*u, axis=0)/denom
    keep = np.all(abs(k) < n/3, axis=0) & (k2 > 0)
    return u*keep


def direct_fft_rhs(u):
    n = u.shape[1]
    k = grid(n)
    physical = ifftn(u, axes=(1,2,3), norm='forward')
    conv = np.zeros_like(physical)
    for j in range(3):
        derivative = ifftn(1j*k[j]*u, axes=(1,2,3), norm='forward')
        conv += physical[j]*derivative
    conv = -fftn(conv, axes=(1,2,3), norm='forward')
    k2 = np.sum(k*k, axis=0)
    conv -= k*np.sum(k*conv, axis=0)/np.where(k2, k2, 1)
    return conv


def run(n, kf, seed):
    u = random_solenoidal(n, seed)
    targets = np.array([(1,0,0),(0,1,0),(0,0,1)])
    result = triad_groups(u, kf, targets, source_helicity=True)
    fft_rhs = direct_fft_rhs(u)
    expected = np.array([fft_rhs[(slice(None),)+tuple(k)] for k in targets])
    diff = np.max(abs(expected-result['total']))
    scale = np.max(abs(expected))
    helicity_diff = np.max(abs(result['groups']-result['helical'][-1]-result['helical'][1]))
    source_diff = np.max(abs(result['groups']-result['source_helicity'].sum(axis=(2,3))))
    cross_diff = np.max(abs(result['cross'].sum(axis=(1,2))
                            - np.sum(abs(result['total'])**2, axis=1)))
    helical_cross_diff = max(np.max(abs(result['helical_cross'][s].sum(axis=(1,2))
                                       - np.sum(abs(result['helical'][s].sum(axis=1))**2, axis=1)))
                              for s in (-1,1))
    # A synthetic nonzero target force is deliberate: it tests the general
    # API's projected forcing column, not the six-mode ABC/CBA experiment.
    viscosity = 0.075
    full = triad_groups(u,kf,targets,nu=viscosity,force_hat=0.02*u)
    uk = np.array([u[(slice(None),)+tuple(k)] for k in targets])
    full_expected = expected-viscosity*np.sum(targets**2,axis=1)[:,None]*uk+0.02*uk
    full_diff = np.max(abs(full['rhs_total']-full_expected))
    full_cross_diff = np.max(abs(full['rhs_cross'].sum(axis=(1,2))
                                 -np.sum(abs(full['rhs_total'])**2,axis=1)))
    divergence = np.max(abs(np.einsum('td,tad->ta', targets, result['groups'])))
    ff = np.max(abs(result['groups'][:,result['labels'].index('FF')]))
    lf = np.max(abs(result['groups'][:,result['labels'].index('LF')]))
    negative = triad_groups(u, kf, -targets)
    conjugacy_diff = np.max(abs(negative['groups']-result['groups'].conj()))
    helical_conjugacy_diff = max(np.max(abs(negative['helical'][s]
                                       - result['helical'][s].conj())) for s in (-1,1))
    # A single arbitrary phase per forced axis is a physical spatial shift,
    # when the initial field is shifted by the same amount.
    shift = np.array((0.21,-0.13,0.09))
    kgrid = grid(n)
    shifted_u = u*np.exp(1j*np.einsum('i,ixyz->xyz',shift,kgrid))
    shifted = triad_groups(shifted_u, kf, targets)
    phases = np.exp(1j*(targets @ shift))
    translation_diff = np.max(abs(shifted['groups'] - result['groups']*phases[:,None,None]))
    translation_cross_diff = np.max(abs(shifted['cross']-result['cross']))
    print('N=%d kf=%d seed=%d retained=abs(k_i)<N/3 targets=%s' %
          (n,kf,seed,targets.tolist()))
    print(' FFT_vs_direct_max_abs=%.4e relative=%.4e' % (diff,diff/scale))
    print(' target_helicity_reconstruction=%.4e source_helicity_reconstruction=%.4e' %
          (helicity_diff,source_diff))
    print(' cross_closure=%.4e helical_cross_closure=%.4e' % (cross_diff,helical_cross_diff))
    print(' full_rhs_with_viscosity_and_synthetic_force=%.4e full_cross_closure=%.4e' %
          (full_diff,full_cross_diff))
    print(' divergence_max=%.4e double_forced_max=%.4e low_forced_max=%.4e' %
          (divergence,ff,lf))
    print(' conjugacy=%.4e helical_conjugacy=%.4e' % (conjugacy_diff,helical_conjugacy_diff))
    print(' translated_group_covariance=%.4e translated_cross_invariance=%.4e' %
          (translation_diff,translation_cross_diff))
    norms = np.sum(abs(result['groups'])**2,axis=2).mean(axis=0)
    total = np.mean(np.sum(abs(result['total'])**2,axis=1))
    print(' random-field mean group norms:', ' '.join('%s=%.6g' % (lab,val)
                                                     for lab,val in zip(result['labels'],norms)))
    print(' random-field total=%.6g diagonal_sum=%.6g signed_interference=%.6g' %
          (total,norms.sum(),total-norms.sum()))
    assert diff/scale < 2e-12
    assert helicity_diff < 1e-13 and source_diff < 1e-13
    assert cross_diff < 1e-13 and helical_cross_diff < 1e-13
    assert full_diff < 1e-13 and full_cross_diff < 1e-13
    assert divergence < 1e-13 and ff < 1e-13 and lf < 1e-13
    assert conjugacy_diff < 1e-13 and helical_conjugacy_diff < 1e-13
    assert translation_diff < 1e-13 and translation_cross_diff < 1e-13


if __name__ == '__main__':
    import scipy
    print('numpy=%s scipy=%s FFT norm=forward' % (np.__version__,scipy.__version__))
    run(24,4,3960001)
    run(30,6,3960002)
    print('ALL CHECKS PASS')
