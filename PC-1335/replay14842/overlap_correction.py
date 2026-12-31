#!/usr/bin/env python3
"""Midpoint quadrature of overlap correction to upstream additive decomposition."""
import json
import math
from pathlib import Path
import numpy as np
from numba import njit

source=Path(__file__).resolve().parent.parent/'.cache/issue14842/submission/witnesses.npz'
data=np.load(source, allow_pickle=False)

@njit
def counts(points, edges, L, size):
    image=np.zeros((size,size),np.uint8)
    h=L/size
    for vertex in range(len(points)):
        x,y=points[vertex]
        for i in range(math.floor((x-.24)/h),math.ceil((x+.24)/h)):
            px=(i+.5)*h-x
            for j in range(math.floor((y-.24)/h),math.ceil((y+.24)/h)):
                py=(j+.5)*h-y
                if px*px+py*py<=.24**2:
                    image[i%size,j%size]+=1
    for e in range(len(edges)):
        x,y=points[edges[e,0]]
        dx=points[edges[e,1],0]-x
        dy=points[edges[e,1],1]-y
        dx-=L*round(dx/L)
        dy-=L*round(dy/L)
        l2=dx*dx+dy*dy
        for i in range(math.floor((min(x,x+dx)-.04)/h),math.ceil((max(x,x+dx)+.04)/h)):
            px=(i+.5)*h-x
            for j in range(math.floor((min(y,y+dy)-.04)/h),math.ceil((max(y,y+dy)+.04)/h)):
                py=(j+.5)*h-y
                t=(px*dx+py*dy)/l2
                if 0<=t<=1 and (px*dy-py*dx)**2<=.04**2*l2:
                    inside_a = px*px+py*py<=.24**2
                    inside_b = (px-dx)**2+(py-dy)**2<=.24**2
                    if not inside_a and not inside_b:
                        image[i%size,j%size]+=1
                    elif inside_a and inside_b:
                        image[i%size,j%size]-=1
    return image

for name in ['N2000_s201_unreg_src_024','N2000_s201_unreg_src_cell','N2000_s201_alm_bal_cell']:
    points=data[name]; edges=data['N2000_s201_edges']; L=math.sqrt(len(points))
    for size in [2048,4096,8192]:
        grid=counts(points,edges,L,size)
        ij=np.argwhere(grid>1)
        weights=(grid[ij[:,0],ij[:,1]].astype(float)-1)*(L/size)**2
        modes=[(1,0),(3,1),(5,2),(10,0),(10,10)]
        vals=[]
        for nx,ny in modes:
            phi=2*math.pi*((ij[:,0]+.5)*nx+(ij[:,1]+.5)*ny)/size
            val=np.sum(weights*np.exp(-1j*phi))
            vals.append({'n':[nx,ny],'re':float(val.real),'im':float(val.imag),'chi_correction':float(abs(val)**2/L**2)})
        print(json.dumps({'name':name,'pixels':size,'overcount_area':float(np.sum(weights)),'overlap_pixels':len(ij),'modes':vals}),flush=True)
