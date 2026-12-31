#!/usr/bin/env python3
"""Check the optimized cell list against direct pairs and the free angular diffusion law."""
import csv
import math
from pathlib import Path
import random
import subprocess
import tempfile

import numpy as np

root = Path(__file__).resolve().parents[1]
exe = root / 'rvm_verify'
subprocess.run(['g++', '-O3', '-DNDEBUG', '-std=c++17', str(root / 'code/rvm.cpp'), '-o', str(exe)], check=True)
try:
    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        for init, seed in [('random', 327), ('dense', 419)]:
            command = [str(exe), '--n', '250', '--steps', '1', '--sample', '1', '--seed', str(seed), '--verify', '1', '--initial', init, '--output', str(tmp / (init + '.csv'))]
            print('RUN', ' '.join(command).replace(str(root), '<ROOT>').replace(str(tmp), '<TMP>'), flush=True)
            subprocess.run(command, check=True)
        n = 5000
        length = math.sqrt(n / 20.0)
        positions = random.Random(1881)
        initial = tmp / 'initial.txt'
        with initial.open('w') as f:
            print(n, repr(length), file=f)
            for _ in range(n):
                print(positions.random() * length, positions.random() * length, 0, file=f)
        angles = []
        for seed in [11, 12, 13, 14]:
            output = tmp / f'free_{seed}.csv'
            final = tmp / f'free_{seed}.final'
            command = [str(exe), '--n', str(n), '--steps', '20', '--sample', '20', '--seed', str(seed), '--g', '0', '--omega', '3', '--dt', '.05', '--load', str(initial), '--save', str(final), '--output', str(output)]
            print('RUN', ' '.join(command).replace(str(root), '<ROOT>').replace(str(tmp), '<TMP>'), flush=True)
            subprocess.run(command, check=True)
            with final.open() as f:
                next(f)
                angles.extend(float(line.split()[2]) for line in f)
        a = np.asarray(angles)
        expected = np.exp(-1.0) * np.array([np.cos(3.0), np.sin(3.0)])
        for name, values, want in [('cos', np.cos(a), expected[0]), ('sin', np.sin(a), expected[1])]:
            mean = values.mean()
            se = values.std(ddof=1) / np.sqrt(len(values))
            z = (mean - want) / se
            print(f'FREE {name} measured={mean:.8f} expected={want:.8f} standard_error={se:.8f} z={z:.3f}')
            if abs(z) > 5:
                raise AssertionError(f'{name} deviates from angular diffusion prediction')
        print('PASS independent direct-pair and noninteracting angular-diffusion checks')
finally:
    exe.unlink(missing_ok=True)
