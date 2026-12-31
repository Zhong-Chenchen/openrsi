#!/usr/bin/env python3
"""Independent multivariate Gaussian check of three-history conditioning."""
import json
import numpy as np
from scipy.linalg import solve_discrete_lyapunov

import analyze
from verify_adversarial import design, direct


def main():
    case = json.load(open('results/history-sensitivity.json'))['settings']['Q127']
    time, motion, _ = analyze.read_c01()
    t, extracted = analyze.envelope(time, motion, 8., .848)
    conditions = np.array([1996., 2001., 2006.])
    observations = np.array([direct(time, motion, center, 8., .848) for center in conditions])
    assert np.allclose(observations.real, np.array(case['conditioning_values_mas'])[:,0], atol=1e-8)
    assert np.allclose(observations.imag, np.array(case['conditioning_values_mas'])[:,1], atol=1e-8)
    _, u, root, matrix = design(time, 2006., 8., .848)
    weights = np.linalg.lstsq(matrix * root[:,None], np.diag(root), rcond=None)[0][3]
    w = weights * np.exp(2j * np.pi * .848 * u)
    rho, a = np.exp(-np.pi*.848*.05/127), np.exp(-.05)
    transition = np.array([[rho,1-rho],[0.,a]])
    stationary = solve_discrete_lyapunov(transition, np.diag([0.,1-a*a]))
    delta = np.arange(len(w))[:,None] - np.arange(len(w))[None,:]
    outer = np.outer(w, w.conj())
    maxlag = round((2021.5-1996.)/.05)
    gammas, power = [], np.eye(2)
    for i in range(maxlag + len(w)):
        gammas.append((power @ stationary)[0,0])
        power = power @ transition
    gammas = np.array(gammas)
    g = np.array([np.sum(outer * gammas[np.abs(i + delta)]) for i in range(maxlag + 1)])
    def covariance(left, right):
        steps = np.rint((left[:,None] - right[None,:])/.05).astype(int)
        return np.where(steps>=0, g[np.abs(steps)], g[np.abs(steps)].conj())
    target = (t >= 2015-1e-7) & (t <= 2021.5+1e-7)
    target_times = t[target]
    ccc = covariance(conditions, conditions)
    ctc = covariance(target_times, conditions)
    ctt = covariance(target_times, target_times)
    training = (t >= 1905-1e-7) & (t <= 2006+1e-7)
    rms = float(np.sqrt(np.mean(abs(extracted[training])**2)))
    mean = ctc @ np.linalg.solve(ccc, observations)
    cov = (ctt - ctc @ np.linalg.solve(ccc, ctc.conj().T)) * (rms*rms/g[0].real)
    cov = (cov + cov.conj().T)/2
    eigenvalues, vectors = np.linalg.eigh(cov)
    assert eigenvalues.min() > -1e-8, eigenvalues.min()
    factor = vectors * np.sqrt(np.maximum(eigenvalues, 0))
    samples, seed = 20000, 3231269
    rng = np.random.default_rng(seed)
    thresholds = [.1*rms, .2*rms, .3*rms, np.min(abs(extracted[target]))]
    counts = np.zeros(4,dtype=int)
    for start in range(0, samples, 2000):
        n = min(2000,samples-start)
        noise = (rng.standard_normal((n,len(target_times))) +
                 1j*rng.standard_normal((n,len(target_times)))) / np.sqrt(2)
        minimum = np.min(abs(mean + noise @ factor.T),axis=1)
        counts += [np.count_nonzero(minimum <= x) for x in thresholds]
    references = [case['thresholds'][str(x)] for x in (.1,.2,.3)] + [case['observed_depth_tail_posthoc']]
    print(f'Independent dense three-history sampler seed={seed}, samples={samples}, target samples={len(target_times)}')
    print(f'Conditioning covariance condition number={np.linalg.cond(ccc):.8g}; minimum eigenvalue={eigenvalues.min():.6g}')
    for label,k,ref in zip(('0.1 RMS','0.2 RMS','0.3 RMS','observed depth (post hoc)'),counts,references):
        p,p0=k/samples,ref['fraction']
        se=np.sqrt(p*(1-p)/samples+p0*(1-p0)/ref['n'])
        assert abs(p-p0)<5*se+.002, (label,p,p0,se)
        print(f'PASS {label}: independent={k}/{samples}={p:.6f}, '
              f'path_sampler={ref["count"]}/{ref["n"]}={p0:.6f}, combined_se={se:.6f}')
    print('PASS independent three-history numerical check; there is no official checker')


if __name__ == '__main__':
    main()
