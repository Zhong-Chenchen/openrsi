#!/usr/bin/env python3
"""A finite solenoidal field in which a sideband phase rotates RHS interference.

This is a single-time exact Galerkin identity, not a stationary turbulence
sample.  All individual modal energies and helicities are held fixed.
The target is not directly forced for either six-mode ABC or CBA forcing.
"""
import numpy as np
from triad import triad_groups
from check_triad import direct_fft_rhs, grid


def add_pair(u,k,v):
    n=u.shape[1]
    k=np.array(k,dtype=int)
    ix=tuple(k % n)
    neg=tuple((-k) % n)
    u[(slice(None),)+ix] = v
    u[(slice(None),)+neg] = np.conjugate(v)


def make_field(phi,n=24,kf=4):
    u=np.zeros((3,n,n,n),dtype=complex)
    # F velocity and its H sideband; B is independently phase shifted.
    add_pair(u,(0,kf,0),np.array((1,0,0)))
    add_pair(u,(1,-kf,0),np.array((0,0,np.exp(1j*phi))))
    # A second, LL pair, plus the target's nonzero velocity.
    add_pair(u,(0,1,0),np.array((1,0,0)))
    add_pair(u,(1,-1,0),np.array((0,0,1)))
    add_pair(u,(1,0,0),np.array((0,1,0)))
    return u


def main():
    n,kf,nu=24,4,0.1
    targets=np.array([(1,0,0)])
    print('N=%d kf=%d nu=%.1f exact deterministic Fourier polynomial' % (n,kf,nu))
    print(' target=(1,0,0); phase changes one H sideband, with F and target fixed')
    print(' phi/pi  total_E  total_H  |D|^2  LL  FH  2Re(LL.FH*)  |D+|^2  |D-|^2')
    for phi in (0,np.pi/2,np.pi,3*np.pi/2):
        u=make_field(phi,n,kf)
        result=triad_groups(u,kf,targets,nu=nu,source_helicity=True)
        g=result['rhs_groups'][0]
        labels=result['rhs_labels']
        C=result['rhs_cross'][0]
        ll=labels.index('LL')
        fh=labels.index('FH')
        norm=np.sum(abs(result['rhs_total'][0])**2)
        group_ll=np.sum(abs(g[ll])**2)
        group_fh=np.sum(abs(g[fh])**2)
        cross=2*C[ll,fh].real
        hnorm=[]
        for sign in (1,-1):
            projected=result['rhs_helical'][sign][0].sum(axis=0)
            hnorm.append(np.sum(abs(projected)**2))
        k=grid(n)
        kv=np.moveaxis(k,0,-1)
        uv=np.moveaxis(u,0,-1)
        curl=1j*np.cross(kv,uv)
        E=0.5*np.sum(abs(u)**2)
        H=0.5*np.sum(np.conjugate(uv)*curl).real
        fft=direct_fft_rhs(u)[:,1,0,0]-nu*u[:,1,0,0]
        expected=nu**2+2+2*np.cos(phi)
        assert abs(E-5)<1e-12 and abs(H)<1e-12
        assert np.max(abs(fft-result['rhs_total'][0]))<1e-12
        assert abs(norm-expected)<1e-12 and abs(cross-2*np.cos(phi))<1e-12
        assert abs(group_ll-1)<1e-12 and abs(group_fh-1)<1e-12
        assert abs(sum(hnorm)-norm)<1e-12
        print(' %5.1f %8.4f %8.4f %8.4f %5.2f %5.2f %12.4f %8.4f %8.4f' %
              (phi/np.pi,E,H,norm,group_ll,group_fh,cross,*hnorm))
    print('identity: |D|^2=nu^2+2+2 cos(phi); not a stationary time average')
    print('ALL CHECKS PASS')


if __name__=='__main__':
    main()
