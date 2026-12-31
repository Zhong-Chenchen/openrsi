#!/usr/bin/env python3
"""Independently sample the finite-speed mixing obstruction in the free special case."""
import numpy as np

rng = np.random.default_rng(7403)
nrep = 16384
v, omega, h = .2, .2, .05
for n in (2000, 8000):
    rho = 20.
    L = np.sqrt(n/rho)
    t = L/(8*v)
    nsteps = round(t/h)
    assert abs(t-nsteps*h) < 1e-12
    theta = rng.uniform(-np.pi, np.pi, nrep)
    x = np.zeros(nrep)
    for _ in range(nsteps):
        x += v*h*np.cos(theta)
        theta += omega*h+np.sqrt(2*h)*rng.standard_normal(nrep)
    if np.max(np.abs(x)) > v*t+1e-12:
        raise AssertionError('finite-speed support violated')
    # Translation of the identical free trajectories by L/2 gives a second
    # law supported in a disjoint arc; translation uniformity is checked
    # against an independent sample of the exact g=0 stationary x marginal.
    arc = v*t
    periodic_dist = lambda z: np.abs((z+L/2) % L-L/2)
    first = np.mean(periodic_dist(x) <= arc)
    second = np.mean(periodic_dist(x+L/2) <= arc)
    uniform = rng.uniform(0, L, nrep)
    observed = np.mean(periodic_dist(uniform) <= arc)
    expected = 2*arc/L
    se = np.sqrt(expected*(1-expected)/nrep)
    z = (observed-expected)/se
    if first != 1 or second != 0 or abs(z) > 5:
        raise AssertionError('support or independent uniform marginal check failed')
    print(f'N_at_rho20={n} L={L:g} t={t:g} h={h:g} independent_tagged_paths={nrep} '
          f'P_start0(A)={first:g} P_start_Lover2(A)={second:g} '
          f'uniform_A={observed:.8f} exact_uniform_A={expected:.8f} z={z:.3f} '
          f'TV_lower_bound={1-expected:.8f}')
print('PASS free special case; the proof itself covers interacting disk torques')
