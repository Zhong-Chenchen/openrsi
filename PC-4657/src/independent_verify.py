#!/usr/bin/env python3
"""Independent checks for periodic layers, exact simplex assignment and LP safety."""
from __future__ import annotations
import json, math, platform, sys
from pathlib import Path
import numpy as np
from rlg_delaunay import PeriodicRLG, poisson_points
from geometric_family import motif
from lp_calippso import solve_joint, state_key


def check_layers():
    vals=[]
    for seed in range(20270101,20270113):
        p=poisson_points(64,8.0,seed)
        m3=PeriodicRLG(p,8.0,image_layers=1); m5=PeriodicRLG(p,8.0,image_layers=2)
        a3=m3.basin_records(); a5=m5.basin_records(); keys=set(a3)|set(a5)
        diff=max([abs(a3.get(k).area-a5.get(k).area) for k in keys if k in a3 and k in a5] or [float('nan')])
        l1=sum(abs((a3[k].area if k in a3 else 0.0)-(a5[k].area if k in a5 else 0.0)) for k in keys)
        vals.append({'seed':seed,'n3':len(a3),'n5':len(a5),'area3':m3.area_sum(a3),'area5':m5.area_sum(a5),'max_area_diff':diff,'l1':l1})
    return vals


def check_simplex_assignment():
    p=poisson_points(64,8.0,20270101); m=PeriodicRLG(p,8.0); rec=m.basin_records(); mismatches=0; clipped=0
    # Starting at a triangle's strict centroid must agree with the known-index
    # graph flow.  This catches circumcenter-boundary point-location mistakes.
    for i,area in m._clipped_triangles():
        simplex=m.tri.simplices[i]; centroid=np.mean(m.tiled[simplex],axis=0)
        k0,d0,r0,path0=m.flow(centroid); k1,d1,r1,path1=m.flow_from_simplex(i)
        clipped+=1
        if k0!=k1: mismatches+=1
    return {'clipped_triangles':clipped,'centroid_vs_index_mismatches':mismatches,'area_sum':m.area_sum(rec),'box_area':64.0}


def check_lp():
    rng=np.random.default_rng(4411); L=3.0; obs=rng.random((9,2))*L; out=[]
    for n in (1,2,4):
        X=rng.random((n,2))*L
        for mode in ('coupled','no_pair'):
            r=solve_joint(X,obs,L,include_pairs=(mode=='coupled'),seed=17)
            out.append({'n':n,'mode':mode,'radius':r.radius,'iterations':r.iterations,'min_gap':r.min_gap,'contacts':len(r.contacts),'pair_contacts':sum(c[0]=='pair' for c in r.contacts),'rank':int(np.sum(r.singular_values>1e-6)),'lp_failures':r.lp_failures,'bounded_lp_tolerance_pass':r.bounded_lp_tolerance_pass})
    return out


def main(args):
    d={'layers':check_layers(),'simplex_assignment':check_simplex_assignment(),
       'motif':{'h08_ratio':motif(h=.8)['ratio'],'h12_ratio':motif(h=1.2)['ratio'],'delta_log':math.log(motif(h=.8)['ratio'])},
       'lp':check_lp(),'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':__import__('scipy').__version__}
    d['summary']={'max_layer_area_diff':max(x['max_area_diff'] for x in d['layers']),'max_layer_l1':max(x['l1'] for x in d['layers']),'layer_area_max_error':max(max(abs(x['area3']-64),abs(x['area5']-64)) for x in d['layers'])}
    print(json.dumps(d,indent=2))
    if args.out:
      Path(args.out).parent.mkdir(parents=True,exist_ok=True); Path(args.out).write_text(json.dumps(d,indent=2)+'\n')

if __name__=='__main__':
 import argparse; p=argparse.ArgumentParser(); p.add_argument('--out',default='PC-4657/results/independent_verify.json'); main(p.parse_args())

