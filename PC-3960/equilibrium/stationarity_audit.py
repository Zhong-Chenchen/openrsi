#!/usr/bin/env python3
"""Finite-window integration-by-parts endpoint term for target modes."""
import argparse
import json
import numpy as np

p=argparse.ArgumentParser()
p.add_argument('--start',type=float,default=40.)
p.add_argument('--end',type=float,default=80.)
p.add_argument('names',nargs='+')
args=p.parse_args()
for name in args.names:
    z=np.load(name,allow_pickle=False)
    t=z['time']; use=(t>=args.start)&(t<=args.end)
    t=t[use]; u=z['uk'][use]; d=z['duk'][use]
    assert abs(t[0]-args.start)<1e-10 and abs(t[-1]-args.end)<1e-10
    integrand=np.mean(np.sum(abs(d)**2,axis=-1),axis=1)
    diss=float(np.trapezoid(integrand,t)/(t[-1]-t[0]))
    endwork=np.mean(np.sum(u.conj()*d,axis=-1),axis=1).real
    boundary=float((endwork[-1]-endwork[0])/(t[-1]-t[0]))
    print(json.dumps({'file':name.split('/')[-1], 'interval':[args.start,args.end],
                      'D_quadrature':diss,'boundary_term':boundary,
                      'boundary_over_D':boundary/diss,
                      'D_minus_boundary_over_D':1-boundary/diss},sort_keys=True))
