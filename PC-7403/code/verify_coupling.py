#!/usr/bin/env python3
"""Independent all-pairs Euler replay and nested-noise checks for the C++ solver."""
import csv
from pathlib import Path
import subprocess
import tempfile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / 'rvm_latest'
subprocess.run(['g++', '-O3', '-DNDEBUG', '-std=c++17', '-Wall', '-Wextra', '-pedantic',
                'code/rvm.cpp', '-o', str(EXE)], cwd=ROOT, check=True)


def direct(state, L, h, noise):
    xy, theta = state[:, :2].copy(), state[:, 2].copy()
    for dw in noise:
        distance = xy[None, :, :] - xy[:, None, :]
        distance -= L * np.floor(distance / L + .5)
        neighbors = np.sum(distance**2, axis=2) < 1.
        torque = np.sum(neighbors * np.sin(theta[None, :] - theta[:, None]), axis=1)
        xy = (xy + .2*h*np.column_stack((np.cos(theta), np.sin(theta)))) % L
        theta = (theta + h*(.2 + .14*torque) + dw + np.pi) % (2*np.pi) - np.pi
    return np.column_stack((xy, theta))


with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    rng = np.random.default_rng(4848)
    for n, L in [(12, 4.), (12, 1.5)]:
        initial = np.column_stack((rng.uniform(0, L, (n, 2)), rng.uniform(-np.pi, np.pi, n)))
        initial[0, :2], initial[1, :2] = [.01, .03], [L-.03, .04]
        if L > 2:
            initial[2, :2], initial[3, :2] = [1., 1.], [2., 1.]  # exactly on the excluded cutoff
        state_file = temp / f'input{L}.txt'
        with state_file.open('w') as f:
            f.write(f'{n} {L:.17g}\n')
            np.savetxt(f, initial, fmt='%.17g')
        noises = {}
        max_state_error = 0.
        for h in (.05, .025, .01, .005, .0025):
            stem = f'{L}_{h}'
            out, final, dump = (temp / (stem + x) for x in ('.csv', '.final', '.noise'))
            cmd = [str(EXE), '--n', str(n), '--density', str(n/L**2), '--steps', str(round(.1/h)),
                   '--sample', str(round(.1/h)), '--seed', '613', '--g', '.14', '--omega', '.2',
                   '--dt', str(h), '--noise-base-dt', '.0025', '--verify', '1',
                   '--load', str(state_file), '--output', str(out), '--save', str(final), '--noise-dump', str(dump)]
            subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
            table = np.loadtxt(dump, delimiter=',', ndmin=2)
            assert np.array_equal(table[:, 0], np.arange(round(.1/h)))
            noises[h] = table[:, 1:]
            reference = direct(initial, L, h, noises[h])
            actual = np.loadtxt(final, skiprows=1)
            error = float(np.max(np.abs(actual-reference)))
            max_state_error = max(max_state_error, error)
            if error > 1e-12:
                raise AssertionError(f'direct reference failed: L={L} h={h} error={error}')
        max_noise_error = 0.
        for h in (.05, .025, .01, .005):
            nsub = round(h/.0025)
            aggregate = noises[.0025].reshape(-1, nsub, n).sum(axis=1)
            max_noise_error = max(max_noise_error, float(np.max(np.abs(aggregate-noises[h]))))
        if max_noise_error > 1e-14:
            raise AssertionError(f'increments do not couple, L={L}: {max_noise_error}')
        print(f'PASS L={L:g} n={n} five h: max direct state error={max_state_error:.3g}; '
              f'max nested increment error={max_noise_error:.3g}')

    output = temp / 'legacy.csv'
    subprocess.run([str(EXE), '--n', '2000', '--steps', '50', '--sample', '25', '--seed', '501',
                    '--g', '.14', '--omega', '.2', '--dt', '.05', '--load', 'data/base_o02_s101.final',
                    '--output', str(output)], cwd=ROOT, capture_output=True, text=True, check=True)
    with output.open() as f:
        current = list(csv.DictReader(f))
    with (ROOT/'data/restart_s501_h05.csv').open() as f:
        baseline = list(csv.DictReader(f))[:3]
    if current != baseline:
        raise AssertionError('default solver no longer replays the baseline first 50 steps')
    print('PASS unmodified-noise default exactly reproduces all printed baseline fields at steps 0, 25, 50')
