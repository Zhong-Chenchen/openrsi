#!/usr/bin/env python3
"""Finite-difference audit of the Poisson Delaunay-triple Jacobian."""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np

def map_points(z):
    O=z[:2]; R=z[2]; th=z[3:]
    return np.array([v for t in th for v in (O[0]+R*math.cos(t), O[1]+R*math.sin(t))])

def unit_area(th):
    u=np.array([[math.cos(t),math.sin(t)] for t in th])
    d=u[1]-u[0]; e=u[2]-u[0]; return abs(float(d[0]*e[1]-d[1]*e[0]))/2

def trial(th,R=1.2):
    z=np.array([.3,-.2,R,*th],float); h=1e-6; eye=np.eye(6)
    J=np.column_stack([(map_points(z+h*eye[i])-map_points(z-h*eye[i]))/(2*h) for i in range(6)])
    det=abs(float(np.linalg.det(J))); formula=2*unit_area(th)*R**3
    return {'angles':list(th),'det_abs':det,'2_area_R3':formula,'relative_error':abs(det-formula)/formula}

def main(out):
    vals=[trial([.2,2.0,4.5]),trial([0.0,1.5,3.5]),trial([.2,1.0,2.0]),trial([.4,2.2,4.8])]
    d={'trials':vals,'max_relative_error':max(v['relative_error'] for v in vals),
       'formula':'J=2*Area(unit circumtriangle)*R^3',
       'stable_condition':'all three cyclic angular gaps are < pi (acute triangle)',
       'measure_note':'Ordered triples differ only by a constant 3!; it cancels in the conditional angle density.'}
    Path(out).parent.mkdir(parents=True,exist_ok=True); Path(out).write_text(json.dumps(d,indent=2)+'\n'); print(json.dumps(d,indent=2))
if __name__=='__main__':
 import argparse; p=argparse.ArgumentParser(); p.add_argument('--out',default='PC-4657/results/angle_density.json'); a=p.parse_args(); main(a.out)

