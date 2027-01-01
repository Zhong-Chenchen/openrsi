#!/usr/bin/env python3
"""Generate real helical Gaussian fields and evaluate direct convolutions."""
import json
import numpy as np
from equilibrium import modes, parameters, projectors, predict


def check(K, Kr, samples=12000, batch=200, seed=3960001):
    E = 1.0
    k = np.array([1, 0, 0])
    p = modes(K)
    index = {tuple(x): i for i, x in enumerate(p)}
    # One complex draw for each pair (+k,-k) enforces a real physical field.
    pos = np.array([i for i, x in enumerate(p) if tuple(x) > (0, 0, 0)])
    neg = np.array([index[tuple(-p[i])] for i in pos])
    ik = index[tuple(k)]
    pairp = np.array([i for i, x in enumerate(p) if tuple(k-x) in index])
    pairq = np.array([index[tuple(k-p[i])] for i in pairp])
    alpha, _, H = parameters(K, E, Kr=Kr)
    r = np.linalg.norm(p, axis=1)
    P, J = projectors(p)
    vp, vm = 1/(alpha*(1-Kr*r/K)), 1/(alpha*(1+Kr*r/K))
    # A matrix square-root acting on an isotropic proper complex Gaussian.
    S = (np.sqrt(vp)[:, None, None]*(P+J)
         + np.sqrt(vm)[:, None, None]*(P-J))/2
    Pk, Jk = (x[0] for x in projectors(k))
    weights = [Pk, (Pk+Jk)/2, (Pk-Jk)/2]
    names = ['total', 'plus', 'minus']
    exact = predict(K, E, k, Kr=Kr)
    rng = np.random.default_rng(seed)
    sums = np.zeros((3, 4))
    total_e = total_h = 0.0
    for first in range(0, samples, batch):
        nb = min(batch, samples-first)
        gp = (rng.standard_normal((nb, len(pos), 3))
              + 1j*rng.standard_normal((nb, len(pos), 3)))/np.sqrt(2)
        g = np.empty((nb, len(p), 3), dtype=complex)
        g[:, pos] = gp
        g[:, neg] = gp.conjugate()
        u = np.einsum('mij,bmj->bmi', S, g, optimize=True)
        # Unsymmetrized form of the incompressible Fourier-space RHS.
        b = np.einsum('a,bma,bmj->bj', k, u[:, pairp], u[:, pairq], optimize=True)
        du = -1j*np.einsum('ij,bj->bi', Pk, b, optimize=True)
        uk = u[:, ik]
        for i, W in enumerate(weights):
            u2 = np.einsum('bi,ij,bj->b', uk.conjugate(), W, uk, optimize=True).real
            d2 = np.einsum('bi,ij,bj->b', du.conjugate(), W, du, optimize=True).real
            sums[i] += [sum(u2), sum(u2*u2), sum(d2), sum(d2*d2)]
        total_e += np.sum(np.abs(u)**2)/2
        Ju = np.einsum('mij,bmj->bmi', J, u, optimize=True)
        total_h += np.einsum('bmi,bmi,m->', u.conjugate(), Ju, r, optimize=True).real/2
    result = {'K': K, 'Kr': Kr, 'seed': seed, 'samples': samples,
              'ensemble_energy': total_e/samples, 'ensemble_helicity': total_h/samples,
              'target_energy': E, 'target_helicity': H, 'channels': {}}
    for i, name in enumerate(names):
        u, u2, d, d2 = sums[i]/samples
        use = np.sqrt(max(0, u2-u*u)/samples)
        dse = np.sqrt(max(0, d2-d*d)/samples)
        target = exact['channels'][name]
        result['channels'][name] = {'u2_mean': u, 'u2_se': use, 'u2_exact': target['u2'],
                                    'u2_z': (u-target['u2'])/use,
                                    'd2_mean': d, 'd2_se': dse, 'd2_exact': target['d2'],
                                    'd2_z': (d-target['d2'])/dse,
                                    'tau_estimate': np.sqrt(u/d), 'tau_exact': target['tau']}
    return result


if __name__ == '__main__':
    data = [check(4, 0.0, seed=3960001), check(4, 0.7, seed=3960002)]
    print(json.dumps(data, indent=2, sort_keys=True))
    assert max(abs(c['u2_z']) for r in data for c in r['channels'].values()) < 6
    assert max(abs(c['d2_z']) for r in data for c in r['channels'].values()) < 6
