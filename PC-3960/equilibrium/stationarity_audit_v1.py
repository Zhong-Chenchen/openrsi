#!/usr/bin/env python3
"""Finite-window integration-by-parts endpoint term for target modes."""
import json
import sys
import numpy as np

names=sys.argv[1:]
if not names:
    raise SystemExit('supply saved .npz files')
for name in names:
    z=np.load(name,allow_pickle=False)
    t=z['time']; use=(t>=40)&(t<=80)
    t=t[use]; u=z['uk'][use]; d=z['duk'][use]
    assert abs(t[0]-40)<1e-10 and abs(t[-1]-80)<1e-10
    integrand=np.mean(np.sum(abs(d)**2,axis=-1),axis=1)
    diss=float(np.trapezoid(integrand,t)/(t[-1]-t[0]))
    endwork=np.mean(np.sum(u.conj()*d,axis=-1),axis=1).real
    boundary=float((endwork[-1]-endwork[0])/(t[-1]-t[0]))
    print(json.dumps({'file':name.split('/')[-1], 'interval':[40,80],
                      'D_quadrature':diss,'boundary_term':boundary,
                      'boundary_over_D':boundary/diss,
                      'D_minus_boundary_over_D':1-boundary/diss},sort_keys=True))
