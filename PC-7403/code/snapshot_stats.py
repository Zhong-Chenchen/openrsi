#!/usr/bin/env python3
"""Summarize actual local neighbor counts and first-step angular stiffness indicators."""
import argparse
import numpy as np
from scipy.spatial import cKDTree

p = argparse.ArgumentParser()
p.add_argument('checkpoint')
p.add_argument('--g', type=float, required=True)
p.add_argument('--dt', type=float, required=True)
a = p.parse_args()
with open(a.checkpoint) as f:
    n, length = f.readline().split()
    xytheta = np.loadtxt(f)
xy = np.mod(xytheta[:, :2], float(length))
count = cKDTree(xy, boxsize=float(length)).query_ball_point(xy, 1, return_length=True)
assert len(count) == int(n)
print('snapshot', a.checkpoint, 'N', n, 'L', length)
print('neighbors including self, mean p95 max', *np.round([np.mean(count), np.quantile(count,.95), np.max(count)], 3))
print('h*g*max_neighbors', a.dt * abs(a.g) * np.max(count))
