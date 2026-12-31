#!/usr/bin/env python3
"""Check two-particle equilibrium and Euler step bias using independent replicas."""
from concurrent.futures import ThreadPoolExecutor
import csv
import math
from pathlib import Path
import subprocess
import sys
from scipy.special import i0, i1
import numpy as np

root = Path(__file__).resolve().parents[1]
exe = root / 'rvm_latest'
outdir = root / 'data' / 'two_particle'
outdir.mkdir(exist_ok=True)
subprocess.run(['g++', '-O3', '-DNDEBUG', '-std=c++17', str(root / 'code/rvm.cpp'), '-o', str(exe)], check=True)


def run_one(task):
    dt, seed = task
    output = outdir / f'dt{dt:g}_seed{seed}.csv'
    steps = round(3000 / dt)
    interval = round(2 / dt)
    command = [str(exe), '--n', '2', '--density', '2', '--steps', str(steps), '--sample', str(interval), '--g', '1.4', '--omega', '0.7', '--dt', str(dt), '--seed', str(seed), '--output', str(output)]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    with output.open() as f:
        rows = list(csv.DictReader(f))
    means = [2 * float(r['polarization']) ** 2 - 1 for r in rows if float(r['time']) >= 500]
    return {'dt': dt, 'seed': seed, 'mean_cos_delta': float(np.mean(means)), 'nsamples': len(means), 'stderr': result.stderr.strip()}


tasks = [(dt, seed) for dt in (0.05, 0.025, 0.0125) for seed in range(300, 312)]
with ThreadPoolExecutor(max_workers=2) as pool:
    result = list(pool.map(run_one, tasks))
with (root / 'results/two_particle_replicates.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, lineterminator='\n', fieldnames=['dt', 'seed', 'mean_cos_delta', 'nsamples', 'stderr'])
    writer.writeheader()
    writer.writerows(result)
exact = i1(1.4) / i0(1.4)
print('exact I1(1.4)/I0(1.4) =', format(exact, '.10f'))
for dt in (0.05, 0.025, 0.0125):
    vals = [r['mean_cos_delta'] for r in result if r['dt'] == dt]
    mean = float(np.mean(vals))
    se = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
    print(f'dt={dt:g} replica_mean={mean:.8f} se={se:.8f} bias={mean-exact:+.8f} replicas={len(vals)}')
intercepts = []
for seed in range(300, 312):
    rows = [row for row in result if row['seed'] == seed]
    x = [row['dt'] for row in rows]
    y = [row['mean_cos_delta'] for row in rows]
    intercepts.append(np.polyfit(x, y, 1)[1])
intercept = float(np.mean(intercepts))
intercept_se = float(np.std(intercepts, ddof=1) / math.sqrt(len(intercepts)))
z = (intercept - exact) / intercept_se
print(f'linear h->0 intercept={intercept:.8f} se={intercept_se:.8f} z={z:.3f}')
if abs(z) > 4:
    sys.exit('extrapolated discrepancy exceeds 4 replicate standard errors')
print('PASS two-particle stationary-marginal check')
