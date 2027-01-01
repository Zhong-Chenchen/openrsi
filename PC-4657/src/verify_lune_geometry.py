#!/usr/bin/env python3
"""Conditionally simulate PPP annuli and independently enumerate Delaunay predecessors."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial import Delaunay
from scipy.integrate import quad


def circle(tri):
    a,b,c=tri
    v=np.asarray([b-a,c-a])
    center=np.linalg.solve(2*v, np.array([b@b-a@a,c@c-a@a]))
    return center


def inside(x, tri):
    p=np.linalg.solve(np.column_stack([tri[1]-tri[0],tri[2]-tri[0]]),x-tri[0])
    return p[0]>1e-10 and p[1]>1e-10 and p.sum()<1-1e-10


def lune_g(angle):
    return math.pi*math.sin(angle)**2/2-angle+math.sin(angle)*math.cos(angle)


def lune_area_cross_section(angle):
    # Independently integrate the vertical difference of the diameter disk
    # and the unit root disk, with the edge on x=cos(angle).
    m=math.cos(angle); b=math.sin(angle)
    diameter=lambda x: math.sqrt(max(0.,b*b-(x-m)**2))
    root=lambda x: math.sqrt(max(0.,1-x*x))
    return (2*quad(lambda x: diameter(x)-root(x),m,1,epsabs=1e-12)[0]
            +2*quad(diameter,1,m+b,epsabs=1e-12)[0])


def one_trial(rng, root, rho, R):
    # The entire possible predecessor empty circle lies in B(O,sqrt(2)R).
    n=rng.poisson(rho*math.pi*R*R)
    ang=rng.uniform(0,2*math.pi,n)
    radii=R*np.sqrt(1+rng.uniform(0,1,n))
    ext=np.column_stack((radii*np.cos(ang),radii*np.sin(ang)))
    occupied=[]
    for i,j in ((1,2),(0,2),(0,1)):
        mid=(root[i]+root[j])/2
        rad2=float(np.sum((root[i]-root[j])**2)/4)
        occupied.append(bool(np.any(np.sum((ext-mid)**2,axis=1) < rad2-1e-12)))
    if n == 0:
        return occupied,0,0
    points=np.vstack((root,ext))
    mesh=Delaunay(points)
    incoming=[]
    root_idx=None
    for k,idx in enumerate(mesh.simplices):
        if set(idx)=={0,1,2}:
            root_idx=k
        center=circle(points[idx])
        if set(idx)!={0,1,2} and inside(center,root):
            incoming.append(k)
    if root_idx is None:
        raise AssertionError('empty root circle did not produce the root simplex')
    neighbors=set(mesh.neighbors[root_idx])-{ -1 }
    adjacent=sum(k in neighbors for k in incoming)
    nonadjacent=len(incoming)-adjacent
    if adjacent != sum(occupied) or (len(incoming)==0) != (sum(occupied)==0):
        raise AssertionError('lune/direct-predecessor equivalence failed')
    return occupied,adjacent,nonadjacent


def main(out, trials, seed):
    rng=np.random.default_rng(seed)
    area_checks=[]
    for angle in (.2,.5,math.pi/3,1.3,1.5):
        exact=lune_g(angle); integrated=lune_area_cross_section(angle)
        assert abs(exact-integrated)<1e-10
        area_checks.append({'angle':angle,'formula':exact,'cross_section_quadrature':integrated})
    cases=[]
    for case,angles in [('equilateral',(math.pi/3,math.pi/3,math.pi/3)),
                        ('irregular',(.5,1.3,math.pi-1.8))]:
        A,B,C=angles
        R=1.0; rho=1.0
        theta=np.array([0,2*A,2*(A+B)])
        root=R*np.column_stack((np.cos(theta),np.sin(theta)))
        assert inside(np.zeros(2),root)
        histogram=np.zeros(4,dtype=int)
        single=0; extra=0; event_mismatches=0
        for _ in range(trials):
            occ,adj,nonadj=one_trial(rng,root,rho,R)
            histogram[adj]+=1
            single += adj==0
            extra += nonadj
        g=[lune_g(x) for x in angles]
        pred=np.array([1.0])
        for gi in g:
            q=math.exp(-rho*R*R*gi)
            pred=np.convolve(pred,[q,1-q])
        assert abs(single/trials-pred[0]) < .055
        cases.append({'case':case,'angles':list(angles),'rho':rho,'R':R,
                      'trials':trials,'observed_neighbor_histogram':histogram.tolist(),
                      'predicted_neighbor_probabilities':pred.tolist(),
                      'observed_singleton_fraction':single/trials,
                      'predicted_singleton_fraction':float(pred[0]),
                      'total_nonadjacent_direct_predecessors':extra,
                      'equivalence_mismatches':event_mismatches})
    d={'generated_utc':datetime.now(timezone.utc).isoformat(), 'seed':seed,
       'method':'condition root and simulate its Poisson annulus; independently enumerate finite Delaunay circumcenters',
       'guard':'B(O,sqrt(2)R) contains every possible predecessor empty circle',
       'independent_lune_area_cross_sections':area_checks,'cases':cases}
    text=json.dumps(d,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text)
    print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='results/lune_geometry_independent.json')
    p.add_argument('--trials',type=int,default=1500)
    p.add_argument('--seed',type=int,default=46570202)
    a=p.parse_args()
    main(a.out,a.trials,a.seed)
