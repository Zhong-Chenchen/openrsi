#!/usr/bin/env python3
"""Enumerate exact integer mask/band differences from roundoff in FFT axes."""
import json
import numpy as np
from scipy import fft


def audit(n,kf):
    axis=fft.fftfreq(n)*n
    ints=np.rint(axis).astype(int)
    qf=np.stack(np.meshgrid(axis,axis,axis,indexing='ij'))
    qi=np.stack(np.meshgrid(ints,ints,ints,indexing='ij'))
    maskf=np.all(abs(qf)<n/3,axis=0)
    maski=np.all(3*abs(qi)<n,axis=0)
    maskf[0,0,0]=False; maski[0,0,0]=False
    lowf=maskf & (np.sum(qf*qf,axis=0) <= (kf-1)**2)
    lowi=maski & (np.sum(qi*qi,axis=0) <= (kf-1)**2)
    edgef=maskf & np.any(abs(qf)>2*n/9,axis=0)
    edgei=maski & np.any(9*abs(qi)>2*n,axis=0)
    def coords(which,limit=30):
        return np.moveaxis(qi[:,which],0,-1)[:limit].tolist()
    return {'n':n,'kf':kf,
            'axis_errors':[{'integer':int(i),'float':float(x),'error':float(x-i)}
                           for x,i in zip(axis,ints) if x!=i],
            'mask_old_only':int(np.sum(maskf&~maski)),
            'mask_new_only':int(np.sum(maski&~maskf)),
            'mask_old_only_examples':coords(maskf&~maski),
            'mask_new_only_examples':coords(maski&~maskf),
            'low_old_only':int(np.sum(lowf&~lowi)),
            'low_new_only':int(np.sum(lowi&~lowf)),
            'low_old_only_vectors':coords(lowf&~lowi,1000),
            'low_new_only_vectors':coords(lowi&~lowf,1000),
            'edge_old_only':int(np.sum(edgef&~edgei)),
            'edge_new_only':int(np.sum(edgei&~edgef))}


if __name__=='__main__':
    data=[audit(n,k) for n,k in ((24,3),(24,4),(30,5),(32,4),(40,4))]
    print(json.dumps(data,indent=2,sort_keys=True))
