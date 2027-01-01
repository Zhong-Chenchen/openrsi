#!/usr/bin/env python3
"""Interval evaluation of all-dimension Poisson-Delaunay shape formulas."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from math import factorial
import json
import math
from pathlib import Path
from mpmath import iv

iv.dps=72


def hg(k):
    """Gamma(k/2), k a positive integer, as a closed interval expression."""
    if k%2==0: return iv.mpf(factorial(k//2-1))
    j=(k-1)//2
    return iv.sqrt(iv.pi)*factorial(2*j)/(4**j*factorial(j))


def ends(x):
    return [math.nextafter(float(x.a),-math.inf),math.nextafter(float(x.b),math.inf)]


def moments(d):
    n=d+1
    def projection(m,p):
        return hg(m+p)*hg(d)/(hg(m)*hg(d+p))
    def gram(k,p):
        ans=iv.mpf(1)
        for m in range(d-k+1,d+1): ans*=projection(m,p)
        return ans
    e1,e2,e3=(gram(d,p) for p in (1,2,3))
    e11=gram(d-1,2)*projection(1,1)**2
    e21=gram(d-1,3)*projection(1,2)*projection(1,1)
    e111=gram(d-2,3)*projection(2,2)**3*3/(4*iv.pi)
    s1=n*e1
    s2=n*e2+n*(n-1)*e11
    s3=n*e3+3*n*(n-1)*e21+n*(n-1)*(n-2)*e111
    mu=s2/(s1*factorial(d))
    second=s3/(s1*factorial(d)**2)
    var=second-mu**2
    maximum=iv.sqrt(iv.mpf(n)**n/iv.mpf(d)**d)/factorial(d)
    ball=iv.sqrt(iv.pi)**d/hg(d+2)
    intensity=iv.mpf(d)**(d-1)*ball*s1/(2**d*n)
    rate=iv.sqrt(2)**d-1
    log_coefficient=var/maximum**2
    tv_coefficient=var/(maximum*mu)
    assert float(var.a)>0 and float(tv_coefficient.a)>0
    vals={'det_one':e1,'det_two':e2,'det_three':e3,'det_pair_11':e11,
          'det_pair_21':e21,'det_triple_111':e111,'S1':s1,'S2':s2,'S3':s3,
          'shape_mean':mu,'shape_second':second,'shape_variance':var,
          'max_volume':maximum,'stable_intensity_over_rho':intensity,
          'annulus_rate':rate,'log_variance_coefficient':log_coefficient,
          'tv_coefficient':tv_coefficient,
          'mode_log_variance_lower':log_coefficient*iv.exp(-(d-1)*rate),
          'unconditional_log_variance_lower':log_coefficient/(1+rate)**d,
          'mode_tv_lower':tv_coefficient*iv.exp(-(d-1)*rate)}
    if d==2:
        assert float(abs(mu-(iv.pi/8+2/iv.pi)).b)<1e-50
        assert float(abs(second-iv.mpf(53)/48).b)<1e-50
        assert float(abs(intensity-1).b)<1e-50
        vals['planar_lune_mode_tv_lower']=tv_coefficient*iv.exp(-(iv.pi/8+3*iv.sqrt(3)/4)/iv.pi)
    if d==3: assert float(abs(intensity-3*iv.pi**2/16).b)<1e-50
    if d==4: assert float(abs(intensity-iv.mpf(128)/27).b)<1e-50
    return {k:ends(v) for k,v in vals.items()}


def main(out):
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),
       'arithmetic':'mpmath.iv outward-rounded, 72 decimal digits',
       'scope':'fixed d; numerical enclosures do not establish a high-dimensional uniform lower bound',
       'formulas':{'projection':'Gamma((m+p)/2)Gamma(d/2)/(Gamma(m/2)Gamma((d+p)/2))',
                   'shape_j':'E[S^(j+1)]/((d!)^j E[S])',
                   'variance':'(Var X / M^2) exp(-(2^(d/2)-1) rho kappa_d R^d)',
                   'tv':'(Var X / (M E X)) exp(-(2^(d/2)-1) rho kappa_d R^d)'},
       'dimensions':{str(i):moments(i) for i in (2,3,4,5)}}
    text=json.dumps(d,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text); print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results/dimensions.json')
    main(p.parse_args().out)
