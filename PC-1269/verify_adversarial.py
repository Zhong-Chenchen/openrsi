#!/usr/bin/env python3
"""Independent dense-Gaussian check of the conditional event calculation."""
import json

import numpy as np
from scipy.linalg import solve_discrete_lyapunov

import adversarial
import analyze


def design(time, center, width, frequency):
    chosen = abs(time - center) <= width / 2 + 1e-7
    u = time[chosen] - center
    root = np.sqrt(np.hanning(len(u)))
    c = np.exp(2j * np.pi * frequency * u)
    a = np.exp(2j * np.pi * u)
    matrix = np.column_stack((np.ones(len(u)), u, u*u, c, c.conj(), a, a.conj()))
    return chosen, u, root, matrix


def direct(time, motion, center, width, frequency):
    chosen, u, root, matrix = design(time, center, width, frequency)
    coefficient = np.linalg.lstsq(matrix * root[:, None], motion[chosen] * root, rcond=None)[0][3]
    return coefficient * np.exp(-2j * np.pi * frequency * center)


def main():
    report = json.load(open('results/adversarial.json'))
    case = report['settings']['8y_0.848cpy_Q127_Tf1y']
    time, motion, _ = analyze.read_c01()
    t, extracted = analyze.envelope(time, motion, 8., .848)
    for center in (1926.6, 2006., 2017.75, 2021.5):
        j = np.argmin(abs(t - center))
        error = abs(direct(time, motion, center, 8., .848) - extracted[j])
        assert error < 2e-8, (center, error)
        print(f'PASS independent direct weighted least squares center={center:g} error={error:.3g}')
    assert all(case['training_centers'][1] + case['width_years']/2 <= 2010 + 1e-7
               and case['holdout_centers'][0] - case['width_years']/2 >= 2010 - 1e-7
               for case in report['settings'].values())
    print('PASS training raw support ends by 2010 and target raw support starts at or after 2010')
    case = report['settings']['8y_0.848cpy_Q127_Tf1y']
    frequency, q, tf = .848, 127, 1.
    chosen, u, root, matrix = design(time, 2006., 8., frequency)
    coefficients = np.linalg.lstsq(matrix * root[:, None], np.diag(root), rcond=None)[0][3]
    w = coefficients * np.exp(2j * np.pi * frequency * u)
    # Construct covariance from an independently calculated state-space Lyapunov
    # solution and a direct double sum over filter weights, not FFT/convolution.
    rho = np.exp(-np.pi * frequency * .05 / q)
    a = np.exp(-.05 / tf)
    transition = np.array([[rho, 1-rho], [0., a]])
    stationary = solve_discrete_lyapunov(transition, np.diag([0., 1-a*a]))
    outer = np.outer(w, w.conj())
    delta = np.arange(len(w))[:, None] - np.arange(len(w))[None, :]
    end_offset = round((2021.5 - 2006.) / .05)
    gammas = []
    power = np.eye(2)
    for k in range(end_offset + len(w)):
        gammas.append((power @ stationary)[0, 0])
        power = power @ transition
    gammas = np.asarray(gammas)
    covariance = np.array([np.sum(outer * gammas[np.abs(k + delta)])
                           for k in range(end_offset + 1)])
    reference_cov = adversarial.covariance_lags(8., frequency, q, tf, end_offset)
    covariance_error = np.max(abs(covariance-reference_cov))
    assert covariance_error < 1e-12, covariance_error
    assert abs(covariance[0].real - analyze.filtered_variance(q, tf)) < 1e-12
    print(f'PASS direct double-sum covariance versus convolution, max error={covariance_error:.3g}')
    print(f'PASS separately implemented original filtered variance={covariance[0].real:.12g}')

    target = np.flatnonzero((t >= 2015.-1e-7) & (t <= 2021.5+1e-7))
    sample_delta = np.arange(len(target))
    d = sample_delta[:, None] - sample_delta[None, :]
    covariance_targets = np.where(d >= 0, covariance[abs(d)], covariance[abs(d)].conj())
    offsets = np.rint((t[target] - 2006.) / .05).astype(int)
    g = covariance[offsets]
    variance = covariance[0].real
    cut_value = direct(time, motion, 2006., 8., frequency)
    training = (t >= 1905.-1e-7) & (t <= 2006.+1e-7)
    rms = np.sqrt(np.mean(abs(extracted[training])**2))
    assert abs(rms - case['training_rms_mas']) < 1e-10
    obs_min = np.min(abs(extracted[target]))
    assert abs(obs_min - case['observed_minimum']['mas']) < 1e-10
    conditional_mean = g / variance * cut_value
    conditional_cov = (covariance_targets - np.outer(g, g.conj()) / variance) * rms*rms / variance
    conditional_cov = (conditional_cov + conditional_cov.conj().T)/2
    eigenvalues, vectors = np.linalg.eigh(conditional_cov)
    assert eigenvalues.min() > -1e-8, eigenvalues.min()
    L = vectors * np.sqrt(np.maximum(eigenvalues, 0))
    seed, samples = 8359269, 20000
    rng = np.random.default_rng(seed)
    thresholds = [0.1*rms, 0.2*rms, 0.3*rms, obs_min]
    counts = np.zeros(len(thresholds), dtype=int)
    for start in range(0, samples, 2000):
        n = min(2000, samples-start)
        random = (rng.standard_normal((n, len(target))) +
                  1j*rng.standard_normal((n, len(target)))) / np.sqrt(2)
        values = conditional_mean + random @ L.T
        minimum = np.min(abs(values), axis=1)
        counts += [np.count_nonzero(minimum <= threshold) for threshold in thresholds]
    references = [case['thresholds'][str(f)]['conditional_probability'] for f in (.1,.2,.3)]
    references.append(case['observed_depth_tail_posthoc'])
    print(f'Independent dense-Gaussian sampler seed={seed}, samples={samples}, target samples={len(target)}')
    print(f'Conditional covariance minimum eigenvalue={eigenvalues.min():.6g}')
    for label, count, ref in zip(('0.1 RMS', '0.2 RMS', '0.3 RMS', 'observed depth (post hoc)'),
                                  counts, references):
        p, p0 = count/samples, ref['fraction']
        se = np.sqrt(p*(1-p)/samples + p0*(1-p0)/ref['n'])
        assert abs(p-p0) <= 5*se + .002, (label, p, p0, se)
        print(f'PASS {label}: independent={count}/{samples}={p:.6f}, '
              f'path_sampler={ref["count"]}/{ref["n"]}={p0:.6f}, combined_se={se:.6f}')
    print('PASS independent numerical cross-check completed; there is no official checker')


if __name__ == '__main__':
    main()
