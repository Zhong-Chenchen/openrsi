#!/usr/bin/env python3
"""State-Palm and uniform-start singleton probabilities and a TV bound."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path

from mpmath import iv
from scipy.integrate import dblquad, quad
from scipy.optimize import brentq


def x_area(a,b):
    return 2*math.sin(a)*math.sin(b)*math.sin(a+b)


def g(a):
    return math.pi*math.sin(a)**2/2-a+math.sin(a)*math.cos(a)


def shape_integral(fn):
    i1=3*math.pi/8
    return dblquad(lambda b,a: x_area(a,b)*fn(a,b)/i1,0,math.pi/2,
                   lambda a:math.pi/2-a,lambda a:math.pi/2,
                   epsabs=1e-10,epsrel=1e-10)[0]


def kappa_1d(mu):
    # Integrate over t=pi-A-B and 0<=v=A-B<=t; the X-weighted
    # integral of (1-X/mu)_+ has an elementary inner antiderivative.
    def upper_x(t):
        return math.sin(t)*(1+math.cos(t))
    lo=brentq(lambda t:upper_x(t)-mu,1e-12,math.pi/3)
    hi=brentq(lambda t:upper_x(t)-mu,math.pi/3,math.pi/2)
    def f(t):
        if t==0: return 0.
        s=math.sin(t); c=math.cos(t)
        u=mu/s-c
        v0=0. if u>=1 else math.acos(max(-1.,min(1.,u)))
        v0=min(t,v0)
        i_x=s*((math.sin(t)-math.sin(v0))+c*(t-v0))
        i_x2=s*s*((t-v0)/2+(math.sin(2*t)-math.sin(2*v0))/4
                    +2*c*(math.sin(t)-math.sin(v0))+c*c*(t-v0))
        return i_x-i_x2/mu
    return quad(f,0,math.pi/2,points=[lo,hi],epsabs=1e-11,epsrel=1e-11)[0]/(3*math.pi/8)


def endpoints(value):
    return [math.nextafter(float(value.a),-math.inf),
            math.nextafter(float(value.b),math.inf)]


def main(out, basins, metadata):
    mu=math.pi/8+2/math.pi
    p_state=shape_integral(lambda a,b:(1+sum(g(x) for x in (a,b,math.pi-a-b))/math.pi)**-2)
    p_start=(2/math.pi)*shape_integral(lambda a,b:x_area(a,b)*
                 (1+sum(g(x) for x in (a,b,math.pi-a-b))/math.pi)**-3)
    kappa=kappa_1d(mu)
    iv.dps=60; pi=iv.pi
    mu_iv=pi/8+2/pi
    var_iv=iv.mpf(53)/48-mu_iv**2
    lower=var_iv/(2*mu_iv**2)
    max_g=pi/8+3*iv.sqrt(3)/4
    mode=lower*iv.exp(-max_g/pi)
    assert float(lower.a)>.02108 and float(mode.a)>.01230
    with open(basins,newline='') as f:
        rows=list(csv.DictReader(f))
    metadata=json.loads(Path(metadata).read_text())
    L2=metadata['L']**2
    samples=[]
    for s in sorted({int(r['sample']) for r in rows}):
        sub=[r for r in rows if int(r['sample'])==s]
        singleton=[r for r in sub if abs(float(r['area'])-float(r['root_area']))<1e-9*max(1.,float(r['area']))]
        samples.append({'sample':s,'states':len(sub),'singleton_states':len(singleton),
                        'state_fraction':len(singleton)/len(sub),
                        'uniform_start_fraction':sum(float(r['area']) for r in singleton)/L2})
    pooled_states=sum(r['states'] for r in samples)
    pooled_singles=sum(r['singleton_states'] for r in samples)
    data={'generated_utc':datetime.now(timezone.utc).isoformat(),
          'method':'state-intensity Palm angular integration; full-space start probability uses mass transport and Gamma(2,1)',
          'state_palm_singleton_probability_quadrature':p_state,
          'uniform_start_singleton_probability_quadrature':p_start,
          'kappa_E_positive_part_quadrature':kappa,
          'kappa_closed_lower_formula':'(53/48-(pi/8+2/pi)^2)/(2*(pi/8+2/pi)^2)',
          'kappa_closed_lower_interval':endpoints(lower),
          'TV_lower_formula':'exp(-rho*R^2*G_max)*kappa_closed_lower, for almost every R',
          'TV_lower_at_rho_pi_R2_1_interval':endpoints(mode),
          'sample_count':len(samples),'state_count':pooled_states,'singleton_count':pooled_singles,
          'pooled_state_fraction':pooled_singles/pooled_states,
          'equal_disorder_mean_state_fraction':sum(r['state_fraction'] for r in samples)/len(samples),
          'equal_disorder_mean_start_fraction':sum(r['uniform_start_fraction'] for r in samples)/len(samples),
          'samples':samples,
          'limitations':'12 correlated finite periodic fixed-count configurations; singleton area uses clipped total basin area; the theoretical start probability includes all space even if an infinite path does not terminate'}
    text=json.dumps(data,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text); print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='results/sampling_laws.json')
    p.add_argument('--basins',default='data/baseline_M64_v4/basins.csv')
    p.add_argument('--metadata',default='data/baseline_M64_v4/metadata.json')
    a=p.parse_args(); main(a.out,a.basins,a.metadata)
