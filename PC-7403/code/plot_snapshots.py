#!/usr/bin/env python3
from pathlib import Path
import os
import tempfile
import numpy as np
os.environ.setdefault('MPLCONFIGDIR', str(Path(tempfile.gettempdir()) / 'pc7403-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
names = ['base_o02_s101','base_o3_s101','alt_o3_s201','alt_o3_dense_s402']
titles = ['sum g=0.14, Ω=0.2, t=7500','sum g=0.14, Ω=3, t=7500','sum g=0.14/π, Ω=3, random, t=7500','sum g=0.14/π, Ω=3, dense, t=4000']
fig, axes = plt.subplots(2, 2, figsize=(8, 8), constrained_layout=True)
for ax, name, title in zip(axes.flat, names, titles):
    with (root/'data'/(name+'.final')).open() as f:
        _, length = map(float, f.readline().split())
        state = np.loadtxt(f)
    ax.scatter(state[:,0], state[:,1], c=np.mod(state[:,2],2*np.pi), s=2, cmap='twilight', vmin=0, vmax=2*np.pi, rasterized=True)
    ax.set_aspect('equal')
    ax.set_xlim(0, length)
    ax.set_ylim(0, length)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel('x/R')
    ax.set_ylabel('y/R')
fig.savefig(root/'results/snapshots.png', dpi=160)
