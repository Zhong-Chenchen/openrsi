#!/usr/bin/env python3
"""Independent Gauss-Legendre angular and gamma-integral cross-check."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import quad


def main(reference,out,n):
    # Different variables and quadrature implementation from the main result.
    # Symmetry cancels the 1/2 Jacobian for v in [0,t].
    z,w=np.polynomial.legendre.leggauss(n)
    t=(z+1)*math.pi/4; wt=w*math.pi/4
    v=(z[None,:]+1)*t[:,None]/2
    weights=wt[:,None]*(t[:,None]/2)*w[None,:]
    tt=t[:,None]
    a=(math.pi-tt+v)/2; b=(math.pi-tt-v)/2; c=tt
    x=np.sin(tt)*(np.cos(v)+np.cos(tt))
    def g(angle):
        return math.pi*np.sin(angle)**2/2-angle+np.sin(angle)*np.cos(angle)
    G=g(a)+g(b)+g(c)
    mass=weights*x/(3*math.pi/8)
    state=float(np.sum(mass/(1+G/math.pi)**2))
    start=float((2/math.pi)*np.sum(mass*x/(1+G/math.pi)**3))
    mu=math.pi/8+2/math.pi
    kappa=float(np.sum(mass*np.maximum(1-x/mu,0)))
    ref=json.loads(Path(reference).read_text())
    assert abs(float(mass.sum())-1)<1e-12
    assert abs(state-ref['state_palm_singleton_probability_quadrature'])<1e-10
    assert abs(start-ref['uniform_start_singleton_probability_quadrature'])<1e-10
    assert abs(kappa-ref['kappa_E_positive_part_quadrature'])<2e-5
    radial=[]
    for gg in (0.,.4,1.,math.pi/8+3*math.sqrt(3)/4):
        numerical=quad(lambda zz:zz**2*math.exp(-(1+gg/math.pi)*zz),0,math.inf,epsabs=1e-12)[0]
        closed=2/(1+gg/math.pi)**3
        assert abs(numerical-closed)<1e-11
        radial.append({'G':gg,'integral_z2':numerical,'closed':closed})
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),
       'method':'independent tensor Gauss-Legendre integration over (t,v); separate Gamma integral quadrature',
       'nodes_per_dimension':n,'shape_mass':float(mass.sum()),
       'state_probability':state,'start_probability':start,
       'kappa_positive_part_quadrature':kappa,'gamma_checks':radial,
       'qualification':'numerical cross-check; the TV constant in the main result is an interval-certified lower bound'}
    text=json.dumps(d,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text); print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--reference',default='results/sampling_laws.json')
    p.add_argument('--out',default='results/sampling_laws_independent.json')
    p.add_argument('--nodes',type=int,default=256)
    a=p.parse_args(); main(a.reference,a.out,a.nodes)
