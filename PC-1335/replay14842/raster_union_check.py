#!/usr/bin/env python3
"""Rasterize the actual disk/rectangle union and compare low-k with pinned formula."""
import importlib.util
import json
import math
from pathlib import Path

from numba import njit
import numpy as np
from scipy.special import j1

root = Path(__file__).resolve().parent.parent
path = root / '.cache/issue14842/submission/verify.py'
spec = importlib.util.spec_from_file_location('pinned_verify', path)
upstream = importlib.util.module_from_spec(spec)
spec.loader.exec_module(upstream)
data = np.load(root / '.cache/issue14842/submission/witnesses.npz', allow_pickle=False)

@njit
def phase_raster(points, edges, L, size):
    image = np.zeros((size, size), dtype=np.uint8)
    h = L / size
    for v in range(len(points)):
        x, y = points[v]
        radius = .24
        for i in range(math.floor((x-radius)/h), math.ceil((x+radius)/h)):
            dx = (i+.5)*h-x
            for j in range(math.floor((y-radius)/h), math.ceil((y+radius)/h)):
                dy = (j+.5)*h-y
                if dx*dx + dy*dy <= radius*radius:
                    image[i % size, j % size] = 1
    for k in range(len(edges)):
        x, y = points[edges[k,0]]
        dx = points[edges[k,1],0]-x
        dy = points[edges[k,1],1]-y
        dx -= L*round(dx/L)
        dy -= L*round(dy/L)
        ell2 = dx*dx+dy*dy
        for i in range(math.floor((min(x,x+dx)-.04)/h), math.ceil((max(x,x+dx)+.04)/h)):
            xx=(i+.5)*h-x
            for j in range(math.floor((min(y,y+dy)-.04)/h), math.ceil((max(y,y+dy)+.04)/h)):
                yy=(j+.5)*h-y
                t=(xx*dx+yy*dy)/ell2
                if 0 <= t <= 1 and (xx*dy-yy*dx)**2 <= .04**2*ell2:
                    image[i % size,j % size]=1
    return image


def run(name, edge_name, chi, sizes):
    pos, edge=data[name], data[edge_name]
    L=math.sqrt(len(pos))
    K=upstream.K_from_chi(chi)
    kv=upstream.get_kvecs_half(L,K)
    km=np.linalg.norm(kv,axis=1)
    dh=2*math.pi*.24*j1(km*.24)/km
    y,om,h=upstream.gl_wall_nodes(6)
    chi_analytic, re, im=upstream.two_phase_chiV_only_np(pos,edge,kv,dh,L,y,om,h)
    indices=np.rint(kv*L/(2*math.pi)).astype(int)
    print(json.dumps({'name':name,'chi2':chi,'k_modes_half':len(kv),
                      'upstream_max_analytic_chi':float(np.max(chi_analytic))}),flush=True)
    for size in sizes:
        image=phase_raster(pos,edge,L,size)
        fft=np.fft.fft2(image)
        scale=L*L/(size*size)
        I=fft[indices[:,0] % size,indices[:,1] % size]*scale
        chi_raster=np.abs(I)**2/(L*L)
        print(json.dumps({'name':name,'pixels':size,'phase_fraction':float(np.mean(image)),
                          'max_raster_chi':float(np.max(chi_raster)),
                          'rms_raster_amplitude':float(np.sqrt(np.mean(np.abs(I)**2))),
                          'max_mode_n':indices[int(np.argmax(chi_raster))].tolist()}),flush=True)

for name, edges, chi in [
    ('N2000_s201_unreg_src_024','N2000_s201_edges',.24),
    ('N2000_s201_unreg_src_cell','N2000_s201_edges',math.pi**2/32),
    ('N2000_s201_alm_bal_cell','N2000_s201_edges',math.pi**2/32),
    ('N2400_mg_lowA_cell','N2400_mg_edges',math.pi**2/32)]:
    run(name,edges,chi,(512,1024,2048,4096))
