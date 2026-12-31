#!/usr/bin/env python3
"""Retrospective conditional forecast using three pre-2010 envelope samples."""
import argparse
import json
from pathlib import Path

import numpy as np

import adversarial as model
import analyze

CONDITIONS = np.array([1996., 2001., 2006.])


def complex_covariance(cov, steps):
    return np.where(steps >= 0, cov[np.abs(steps)], cov[np.abs(steps)].conj())


def run(q, count, seed):
    time, motion, _ = analyze.read_c01()
    t, z, train, target, cut, rms = model.context(time, motion, 8., .848)
    observed_indices = np.array([np.argmin(abs(t - year)) for year in CONDITIONS])
    assert np.allclose(t[observed_indices], CONDITIONS)
    assert max(t[observed_indices]) + 4 <= 2010
    raw = time[(time >= 1992. - 1e-7) & (time <= 2026.9 + 1e-7)]
    half = round(4 / model.DT)
    t_sim = raw[half:-half]
    cond_i = np.array([np.argmin(abs(t_sim - year)) for year in CONDITIONS])
    target_i = np.flatnonzero((t_sim >= model.START - 1e-7) & (t_sim <= model.END + 1e-7))
    assert np.allclose(t_sim[cond_i], CONDITIONS) and np.allclose(t_sim[target_i], t[target])
    cond_steps = np.rint((CONDITIONS[:, None] - CONDITIONS[None, :]) / model.DT).astype(int)
    target_steps = np.rint((t_sim[target_i, None] - CONDITIONS[None, :]) / model.DT).astype(int)
    covariance = model.covariance_lags(8., .848, q, 1., int(target_steps.max()))
    C = complex_covariance(covariance, cond_steps)
    K = complex_covariance(covariance, target_steps)
    gain = np.linalg.solve(C, K.conj().T).conj().T
    assert np.max(abs(gain @ C - K)) < 1e-12
    scale = rms / np.sqrt(covariance[0].real)
    condition_values = z[observed_indices]
    obs_min = float(np.min(abs(z[target])))
    hits = np.zeros(4, dtype=int)
    minima = []
    rng = np.random.default_rng(seed)
    for start in range(0, count, 200):
        size = min(200, count - start)
        raw_data = model.trajectories(raw, q, 1., .848, scale, size, rng)
        _, sim = analyze.envelope(raw, raw_data, 8., .848)
        adjusted = sim[:, target_i] + (condition_values - sim[:, cond_i]) @ gain.T
        minimum = np.min(abs(adjusted), axis=1)
        hits += [np.count_nonzero(minimum <= limit)
                 for limit in (.1*rms, .2*rms, .3*rms, obs_min)]
        minima.extend(minimum.tolist())
    return {'Q': q, 'forcing_correlation_years': 1., 'seed': seed,
            'conditioning_centers': CONDITIONS.tolist(),
            'conditioning_values_mas': [[float(v.real), float(v.imag)] for v in condition_values],
            'training_rms_mas': float(rms), 'holdout_centers': [model.START, model.END],
            'observed_minimum_mas': obs_min, 'conditioning_covariance_condition_number': float(np.linalg.cond(C)),
            'thresholds': {str(f): model.binomial(int(hits[i]), count) for i, f in enumerate((.1,.2,.3))},
            'observed_depth_tail_posthoc': model.binomial(int(hits[-1]), count),
            'conditional_minimum_quantiles_mas_5_50_95': np.percentile(minima, [5,50,95]).tolist()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--simulations', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=9291269)
    parser.add_argument('--output', default='results/history-sensitivity.json')
    args = parser.parse_args()
    report = {'description': 'Three exact pre-2010 filtered coefficients; retrospective; not full-history conditioning.',
              'settings': {}}
    for i, q in enumerate((50, 127, 179)):
        report['settings'][f'Q{q}'] = run(q, args.simulations, args.seed + 1000*i)
        print(f'Completed Q={q}', flush=True)
    Path(args.output).write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
