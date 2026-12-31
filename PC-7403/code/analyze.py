#!/usr/bin/env python3
"""Summarize window averages, using replicas rather than time points for uncertainty."""
import csv
import math
import os
from pathlib import Path
import tempfile
import statistics

os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'pc7403-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
data = root / 'data'
results = root / 'results'
groups = {
    'sum_g014_o02_N2000': ['base_o02_s101.csv', 'base_o02_s102.csv'],
    'sum_g014_o3_N2000': ['base_o3_s101.csv', 'base_o3_s102.csv'],
    'sum_g014_over_pi_o3_N2000': ['alt_o3_s201.csv', 'alt_o3_s202.csv'],
    'sum_g014_over_pi_o02_N2000': ['alt_o02_s301.csv'],
    'sum_g014_over_pi_o3_N8000': ['large_o3_s301.csv'],
    'sum_g014_over_pi_o3_N2000_half_step': ['alt_o3_dt025_s401.csv'],
    'sum_g014_over_pi_o3_N2000_dense': ['alt_o3_dense_s402.csv'],
}
windows = [(500,1500), (1500,2000), (3000,5000), (5500,7500)]
fields = ['polarization', 'largest_025', 'largest_0333', 'largest_050', 'largest_100', 'S_axial', 'S_diagonal']


def read_rows(filename):
    path = data / filename
    if not path.exists():
        return []
    with path.open() as f:
        try:
            rows = list(csv.DictReader(f))
            for row in rows:
                row['S_axial'] = (float(row['S10']) + float(row['S01'])) / 2
                row['S_diagonal'] = (float(row['S11']) + float(row['S1m1'])) / 2
            return rows
        except (ValueError, TypeError, KeyError):
            return []


all_rows = {name: read_rows(name) for names in groups.values() for name in names}
summary = []
for group, filenames in groups.items():
    for start, end in windows:
        for field in fields:
            replica_means, counts, used = [], [], []
            for name in filenames:
                rows = all_rows[name]
                if not rows or float(rows[-1]['time']) < end or field not in rows[-1]:
                    continue
                values = [float(r[field]) for r in rows if start <= float(r['time']) <= end]
                if values:
                    replica_means.append(statistics.mean(values))
                    counts.append(len(values))
                    used.append(name)
            if replica_means:
                se = statistics.stdev(replica_means) / math.sqrt(len(replica_means)) if len(replica_means) > 1 else ''
                summary.append({'group': group, 't_start': start, 't_end': end, 'observable': field, 'mean': statistics.mean(replica_means), 'se_across_replicas': se, 'n_replicas': len(replica_means), 'samples_per_replica': ';'.join(map(str, counts)), 'replica_means': ';'.join(f'{v:.8g}' for v in replica_means), 'files': ';'.join(used)})
with (results / 'window_summary.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, lineterminator='\n', fieldnames=['group','t_start','t_end','observable','mean','se_across_replicas','n_replicas','samples_per_replica','replica_means','files'])
    writer.writeheader()
    writer.writerows(summary)

fig, axes = plt.subplots(2, 2, figsize=(10, 6.6), sharex=True, constrained_layout=True)
labels = [('polarization', 'Global polarization'), ('largest_0333', 'Largest cluster / N, link 1/3'), ('S_axial', 'Mean axial S(k)'), ('S_diagonal', 'Mean diagonal S(k)')]
for filename, color, name in [('alt_o3_s201.csv', '#2364aa', 'seed 201'), ('alt_o3_s202.csv', '#d05a36', 'seed 202')]:
    rows = all_rows[filename]
    if not rows:
        continue
    times = [float(r['time']) for r in rows]
    for ax, (key, label) in zip(axes.flat, labels):
        ax.plot(times, [float(r[key]) for r in rows], color=color, lw=1.2, label=name)
        ax.set_ylabel(label)
        ax.grid(alpha=.2)
for ax in axes[1]:
    ax.set_xlabel(r'Dimensionless time $D_r t$')
axes[0, 0].legend(frameon=False)
fig.suptitle(r'$N=2000$, $\rho=20$, $Pe=0.2$, $\Omega=3$, sum coefficient $0.14/\pi$')
fig.savefig(results / 'transients.png', dpi=160)
print('Wrote results/window_summary.csv and results/transients.png')
