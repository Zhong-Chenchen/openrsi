#!/usr/bin/env python3
"""Compare available block histogram data at a pair of finite system sizes."""
import argparse
import numpy as np


def curves(prefixes):
    out=[]
    r0=r1=None
    for p in prefixes:
        a=np.genfromtxt(p+'_g.csv',delimiter=',',names=True)
        blocks=np.unique(a['block'])
        first=a[a['block']==blocks[0]]
        r0,r1=first['r_low'],first['r_high']
        out.extend([a['g'][a['block']==b] for b in blocks])
    return (r0+r1)/2,np.array(out)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--small',nargs='+',required=True)
    ap.add_argument('--large',nargs='+',required=True)
    args=ap.parse_args()
    r,a=curves(args.small)
    q,b=curves(args.large)
    n=min(len(r),len(q))
    assert np.max(abs(r[:n]-q[:n]))<1e-10
    a,b=a[:,:n],b[:,:n]
    delta=a.mean(axis=0)-b.mean(axis=0)
    se=np.sqrt(a.var(axis=0,ddof=1)/len(a)+b.var(axis=0,ddof=1)/len(b))
    mask=(r[:n]>=0.5)&(r[:n]<=5.0)
    print(f"RMS g_small-g_large over 0.5<=r<=5: {np.sqrt(np.mean(delta[mask]**2)):.6f}")
    for target in (1.025,1.525,1.725,2.625,3.525,4.525):
        i=np.argmin(abs(r[:n]-target))
        print(f"r={r[i]:.3f} g_small={a[:,i].mean():.5f} g_large={b[:,i].mean():.5f} "
              f"difference={delta[i]:+.5f} approx_combined_block_SEM={se[i]:.5f}")
    print("The SEM assumes roughly independent blocks; only two sizes do not define an infinite-size limit.")


if __name__=='__main__':
    main()
