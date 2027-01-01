#!/usr/bin/env python3
"""Quantify missing N40 |k|=3 axial terms on the matched N24 initial field."""
import importlib.util
import json
import sys
from pathlib import Path
import numpy as np
from scipy import fft

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from equilibrium import predict
spec=importlib.util.spec_from_file_location('pc3960_old_solver',Path('dns/solver_v1.py'))
solver=importlib.util.module_from_spec(spec); spec.loader.exec_module(solver)
source=solver.NSE(24,4,0.025,0.32,'ABC')
u=source.initial(seed=3960,energy=0.6)
k=np.rint(source.k).astype(int)
low=np.sum(k*k,axis=0)<=9
old=low & ~((np.sum(k*k,axis=0)==9)&(np.count_nonzero(k,axis=0)==1))
curl=1j*solver.cross(k,u)
def moments(mask):
    e=float(np.sum(abs(u*mask)**2)/2)
    h=float(np.real(np.vdot(u*mask,curl*mask))/2)
    pred=predict(3,e,[1,0,0],H=h)
    return {'E':e,'H':h,'Kr':pred['Kr'],'tau_eq':pred['channels']['total']['tau']}
full=moments(low); omitted=moments(old)
print(json.dumps({'full':full,'N40_old_selection':omitted,
                  'omitted_energy_fraction':(full['E']-omitted['E'])/full['E'],
                  'difference_H':full['H']-omitted['H'],
                  'tau_eq_fractional_shift':omitted['tau_eq']/full['tau_eq']-1},indent=2))
