#!/usr/bin/env python3
"""Continue one dense state with three timesteps and independent noise seeds."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
import math
from pathlib import Path
import statistics
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--force', action='store_true', help='regenerate existing restart data')
args = parser.parse_args()
steps = [('h05', '.05', 500, 25), ('h01', '.01', 2500, 125), ('h005', '.005', 5000, 250)]


def run(task):
    tag, dt, nsteps, sample, seed = task
    name = f'restart_s{seed}_{tag}'
    output, final, log = (root / 'data' / (name + '.csv'), root / 'data' / (name + '.final'), root / 'results' / (name + '.log'))
    if args.force or not (output.exists() and final.exists()):
        command = ['./rvm_latest','--n','2000','--steps',str(nsteps),'--sample',str(sample),'--seed',str(seed),'--g','.14','--omega','.2','--dt',dt,'--load','data/base_o02_s101.final','--output',f'data/{name}.csv','--save',f'data/{name}.final']
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, check=True)
        log.write_text(' '.join(command) + '\n' + result.stdout + result.stderr)
    with output.open() as f:
        rows = list(csv.DictReader(f))
    return {'step_tag':tag, 'dt':float(dt), 'seed':seed, 'polarization_final':float(rows[-1]['polarization']), 'polarization_last_half':statistics.mean(float(r['polarization']) for r in rows if float(r['time']) >= 12.5)}


tasks = [(tag, dt, nsteps, sample, seed) for tag, dt, nsteps, sample in steps for seed in range(501,505)]
with ThreadPoolExecutor(max_workers=2) as pool:
    rows = list(pool.map(run, tasks))
with (root/'results/restart_replicates.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, lineterminator='\n', fieldnames=['step_tag','dt','seed','polarization_final','polarization_last_half'])
    writer.writeheader()
    writer.writerows(rows)
for tag, dt, _, _ in steps:
    vals = [r['polarization_last_half'] for r in rows if r['step_tag'] == tag]
    se = statistics.stdev(vals)/math.sqrt(len(vals))
    print(f'dt={dt} t=12.5..25 P={statistics.mean(vals):.8f} se={se:.8f} n={len(vals)} replica_means=' + ','.join(f'{v:.8f}' for v in vals))
