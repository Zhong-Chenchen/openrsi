#!/usr/bin/env python3
"""Integrate the bonded disk-lens correction outside its incident wall strip."""
import importlib.util
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.special import j1
from scipy.spatial import cKDTree

root=Path(__file__).resolve().parent.parent
src=root/'.cache/issue14842/submission/verify.py'
spec=importlib.util.spec_from_file_location('pinned_verify',src)
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
data=np.load(root/'.cache/issue14842/submission/witnesses.npz',allow_pickle=False)
pos=data['N2000_s201_unreg_src_cell']; edges=data['N2000_s201_edges']
N=len(pos);L=math.sqrt(N);R=.24; half_width=.04
all_bonds={tuple(sorted(map(int,e))) for e in edges}
pairs=sorted(cKDTree(pos,boxsize=L).query_pairs(2*R))
assert len(pairs)==6 and all(pair in all_bonds for pair in pairs)
assert len({x for pair in pairs for x in pair}) == 2*len(pairs)
checks=v.check_non_overlap_fast(pos,edges,L)
assert checks['min_ve'] > R+half_width and checks['min_ee'] > 2*half_width
assert checks['min_angle_deg'] > math.degrees(2*math.asin(half_width/R))

modes=[(1,0),(3,1),(5,2),(10,0),(10,10)]
kvec=np.asarray(modes)*2*math.pi/L
km=np.linalg.norm(kvec,axis=1)
dhat=2*math.pi*R*j1(km*R)/km
yq,oq,hq=v.gl_wall_nodes(6)
_,a_re,a_im=v.two_phase_chiV_only_np(pos,edges,kvec,dhat,L,yq,oq,hq)
for n,k,are,aim in zip(modes,kvec,a_re,a_im):
    correction=0j
    quad_error=0.0
    for i,j in pairs:
        delta=pos[j]-pos[i];delta-=L*np.rint(delta/L)
        distance=np.linalg.norm(delta);unit=delta/distance
        normal=np.array([-unit[1],unit[0]])
        kpar=float(k@unit);knorm=float(k@normal)
        mid=pos[i]+delta/2
        ymax=math.sqrt(R*R-distance*distance/4)
        if ymax <= half_width:
            continue
        def integrand(y):
            width=math.sqrt(R*R-y*y)-distance/2
            return 4*math.cos(knorm*y)*width*np.sinc(kpar*width/math.pi)
        val,err=quad(integrand,half_width,ymax,epsabs=1e-14,epsrel=1e-12)
        correction += np.exp(-1j*float(k@mid))*val
        quad_error += err
    source_I=complex(are,aim)
    actual_I=source_I-correction
    print(json.dumps({'n':n,'source_I':[source_I.real,source_I.imag],
        'correction_I':[correction.real,correction.imag],
        'corrected_chi':abs(actual_I)**2/N,'absolute_quadrature_error_estimate':quad_error}),flush=True)
print(json.dumps({'pairs':pairs,'overlap_checks':checks,'scope':'periodic N=2000 witness, no thermodynamic limit'}))
