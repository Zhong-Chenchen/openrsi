#!/usr/bin/env python3
"""Outward-rounded enclosure for the planar marked singleton probability gap."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from mpmath import iv


def main(n,out):
    if n<2 or n&(n-1): raise ValueError('grid must be a power of two')
    iv.dps=50
    pi=iv.pi
    total=iv.mpf(0)
    for i in range(n):
        s=iv.mpf([i/n,(i+1)/n]); t=pi*s/2
        st,ct=iv.sin(t),iv.cos(t)
        for j in range(n):
            w=iv.mpf([j/n,(j+1)/n]);v=t*w;cv=iv.cos(v)
            x=st*(cv+ct)
            g=pi*ct*(cv-ct)/2+x
            denominator=1+g/pi
            if float(denominator.a)<=0: raise ArithmeticError('denominator interval reaches zero')
            # After t=(pi/2)s, v=t*w and integrating symmetric v>=0:
            # [X/I1] * [(1+G/pi)^-2-(2X/pi)(1+G/pi)^-3] dt dv.
            f=2*s*x*(pi+g-2*x)/(3*denominator**3)
            total+=f
    ans=total/(n*n)
    lo=math.nextafter(float(ans.a),-math.inf); hi=math.nextafter(float(ans.b),math.inf)
    assert lo>0 and lo<0.2863671657111494<hi
    result={'generated_utc':datetime.now(timezone.utc).isoformat(),
            'method':'50-digit outward interval rectangles in (s,w) on [0,1]^2',
            'grid_per_axis':n,'marked_total_variation_event_gap_interval':[lo,hi],
            'numerical_angular_quadrature':0.2863671657111494,
            'meaning':'lower bound on TV for complete marked state versus uniform-start distributions; not TV of the volume marginal',
            'integral':'(2/3) integral s X (pi+G-2X)/(1+G/pi)^3 ds dw'}
    text=json.dumps(result,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text);print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--grid',type=int,default=128)
    p.add_argument('--out',default='results/marked_tv_interval.json')
    a=p.parse_args();main(a.grid,a.out)
