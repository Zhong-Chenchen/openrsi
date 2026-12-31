#!/usr/bin/env python3
"""Recompute annular g6 using independently vectorized center-pair sums."""
import importlib.util
import json
import math
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('pinned_verify',root/'.cache/issue14842/submission/verify.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
data=np.load(root/'.cache/issue14842/submission/witnesses.npz',allow_pickle=False)
for name,ekey in [('N2000_s201_unreg_src_024','N2000_s201_edges'),('N2000_s201_alm_bal_cell','N2000_s201_edges'),('N2400_mg_lowA_cell','N2400_mg_edges'),('N2400_mg_lowB_cell','N2400_mg_edges')]:
    pos=data[name];L=math.sqrt(len(pos));inf=v.extract_faces_and_geometry(pos,data[ekey],L)
    centers=inf['face_centers'];links=inf['dual_edges'];links=links[links[:,0]!=links[:,1]]
    d=centers[links[:,1]]-centers[links[:,0]];d-=L*np.rint(d/L)
    z=np.exp(6j*np.arctan2(d[:,1],d[:,0]));f=len(centers)
    sums=np.bincount(links[:,0],weights=z.real,minlength=f)+np.bincount(links[:,1],weights=z.real,minlength=f)
    sums=sums+1j*(np.bincount(links[:,0],weights=z.imag,minlength=f)+np.bincount(links[:,1],weights=z.imag,minlength=f))
    degree=np.bincount(links.ravel(),minlength=f);psi=sums/degree
    i,j=np.triu_indices(f,1);diff=centers[i]-centers[j];diff-=L*np.rint(diff/L)
    radii=np.linalg.norm(diff,axis=1);corr=(psi[i]*psi[j].conjugate()).real
    bins=int(math.floor(L/2/.25));inds=np.floor(radii/.25).astype(int);valid=inds<bins
    count=np.bincount(inds[valid],minlength=bins);tot=np.bincount(inds[valid],weights=corr[valid],minlength=bins)
    g=np.divide(tot,count,out=np.zeros(bins),where=count>0);r=(np.arange(bins)+.5)*.25
    old=v.compute_g6_cell_centers(centers,links,L)
    assert np.allclose(g,old['g6'],atol=1e-12)
    print(json.dumps({'name':name,'n_centers':f,'global_psi6':float(abs(psi.mean())),
      'I6':float(g.sum()*.25),'g6_tail':float(g[r>=L/4].mean()),
      'r':r.tolist(),'g6':g.tolist(),'pairs':count.tolist()}),flush=True)
