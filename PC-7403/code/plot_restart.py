#!/usr/bin/env python3
"""Plot mean and pointwise standard error across four restart seeds."""
import csv
import os
from pathlib import Path
import tempfile
import numpy as np
os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'pc7403-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
fig, ax = plt.subplots(figsize=(7, 4.1), constrained_layout=True)
for tag, label, color in [('h05', 'h=0.05', '#c85a40'), ('h01', 'h=0.01', '#3874b8'), ('h005', 'h=0.005', '#338264')]:
    values, times = [], None
    for seed in range(501,505):
        with (root/'data'/f'restart_s{seed}_{tag}.csv').open() as f:
            rows = list(csv.DictReader(f))
        current_times = np.array([float(r['time']) for r in rows])
        if times is not None:
            assert np.array_equal(times, current_times)
        times = current_times
        values.append([float(r['polarization']) for r in rows])
    values = np.array(values)
    mean = values.mean(axis=0)
    se = values.std(axis=0, ddof=1) / np.sqrt(len(values))
    ax.plot(times, mean, color=color, lw=1.8, label=label)
    ax.fill_between(times, mean-se, mean+se, color=color, alpha=.18)
ax.set_xlabel(r'Dimensionless time after restart $D_r t$')
ax.set_ylabel('Global polarization')
ax.set_ylim(.4, 1.02)
ax.grid(alpha=.2)
ax.legend(frameon=False)
ax.set_title('Same dense initial state, 4 seeds per timestep')
fig.savefig(root/'results/restart_timestep.png', dpi=160)
