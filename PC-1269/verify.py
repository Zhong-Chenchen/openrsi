#!/usr/bin/env python3
"""Independent numerical checks of the saved analysis, without an official checker."""
import hashlib
import json

import numpy as np
from scipy.linalg import solve_discrete_lyapunov
from scipy.signal import find_peaks

import analyze

EXPECTED_HASHES = {
    'data/c01.dat': '3c61059f55927a6c20034d0e22956abbd92c798627836d150fda01ae2de2f94e',
    'data/c04.txt': '5565b484f859a7d1269e354f85c7f5625c946321e5965fdad05e62db253baf60',
}


def close(actual, expected, tolerance, label):
    error = abs(actual - expected)
    assert error <= tolerance, (label, actual, expected, error)
    print(f'PASS {label} error={error:.3g}')


def direct_estimate(time, motion, center, width=8.0, frequency=.848):
    selected = abs(time - center) <= width / 2 + 1e-8
    relative = time[selected] - center
    weight = np.sqrt(np.hanning(len(relative)))
    cw = np.exp(2j * np.pi * frequency * relative)
    annual = np.exp(2j * np.pi * relative)
    matrix = np.column_stack([np.ones(len(relative)), relative, relative ** 2,
                              cw, cw.conj(), annual, annual.conj()])
    coefficient = np.linalg.lstsq(matrix * weight[:, None], motion[selected] * weight,
                                  rcond=None)[0][3]
    return coefficient * np.exp(-2j * np.pi * frequency * center)


def brute_pair(time, z, early, recent):
    amp = abs(z)
    points = np.flatnonzero((amp[1:-1] < amp[:-2]) & (amp[1:-1] < amp[2:])) + 1
    lag = 80
    points = points[(points >= lag) & (points < len(time) - lag)]
    phase = np.abs(np.angle(z[points + lag] * z[points - lag].conj(), deg=True))
    first = points[(amp[points] <= early['amplitude_mas'] + 1e-10) &
                   (phase >= abs(early['phase_degrees']) - 1e-10)]
    second = points[(amp[points] <= recent['amplitude_mas'] + 1e-10) &
                    (phase >= abs(recent['phase_degrees']) - 1e-10)]
    for i in first:
        for j in second:
            a, b = sorted((i, j))
            if time[b] - time[a] >= 20 and max(amp[a:b + 1]) > early['amplitude_mas']:
                return True
    return False


def main():
    for path, expected in EXPECTED_HASHES.items():
        digest = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        assert digest == expected, (path, digest)
        print(f'PASS SHA256 {path} {digest}')
    time, motion, _ = analyze.read_c01()
    et, z = analyze.envelope(time, motion)
    for center in (1926.6, 1988.0, 2017.75):
        index = np.argmin(abs(et - center))
        direct = direct_estimate(time, motion, et[index])
        close(direct, z[index], 2e-8, f'independent weighted least squares at {center}')
    carrier = np.exp(2j * np.pi * .848 * time)
    annual = np.exp(2j * np.pi * time)
    reference = 73 - 21j
    synthetic = reference * carrier + (55 + 13j) * annual + (2 - 1j) * (time - 1960)
    _, retrieved = analyze.envelope(time, synthetic)
    close(np.max(abs(retrieved - reference)), 0, 2e-8, 'synthetic CW, annual and drift separation')
    period_difference = 1 - .848
    lhs = (100 + 20 * np.cos(2 * np.pi * period_difference * time)) * annual
    rhs = (100 * annual + 10 * carrier +
           10 * np.exp(2j * np.pi * (2 - .848) * time))
    close(np.max(abs(lhs - rhs)), 0, 1e-8, 'annual modulation sideband identity')
    for q in (50, 127, 179):
        rho, a, variance, cross, transition = analyze.covariance(q, 1.0)
        independent = solve_discrete_lyapunov(transition, np.diag([0, 1 - a * a]))
        close(variance, independent[0, 0], 1e-11, f'Lyapunov variance Q={q}')
        close(cross, independent[0, 1], 1e-11, f'Lyapunov cross covariance Q={q}')
    report = json.load(open('results/summary.json'))
    early, recent = report['events']['1920s'], report['events']['recent']
    flags = analyze.event_flags(et, z, early, recent)
    assert flags[1] and flags[2] and brute_pair(et, z, early, recent)
    print(f'PASS observed minima satisfy global and event-window predicates {flags}')
    for name, record in report['model'].items():
        assert record['specified_windows_pair']['count'] <= record['global_pair']['count']
        assert record['global_pair']['count'] <= record['any_early_like']['count']
        assert 0 <= record['global_pair']['fraction'] <= 1
        print(f'PASS Monte Carlo count consistency {name}')
    run1 = analyze.simulate(time, 127, 1.0, report['training']['rms_mas'], 100, 8675309, early, recent)
    run2 = analyze.simulate(time, 127, 1.0, report['training']['rms_mas'], 100, 8675309, early, recent)
    assert run1 == run2
    print('PASS random seed reproduces all simulated summary values')
    print('PASS numerical audit completed; this problem has no official checker')


if __name__ == '__main__':
    main()
