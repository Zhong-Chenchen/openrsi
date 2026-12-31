#!/usr/bin/env python3
"""Paired-step dense-state experiment; all paths share nested Wiener increments."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import math
from pathlib import Path
import statistics
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'coupled'
RESULTS = ROOT / 'results' / 'coupled'
STEPS = [('05', .05), ('025', .025), ('01', .01), ('005', .005), ('0025', .0025)]
STARTS = (101, 102)
SEEDS = (601, 602, 603, 604)
BASE = .0025
parser = argparse.ArgumentParser()
parser.add_argument('--audit', action='store_true', help='read completed runs; no simulations')
parser.add_argument('--resume', action='store_true', help='keep and audit completed outputs')
args = parser.parse_args()
DATA.mkdir(exist_ok=True)
RESULTS.mkdir(exist_ok=True)


def files(start, seed, tag):
    name = f'start{start}_seed{seed}_h{tag}'
    return DATA / (name + '.csv'), DATA / (name + '.final'), RESULTS / (name + '.log')


def load_result(start, seed, tag, h):
    output, final, log = files(start, seed, tag)
    with output.open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 21 or int(rows[-1]['step']) != round(25 / h):
        raise ValueError(f'incomplete output: {output.name}')
    if any(abs(float(row['time']) - j * 1.25) > 1e-8 for j, row in enumerate(rows)):
        raise ValueError(f'incorrect sampling times: {output.name}')
    with final.open() as f:
        header = f.readline().split()
        count = sum(1 for _ in f)
    if header != ['2000', '10'] or count != 2000 or not log.exists():
        raise ValueError(f'incomplete checkpoint or run log: {final.name}')
    return statistics.mean(float(row['polarization']) for row in rows if float(row['time']) >= 12.5)


def run(job):
    start, seed, tag, h = job
    output, final, log = files(start, seed, tag)
    if output.exists() or final.exists() or log.exists():
        if args.resume:
            load_result(start, seed, tag, h)
            return
        raise FileExistsError(f'{output.name} exists; use --resume to audit it')
    cmd = ['./rvm_latest', '--n', '2000', '--steps', str(round(25/h)),
           '--sample', str(round(1.25/h)), '--seed', str(seed), '--g', '.14',
           '--omega', '.2', '--dt', str(h), '--noise-base-dt', str(BASE),
           '--load', f'data/base_o02_s{start}.final',
           '--output', str(output.relative_to(ROOT)), '--save', str(final.relative_to(ROOT))]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    log.write_text(' '.join(cmd) + '\n' + result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f'{output.name} failed with exit {result.returncode}')
    load_result(start, seed, tag, h)
    print('COMPLETE', output.name, flush=True)


jobs = [(start, seed, tag, h) for start in STARTS for seed in SEEDS for tag, h in STEPS]
if not args.audit:
    subprocess.run(['g++', '-O3', '-DNDEBUG', '-std=c++17', '-Wall', '-Wextra', '-pedantic',
                    'code/rvm.cpp', '-o', 'rvm_latest'], cwd=ROOT, check=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(run, jobs))

replicas = []
for start, seed, tag, h in jobs:
    replicas.append({'start': start, 'seed': seed, 'h': h,
                     'mean_polarization': load_result(start, seed, tag, h)})
with (ROOT / 'results/coupled_replicates.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(replicas[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(replicas)

with (ROOT / 'results/coupled_summary.csv').open('w', newline='') as f:
    names = ['start', 'h', 'n', 'mean', 'se', 'paired_difference_from_h0025', 'paired_se']
    writer = csv.DictWriter(f, fieldnames=names, lineterminator='\n')
    writer.writeheader()
    for start in STARTS:
        fine = {r['seed']: r['mean_polarization'] for r in replicas if r['start'] == start and r['h'] == BASE}
        for tag, h in STEPS:
            vals = [r for r in replicas if r['start'] == start and r['h'] == h]
            samples = [r['mean_polarization'] for r in vals]
            diffs = [r['mean_polarization'] - fine[r['seed']] for r in vals]
            mean, se = statistics.mean(samples), statistics.stdev(samples)/math.sqrt(len(samples))
            diff, diff_se = statistics.mean(diffs), statistics.stdev(diffs)/math.sqrt(len(diffs))
            writer.writerow(dict(start=start, h=h, n=len(samples), mean=mean, se=se,
                                 paired_difference_from_h0025=diff, paired_se=diff_se))
            print(f'start={start} h={h:g} P={mean:.9f} SE={se:.9f} '
                  f'paired(h-{BASE:g})={diff:+.9f} SE={diff_se:.9f} n={len(samples)}')
print('PASS all paired paths and summary rows')
