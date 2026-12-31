#!/usr/bin/env python3
"""Audit or reproduce the many-particle trajectories from their recorded seeds."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import math
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--audit', action='store_true', help='validate existing output lengths and checkpoints')
parser.add_argument('--dry-run', action='store_true', help='print commands without running them')
args = parser.parse_args()

jobs = []
for omega, tag in [('0.2','02'), ('3','3')]:
    for seed in [101, 102]:
        jobs.append((f'base_o{tag}_s{seed}', 2000, 150000, 2500, seed, '0.14', omega, '0.05', 'random'))
for seed in [201, 202]:
    jobs.append((f'alt_o3_s{seed}', 2000, 150000, 2500, seed, '0.044563384065730695', '3', '0.05', 'random'))
jobs += [
    ('large_o3_s301', 8000, 40000, 1000, 301, '0.044563384065730695', '3', '0.05', 'random'),
    ('alt_o02_s301', 2000, 100000, 2000, 301, '0.044563384065730695', '0.2', '0.05', 'random'),
    ('alt_o3_dt025_s401', 2000, 80000, 2000, 401, '0.044563384065730695', '3', '0.025', 'random'),
    ('alt_o3_dense_s402', 2000, 80000, 2000, 402, '0.044563384065730695', '3', '0.05', 'dense'),
    ('diagnostic_o02_s103', 2000, 10000, 1000, 103, '0.14', '0.2', '0.05', 'random'),
]


def command(job):
    name, n, steps, sample, seed, coupling, omega, dt, initial = job
    return ['./rvm_latest','--n',str(n),'--steps',str(steps),'--sample',str(sample),'--seed',str(seed),'--density','20','--speed','0.2','--g',coupling,'--omega',omega,'--dt',dt,'--initial',initial,'--output',f'data/{name}.csv','--save',f'data/{name}.final']


def run(job):
    name = job[0]
    cmd = command(job)
    p = subprocess.run(cmd, cwd=root, check=True, capture_output=True, text=True)
    (root/'results'/(name+'.log')).write_text(' '.join(cmd)+'\n'+p.stdout+p.stderr)
    print('COMPLETE', name, flush=True)


def audit(job):
    name, n, steps, sample, seed, coupling, omega, dt, initial = job
    with (root/'data'/(name+'.csv')).open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != steps//sample+1 or int(rows[-1]['step']) != steps or abs(float(rows[-1]['time'])-steps*float(dt)) > 1e-8:
        raise ValueError(f'incomplete or malformed samples for {name}')
    with (root/'data'/(name+'.final')).open() as f:
        count, length = f.readline().split()
        lines = sum(1 for _ in f)
    if int(count) != n or lines != n or abs(float(length)-math.sqrt(n/20)) > 1e-8:
        raise ValueError(f'incomplete checkpoint for {name}')
    print('PASS', name, 'rows', len(rows), 'final_time', rows[-1]['time'])


if args.audit:
    for job in jobs:
        audit(job)
    print('PASS all', len(jobs), 'many-particle trajectory lengths and checkpoint dimensions')
elif args.dry_run:
    print('g++ -O3 -DNDEBUG -std=c++17 code/rvm.cpp -o rvm_latest')
    for job in jobs:
        print(' '.join(command(job)))
else:
    subprocess.run(['g++','-O3','-DNDEBUG','-std=c++17','code/rvm.cpp','-o','rvm_latest'], cwd=root, check=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run, jobs))
