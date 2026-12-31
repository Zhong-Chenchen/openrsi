#!/usr/bin/env python3
"""Reproduce the Chandler-wobble observational and stochastic analyses."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve, find_peaks
from scipy.stats import beta

DATA = Path('data')
RESULTS = Path('results')
DT = 0.05
FREQUENCY = 0.848
WINDOW = 8.0
PHASE_LAG = 4.0


def read_c01():
    values = np.loadtxt(DATA / 'c01.dat')
    time = values[:, 0]
    motion = 1000 * (values[:, 1] - 1j * values[:, 3])
    errors = 1000 * values[:, [2, 4]]
    if not np.allclose(np.diff(time), DT, atol=1e-8):
        raise ValueError('C01 samples are not spaced by 0.05 years')
    return time, motion, errors


def kernel(width=WINDOW, frequency=FREQUENCY):
    half = round(width / (2 * DT))
    relative_time = np.arange(-half, half + 1) * DT
    root_weight = np.sqrt(np.hanning(len(relative_time)))
    annual = np.exp(2j * np.pi * relative_time)
    chandler = np.exp(2j * np.pi * frequency * relative_time)
    design = np.column_stack((np.ones(len(relative_time)), relative_time,
                              relative_time ** 2, chandler, chandler.conj(),
                              annual, annual.conj()))
    matrix = np.linalg.pinv(design * root_weight[:, None]) * root_weight[None, :]
    return half, relative_time, matrix[3]


def envelope(time, motion, width=WINDOW, frequency=FREQUENCY):
    half, _, weights = kernel(width, frequency)
    motion = np.asarray(motion)
    if motion.ndim == 1:
        filtered = np.convolve(motion, weights[::-1], mode='valid')
    else:
        filtered = fftconvolve(motion, weights[None, ::-1], mode='valid', axes=1)
    centered = time[half:-half]
    demodulated = filtered * np.exp(-2j * np.pi * frequency * centered)
    return centered, demodulated


def baseline(time, motion):
    result = {}
    for start, end in ((1923, 1929), (1985, 1991), (2015, 2021)):
        select = (time >= start) & (time <= end)
        u = time[select] - (start + end) / 2
        annual = np.exp(2j * np.pi * u)
        chandler = np.exp(2j * np.pi * FREQUENCY * u)
        design = np.column_stack((np.ones(len(u)), u, u * u, annual, annual.conj()))
        both = np.column_stack((design, chandler, chandler.conj()))
        rms = []
        coefficients = None
        for matrix in (design, both):
            coefficients = np.linalg.lstsq(matrix, motion[select], rcond=None)[0]
            rms.append(np.sqrt(np.mean(np.abs(motion[select] - matrix @ coefficients) ** 2)))
        result[str(start)] = {'end': end, 'rms_annual_mas': float(rms[0]),
                              'rms_annual_chandler_mas': float(rms[1]),
                              'cw_coefficient_mas': float(abs(coefficients[-2]))}
    return result


def event_at(time, series, first, last):
    lag = round(PHASE_LAG / DT)
    allowed = (time >= first) & (time <= last)
    allowed[:lag] = False
    allowed[-lag:] = False
    eligible = np.flatnonzero(allowed)
    index = eligible[np.argmin(np.abs(series[eligible]))]
    phase = np.angle(series[index + lag] * series[index - lag].conj(), deg=True)
    return {'year': float(time[index]), 'amplitude_mas': float(abs(series[index])),
            'phase_degrees': float(phase),
            'before_mas': float(abs(series[index - lag])),
            'after_mas': float(abs(series[index + lag]))}


def event_flags(time, series, first_event, second_event):
    """Scan all local minima and retain disjoint episodes separated by >=20 y."""
    lag = round(PHASE_LAG / DT)
    amp = np.abs(series)
    candidates = find_peaks(-amp)[0]
    candidates = candidates[(candidates >= lag) & (candidates < len(time) - lag)]
    if not len(candidates):
        return False, False, False, 0
    phase = np.abs(np.angle(series[candidates + lag] *
                            series[candidates - lag].conj(), deg=True))
    early = candidates[(amp[candidates] <= first_event['amplitude_mas']) &
                       (phase >= abs(first_event['phase_degrees']))]
    recent = candidates[(amp[candidates] <= second_event['amplitude_mas']) &
                        (phase >= abs(second_event['phase_degrees']))]
    any_pair = False
    target_pair = False
    threshold = first_event['amplitude_mas']
    below = amp <= threshold
    excursion = np.cumsum(below & ~np.r_[False, below[:-1]])
    recent_excursions = len(np.unique(excursion[recent]))
    for a in early:
        for b in recent:
            left, right = sorted((a, b))
            if time[right] - time[left] < 20:
                continue
            # Crossing the less stringent depth threshold separates excursions.
            if np.max(amp[left:right + 1]) <= threshold:
                continue
            any_pair = True
            if 1915 <= time[a] <= 1945 and 2011 <= time[b] <= 2022:
                target_pair = True
                break
        if target_pair:
            break
    return bool(len(early)), any_pair, target_pair, recent_excursions


def covariance(q, forcing_years):
    rho = np.exp(-2 * np.pi * FREQUENCY / (2 * q) * DT)
    a = np.exp(-DT / forcing_years)
    variance = (1 - rho) / (1 + rho) * (1 + rho * a) / (1 - rho * a)
    cross = a * (1 - rho) / (1 - rho * a)
    transition = np.array([[rho, 1 - rho], [0.0, a]])
    return rho, a, variance, cross, transition


def filtered_variance(q, forcing_years):
    half, u, weights = kernel()
    rho, a, variance, cross, transition = covariance(q, forcing_years)
    stationary = np.array([[variance, cross], [cross, 1.0]])
    autocov = []
    power = np.eye(2)
    for _ in range(2 * half + 1):
        autocov.append((power @ stationary)[0, 0])
        power = transition @ power
    index = np.abs(np.subtract.outer(np.arange(len(u)), np.arange(len(u))))
    matrix = np.asarray(autocov)[index]
    demodulated_weights = weights * np.exp(2j * np.pi * FREQUENCY * u)
    return float(np.real(demodulated_weights @ matrix @ demodulated_weights.conj()))


def complex_normal(rng, n):
    return (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2)


def simulate(time, q, forcing_years, observed_rms, count, seed, first_event, second_event):
    rng = np.random.default_rng(seed)
    rho, a, variance, cross, _ = covariance(q, forcing_years)
    model_variance = filtered_variance(q, forcing_years)
    scale = observed_rms / np.sqrt(model_variance)
    model_time = time[kernel()[0]:-kernel()[0]]
    counts = np.zeros(3, dtype=int)
    excursion_counts = []
    autocorr = []
    samples = 0
    carrier = np.exp(2j * np.pi * FREQUENCY * time)
    for start in range(0, count, 200):
        size = min(200, count - start)
        force = complex_normal(rng, size)
        z = cross * force + np.sqrt(max(variance - cross * cross, 0)) * complex_normal(rng, size)
        raw = np.empty((size, len(time)), dtype=complex)
        for j in range(len(time)):
            raw[:, j] = scale * z * carrier[j]
            z = rho * z + (1 - rho) * force
            force = a * force + np.sqrt(1 - a * a) * complex_normal(rng, size)
        _, filtered = envelope(time, raw)
        training = (model_time >= 1904) & (model_time < 2010)
        train = filtered[:, training]
        lag = round(5 / DT)
        numerator = np.mean(train[:, lag:] * train[:, :-lag].conj(), axis=1).real
        denominator = np.mean(abs(train) ** 2, axis=1)
        autocorr.extend((numerator / denominator).tolist())
        for series in filtered:
            early_flag, pair_flag, target_flag, excursions = event_flags(
                model_time, series, first_event, second_event)
            counts += (early_flag, pair_flag, target_flag)
            excursion_counts.append(excursions)
        samples += size
    output = {}
    for name, value in zip(('any_early_like', 'global_pair', 'specified_windows_pair'), counts):
        low = 0.0 if value == 0 else beta.ppf(.025, value, samples - value + 1)
        high = 1.0 if value == samples else beta.ppf(.975, value + 1, samples - value)
        output[name] = {'count': int(value), 'simulations': samples,
                        'fraction': float(value / samples), 'mc_95_ci': [float(low), float(high)]}
    output['sample_5yr_autocorr_median'] = float(np.median(autocorr))
    output['filter_variance_per_unit_force'] = model_variance
    lag = round(PHASE_LAG / DT)
    exposure_years = float(model_time[-lag - 1] - model_time[lag])
    rates = np.asarray(excursion_counts) * (100.0 / exposure_years)
    rate = float(np.mean(rates))
    margin = float(1.96 * np.std(rates, ddof=1) / np.sqrt(samples))
    output['recent_like_excursions_per_century'] = {
        'mean': rate, 'mc_95_ci': [max(0.0, rate - margin), rate + margin],
        'exposure_years_per_simulation': exposure_years}
    return output


def c04_comparison(time, motion, extracted_time, extracted):
    c04 = np.loadtxt(DATA / 'c04.txt')
    years = 1900 + (c04[:, 4] + 2400000.5 - 2415020.31352) / 365.242198781
    selected = (time >= years[0]) & (time <= years[-1])
    match_time = time[selected]
    match = 1000 * (np.interp(match_time, years, c04[:, 5]) -
                    1j * np.interp(match_time, years, c04[:, 6]))
    c04_time, c04_env = envelope(match_time, match)
    indices = np.searchsorted(extracted_time, c04_time)
    difference = extracted[indices] - c04_env
    return {'raw_complex_rms_mas': float(np.sqrt(np.mean(abs(motion[selected] - match) ** 2))),
            'envelope_complex_rms_mas': float(np.sqrt(np.mean(abs(difference) ** 2))),
            'interval': [float(c04_time[0]), float(c04_time[-1])]}


def noise_sensitivity(time, motion, errors, count, seed, correlation_years=0):
    rng = np.random.default_rng(seed)
    random = rng.standard_normal((count, len(time), 2))
    if correlation_years:
        rho = np.exp(-DT / correlation_years)
        for index in range(1, len(time)):
            random[:, index] = (rho * random[:, index - 1] +
                                np.sqrt(1 - rho * rho) * random[:, index])
    perturbation = errors[:, 0] * random[:, :, 0] - 1j * errors[:, 1] * random[:, :, 1]
    extracted_time, values = envelope(time, motion[None, :] + perturbation)
    early = [event_at(extracted_time, v, 1915, 1945) for v in values]
    recent = [event_at(extracted_time, v, 2011, 2022) for v in values]
    output = {'draws': count, 'correlation_years': correlation_years}
    for name, events in (('early', early), ('recent', recent)):
        for variable in ('amplitude_mas', 'phase_degrees'):
            sample = [event[variable] for event in events]
            output[f'{name}_{variable}_2.5_50_97.5'] = np.percentile(sample, [2.5, 50, 97.5]).tolist()
    return output


def annual_modulation_sensitivity(time):
    annual = np.exp(2j * np.pi * time)
    # A real six-to-seven-year modulation of annual amplitude has a Chandler-side band.
    motion = 100 * (1 + 0.2 * np.cos(2 * np.pi * (1 - FREQUENCY) * time)) * annual
    _, extracted = envelope(time, motion)
    return {'mean_apparent_chandler_mas': float(np.mean(abs(extracted))),
            'minimum_mas': float(np.min(abs(extracted))),
            'maximum_mas': float(np.max(abs(extracted))),
            'modulation_period_years': float(1 / (1 - FREQUENCY)),
            'expected_lower_sideband_mas': 10.0}


def observed_upper_sideband_sensitivity(time, motion):
    half, u, _ = kernel()
    cw = np.exp(2j * np.pi * FREQUENCY * u)
    annual = np.exp(2j * np.pi * u)
    upper = np.exp(2j * np.pi * (2 - FREQUENCY) * u)
    design = np.column_stack((np.ones(len(u)), u, u * u, cw, cw.conj(),
                              annual, annual.conj(), upper, upper.conj()))
    weight = np.sqrt(np.hanning(len(u)))
    weighted = design * weight[:, None]
    weights = (np.linalg.pinv(weighted) * weight[None, :])[3]
    center = time[half:-half]
    z = np.convolve(motion, weights[::-1], mode='valid')
    z = z * np.exp(-2j * np.pi * FREQUENCY * center)
    return {'condition_number': float(np.linalg.cond(weighted)),
            '1920s': event_at(center, z, 1915, 1945),
            'recent': event_at(center, z, 2011, 2022)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--simulations', type=int, default=3000)
    parser.add_argument('--noise-draws', type=int, default=500)
    parser.add_argument('--seed', type=int, default=1269)
    args = parser.parse_args()
    RESULTS.mkdir(exist_ok=True)
    time, motion, errors = read_c01()
    et, z = envelope(time, motion)
    early = event_at(et, z, 1915, 1945)
    recent = event_at(et, z, 2011, 2022)
    train = z[(et >= 1904) & (et < 2010)]
    rms = float(np.sqrt(np.mean(abs(train) ** 2)))
    lag = round(5 / DT)
    corr = float(np.mean(train[lag:] * train[:-lag].conj()).real / np.mean(abs(train) ** 2))
    report = {'data': {'samples': len(time), 'first': float(time[0]), 'last': float(time[-1])},
              'settings': {'frequency_cpy': FREQUENCY, 'window_years': WINDOW,
                           'phase_lag_years': PHASE_LAG, 'training': [1904, 2010],
                           'seed': args.seed},
              'baseline': baseline(time, motion), 'events': {'1920s': early, 'recent': recent},
              'training': {'rms_mas': rms, 'five_year_corr_real': corr},
              'cross_check_c04': c04_comparison(time, motion, et, z),
              'formal_error_iid_sensitivity': noise_sensitivity(time, motion, errors,
                                                                 args.noise_draws, args.seed + 19),
              'formal_error_1y_sensitivity': noise_sensitivity(time, motion, errors,
                                                                args.noise_draws, args.seed + 29, 1.0),
              'annual_modulation_sensitivity': annual_modulation_sensitivity(time),
              'observed_upper_sideband_sensitivity': observed_upper_sideband_sensitivity(time, motion)}
    report['window_sensitivity'] = {}
    for width in (6, 8, 10):
        for frequency in (.840, .848, .856):
            t2, z2 = envelope(time, motion, width, frequency)
            report['window_sensitivity'][f'{width}y_{frequency:.3f}cpy'] = {
                '1920s': event_at(t2, z2, 1915, 1945),
                'recent': event_at(t2, z2, 2011, 2022)}
    report['model'] = {}
    for q in (50, 127, 179):
        report['model'][f'Q{q}_forcing1y'] = simulate(time, q, 1.0, rms, args.simulations,
                                                      args.seed + q, early, recent)
        print(f'Completed Q={q}', flush=True)
    report['model']['Q127_forcing0.25y'] = simulate(time, 127, .25, rms, args.simulations,
                                                     args.seed + 250, early, recent)
    report['model']['Q127_forcing3y'] = simulate(time, 127, 3.0, rms, args.simulations,
                                                  args.seed + 300, early, recent)
    with open(RESULTS / 'summary.json', 'w') as out:
        json.dump(report, out, indent=2)
        out.write('\n')
    with open(RESULTS / 'envelope.csv', 'w', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['year_besselian', 'real_mas', 'imaginary_mas', 'amplitude_mas', 'phase_deg'])
        for year, value in zip(et, z):
            writer.writerow([f'{year:.2f}', f'{value.real:.8f}', f'{value.imag:.8f}',
                             f'{abs(value):.8f}', f'{np.angle(value, deg=True):.8f}'])
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
