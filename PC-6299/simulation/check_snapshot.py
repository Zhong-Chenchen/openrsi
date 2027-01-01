#!/usr/bin/env python3
"""Recompute a C++ MC snapshot with the independent Python pair Ewald code."""
import sys
import numpy as np
from verify_ewald import Ewald2D

prefix = sys.argv[1]
meta = np.genfromtxt(prefix + '_meta.csv', delimiter=',', names=True)
raw = np.genfromtxt(prefix + '_config.csv', delimiter=',', names=True)
pos = np.column_stack((raw['x'], raw['y']))
ew = Ewald2D(float(meta['lx']), float(meta['ly']), float(meta['alpha']), nreal=4, nk=12)
exact = ew.energy(pos)
mc = float(meta['final_energy'])
print(f"N={len(pos)} Python total energy={exact:.12f}; C++ tracked energy={mc:.12f}; "
      f"difference={exact-mc:.3g}")
assert abs(exact-mc) < 1e-7
