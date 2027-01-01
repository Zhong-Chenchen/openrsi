#!/usr/bin/env python3
"""Independent logarithmic-grid FFTLog Hankel quadrature for hnc.HNC."""
import argparse,json,time,warnings
from pathlib import Path
import numpy as np
from scipy import fft
import hnc
class FFTLogHankel:
    def __init__(self,N,rmin,rmax):
        self.r=np.geomspace(rmin,rmax,N)
        self.R=rmax
        self.dln=np.log(self.r[1]/self.r[0])
        self.offset=fft.fhtoffset(self.dln,mu=0.0,initial=0.0)
        self.k=np.exp(self.offset)/self.r[::-1]
    def forward(self,f):
        return 2*np.pi*fft.fht(self.r*f,self.dln,0,offset=self.offset)/self.k
    def inverse(self,F):
        return fft.ifht(self.k*F/(2*np.pi),self.dln,0,offset=self.offset)/self.r

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--N',type=int,default=2048)
    p.add_argument('--rmin',type=float,default=1e-5)
    p.add_argument('--rmax',type=float,default=500.)
    p.add_argument('--alpha',type=float,default=1.)
    p.add_argument('--states',type=float,nargs='+',default=[1,10,36,90])
    p.add_argument('--tol',type=float,default=1e-8)
    p.add_argument('--maxiter',type=int,default=3500)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    t=FFTLogHankel(a.N,a.rmin,a.rmax);prev=None;oldG=None
    # FFTLog periodicity creates endpoint artifacts: report convergence of the
    # central physical range separately and compare it with Fourier--Bessel.
    for G in a.states:
        guess=None if prev is None else prev*G/oldG
        ans=hnc.solve(t,G,a.alpha,guess,a.maxiter,a.tol)
        meta={k:v for k,v in ans.items() if np.isscalar(v)}
        meta.update(rmin=a.rmin,rmax=a.rmax,offset=t.offset,method='FFTLog')
        print(json.dumps(meta),flush=True)
        np.savez_compressed(a.out/f'G{G:g}.npz',r=t.r,k=t.k,
                            **{k:v for k,v in ans.items() if isinstance(v,np.ndarray)},
                            metadata=json.dumps(meta))
        if not ans['success'] or ans['max_residual']>a.tol*2 or ans['min_sk']<=0:
            raise RuntimeError('FFTLog HNC did not converge')
        prev,oldG=ans['gamma'],G
if __name__=='__main__': main()
