#!/usr/bin/env python3
"""Plot paired seed-level trajectories for the two dense checkpoints."""
import csv
import os
from pathlib import Path
import tempfile

os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir())/'pc7403-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True, sharex=True)
tags = [('05', '.05'), ('025', '.025'), ('01', '.01'), ('005', '.005'), ('0025', '.0025')]
for row, start in enumerate((101, 102)):
    vals = {}
    for tag, label in tags:
        curves = []
        for seed in range(601, 605):
            with (ROOT/f'data/coupled/start{start}_seed{seed}_h{tag}.csv').open() as f:
                data = list(csv.DictReader(f))
            times = np.array([float(x['time']) for x in data])
            curves.append([float(x['polarization']) for x in data])
        vals[tag] = np.array(curves)
        axes[row, 0].plot(times, vals[tag].mean(axis=0), label=f'h={label}')
    for tag, label in tags[:-1]:
        diff = vals[tag]-vals['0025']
        mean = diff.mean(axis=0)
        se = diff.std(axis=0, ddof=1)/2
        axes[row, 1].plot(times, mean, label=f'{label} − .0025')
        axes[row, 1].fill_between(times, mean-se, mean+se, alpha=.15)
    axes[row, 0].set_ylabel(f'checkpoint {start}\nmean polarization')
    axes[row, 1].set_ylabel('paired difference')
    axes[row, 1].axhline(0, lw=.8, color='black')
    for ax in axes[row]:
        ax.grid(alpha=.2)
        ax.legend(frameon=False, fontsize=8)
axes[0, 0].set_title('Four seed means at each step')
axes[0, 1].set_title('Same Brownian paths; bands are paired SE')
for ax in axes[-1]:
    ax.set_xlabel('dimensionless time after restart')
fig.savefig(ROOT/'results/coupled_timestep.png', dpi=150)
print('PASS saved results/coupled_timestep.png')
