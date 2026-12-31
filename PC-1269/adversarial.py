#!/usr/bin/env python3
"""Retrospective holdout and training-spectrum diagnostics for PC-1269.

The base oscillator and extraction are in analyze.py.  This extension never uses
raw post-2010 data for scale, threshold or conditioning.  It is a hindsight
exercise, not a claim that the test was registered before the real event.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import solve_discrete_lyapunov
from scipy.signal import correlate
from scipy.stats import beta

import analyze

DT = analyze.DT
CUT = 2010.0
START = 2015.0
END = 2021.5
TRAIN_START = 1905.0
FRACTIONS = (0.1, 0.2, 0.3)


def moments(q, forcing_years, frequency):
    rho = np.exp(-np.pi * frequency * DT / q)
    a = np.exp(-DT / forcing_years)
    matrix = np.array([[rho, 1 - rho], [0, a]])
    cov = solve_discrete_lyapunov(matrix, np.diag([0., 1 - a * a]))
    return rho, a, matrix, cov


def covariance_lags(width, frequency, q, forcing_years, maxlag):
    """E[z(t+k)conj(z(t))] for the extracted, unscaled oscillator."""
    half, u, weights = analyze.kernel(width, frequency)
    w = weights * np.exp(2j * np.pi * frequency * u)
    _, _, transition, stationary = moments(q, forcing_years, frequency)
    scalar = np.empty(maxlag + 2 * half + 1)
    power = np.eye(2)
    for k in range(len(scalar)):
        scalar[k] = (power @ stationary)[0, 0]
        power = power @ transition
    offset = np.arange(-2 * half, 2 * half + 1)
    weight_corr = correlate(w, w, mode='full', method='direct')
    result = np.array([np.dot(weight_corr, scalar[np.abs(k + offset)])
                       for k in range(maxlag + 1)])
    assert abs(result[0].imag) < 1e-12 and result[0].real > 0
    return result


def normal(rng, count):
    return (rng.standard_normal(count) + 1j * rng.standard_normal(count)) / np.sqrt(2)


def trajectories(time, q, forcing_years, frequency, scale, count, rng):
    rho, a, _, stationary = moments(q, forcing_years, frequency)
    v, cross = stationary[0, 0], stationary[0, 1]
    force = normal(rng, count)
    state = cross * force + np.sqrt(v - cross * cross) * normal(rng, count)
    values = np.empty((count, len(time)), dtype=complex)
    carrier = np.exp(2j * np.pi * frequency * time)
    for j in range(len(time)):
        values[:, j] = scale * state * carrier[j]
        state = rho * state + (1 - rho) * force
        force = a * force + np.sqrt(1 - a * a) * normal(rng, count)
    return values


def binomial(k, n):
    lo = 0.0 if k == 0 else beta.ppf(.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(.975, k + 1, n - k)
    return {'count': int(k), 'n': int(n), 'fraction': float(k / n),
            'mc_95_interval': [float(lo), float(hi)]}


def context(time, motion, width, frequency):
    t, z = analyze.envelope(time, motion, width, frequency)
    edge = CUT - width / 2
    train = (t >= TRAIN_START - 1e-7) & (t <= edge + 1e-7)
    target = (t >= START - 1e-7) & (t <= END + 1e-7)
    cut_index = np.argmin(abs(t - edge))
    assert abs(t[cut_index] - edge) < 1e-7
    assert t[train][-1] + width / 2 <= CUT + 1e-7
    assert t[target][0] - width / 2 >= CUT - 1e-7
    rms = float(np.sqrt(np.mean(abs(z[train]) ** 2)))
    return t, z, train, target, cut_index, rms


def conditional_run(time, motion, width, frequency, q, forcing_years, count, seed):
    t, z, train, target, cut_index, rms = context(time, motion, width, frequency)
    raw = time[(time >= 2000 - 1e-7) & (time <= 2026.9 + 1e-7)]
    synthetic_t = raw[round(width / (2 * DT)):-round(width / (2 * DT))]
    cut_idx = np.argmin(abs(synthetic_t - t[cut_index]))
    target_idx = np.flatnonzero((synthetic_t >= START - 1e-7) &
                                (synthetic_t <= END + 1e-7))
    assert abs(synthetic_t[cut_idx] - t[cut_index]) < 1e-7
    assert np.allclose(synthetic_t[target_idx], t[target])
    offsets = np.rint((synthetic_t[target_idx] - synthetic_t[cut_idx]) / DT).astype(int)
    cov = covariance_lags(width, frequency, q, forcing_years, int(offsets.max()))
    variance = cov[0].real
    scale = rms / np.sqrt(variance)
    gain = cov[offsets] / variance
    obs_min_index = np.argmin(abs(z[target]))
    obs_t = t[target][obs_min_index]
    obs_min = abs(z[target][obs_min_index])
    cut_value = z[cut_index]
    hits = np.zeros(len(FRACTIONS), int)
    posthoc_hits = 0
    draws = []
    rng = np.random.default_rng(seed)
    for start in range(0, count, 200):
        size = min(200, count - start)
        raw_data = trajectories(raw, q, forcing_years, frequency, scale, size, rng)
        _, sim = analyze.envelope(raw, raw_data, width, frequency)
        adjusted = sim[:, target_idx] + (cut_value - sim[:, cut_idx])[:, None] * gain[None, :]
        minimum = np.min(abs(adjusted), axis=1)
        hits += [int(np.count_nonzero(minimum <= fraction * rms)) for fraction in FRACTIONS]
        posthoc_hits += int(np.count_nonzero(minimum <= obs_min))
        draws.extend(minimum.tolist())
    return {
        'width_years': width, 'frequency_cpy': frequency, 'Q': q,
        'forcing_correlation_years': forcing_years, 'seed': seed,
        'training_centers': [float(t[train][0]), float(t[train][-1])],
        'conditioning_center': float(t[cut_index]),
        'conditioning_value_mas': [float(cut_value.real), float(cut_value.imag)],
        'training_rms_mas': rms, 'filtered_variance_per_unit_force': float(variance),
        'holdout_centers': [float(t[target][0]), float(t[target][-1])],
        'observed_minimum': {'year': float(obs_t), 'mas': float(obs_min),
                             'ratio_to_training_rms': float(obs_min / rms)},
        'thresholds': {str(f): {'mas': float(f * rms), 'observed_hit': bool(obs_min <= f * rms),
                                'conditional_probability': binomial(int(hits[j]), count)}
                       for j, f in enumerate(FRACTIONS)},
        'observed_depth_tail_posthoc': binomial(posthoc_hits, count),
        'conditional_minimum_quantiles_mas_5_50_95':
            [float(x) for x in np.percentile(draws, [5, 50, 95])]
    }


def autocorrs(z, lag_samples):
    denom = np.mean(abs(z) ** 2, axis=-1)
    return np.array([np.mean(z[..., k:] * z[..., :-k].conj(), axis=-1) / denom
                     for k in lag_samples]).T


def spectrum_diagnostic(time, motion, count, seed):
    width, freq, q, forcing_years = 8., .848, 127, 1.
    t, z, train, _, _, rms = context(time, motion, width, freq)
    lags_years = [1, 5, 10, 20]
    lag_samples = [round(x / DT) for x in lags_years]
    cov = covariance_lags(width, freq, q, forcing_years, max(lag_samples))
    theory = cov[lag_samples] / cov[0].real
    actual = autocorrs(z[train], lag_samples)
    observed_score = float(np.max(abs(actual - theory)))
    raw = time[time <= CUT + 1e-7]
    rng = np.random.default_rng(seed)
    all_corr, scores = [], []
    for start in range(0, count, 200):
        size = min(200, count - start)
        raw_data = trajectories(raw, q, forcing_years, freq, 1., size, rng)
        sim_t, extracted = analyze.envelope(raw, raw_data, width, freq)
        sim_train = (sim_t >= TRAIN_START - 1e-7) & (sim_t <= CUT - width/2 + 1e-7)
        assert np.allclose(sim_t[sim_train], t[train])
        corr = autocorrs(extracted[:, sim_train], lag_samples)
        all_corr.append(corr)
        scores.extend(np.max(abs(corr - theory[None, :]), axis=1).tolist())
    all_corr = np.concatenate(all_corr)
    exceed = int(np.count_nonzero(np.asarray(scores) >= observed_score))
    return {
        'seed': seed, 'n': count, 'training_only_raw_through': CUT,
        'Q': q, 'forcing_correlation_years': forcing_years,
        'lag_years': lags_years,
        'theoretical_real_imag': [[float(v.real), float(v.imag)] for v in theory],
        'observed_real_imag': [[float(v.real), float(v.imag)] for v in actual],
        'simulated_real_5_50_95': np.percentile(all_corr.real, [5, 50, 95], axis=0).T.tolist(),
        'simulated_imag_5_50_95': np.percentile(all_corr.imag, [5, 50, 95], axis=0).T.tolist(),
        'max_complex_deviation_observed': observed_score,
        'max_complex_deviation_model_exceedance': binomial(exceed, count),
        'simulated_max_deviation_5_50_95': np.percentile(scores, [5, 50, 95]).tolist()
    }


def phase_sensitivity(time, motion):
    output = {}
    for width in (6., 8., 10.):
        for frequency in (.840, .848, .856):
            t, z = analyze.envelope(time, motion, width, frequency)
            events = {}
            for name, low, high in [('1920s', 1915, 1945), ('modern', 2011, 2021.5)]:
                subset = np.flatnonzero((t >= low) & (t <= high))
                j = subset[np.argmin(abs(z[subset]))]
                phases = {}
                for years in (2, 3, 4, 5):
                    k = round(years / DT)
                    if j >= k and j + k < len(t):
                        phases[str(years)] = float(np.angle(z[j+k] * z[j-k].conj(), deg=True))
                events[name] = {'year': float(t[j]), 'amplitude_mas': float(abs(z[j])),
                                'phase_by_half_span_years': phases}
            output[f'{width:g}y_{frequency:.3f}cpy'] = events
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--simulations', type=int, default=5000)
    parser.add_argument('--spectrum-simulations', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=126901)
    args = parser.parse_args()
    time, motion, _ = analyze.read_c01()
    settings = [(width, freq, 127, 1.) for width in (6., 8., 10.)
                for freq in (.840, .848, .856)]
    settings += [(8., .848, 50, 1.), (8., .848, 179, 1.),
                 (8., .848, 127, .25), (8., .848, 127, 3.)]
    report = {'description': 'Retrospective pseudo-prospective conditional simulation; no causal attribution.',
              'cut_raw_data_year': CUT, 'train_center_start': TRAIN_START,
              'holdout_centers': [START, END], 'threshold_fractions': list(FRACTIONS),
              'simulation_count': args.simulations, 'base_seed': args.seed, 'settings': {}}
    for index, (width, freq, q, forcing) in enumerate(settings):
        key = f'{width:g}y_{freq:.3f}cpy_Q{q}_Tf{forcing:g}y'
        report['settings'][key] = conditional_run(time, motion, width, freq, q, forcing,
                                                  args.simulations, args.seed + 1000 * index)
        print(f'Completed {key}', flush=True)
    report['phase_sensitivity'] = phase_sensitivity(time, motion)
    report['training_spectrum'] = spectrum_diagnostic(time, motion, args.spectrum_simulations,
                                                      args.seed + 20200)
    Path('results').mkdir(exist_ok=True)
    with open('results/adversarial.json', 'w') as output:
        json.dump(report, output, indent=2)
        output.write('\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
