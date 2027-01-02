#!/usr/bin/env python3
"""Enumerate direct matched slices, temperature coverage and interpolation sensitivity."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.optimize import minimize_scalar
from check import read_curves

def aligned(s, f):
    assert len(s) == len(f)
    mismatch = np.max(abs(s[:,0]-f[:,0]))
    assert mismatch < 0.0001
    return mismatch

def show_pair(label, s, f):
    mismatch = aligned(s, f)
    q, raw = s[:,0], s[:,1]-f[:,1]
    norm = raw/s[:,1]
    r = np.where((q >= 2) & (q <= 3.2))[0]
    j = r[np.argmin(norm[r])]
    print('%s n=%d mismatch=%.8f D-window-min=(%.5f,%.6f) U=(%.6f,%.6f,%.6f)' % (label, len(s), mismatch, q[j], norm[j], raw[j-1], raw[j], raw[j+1]))
    if s.shape[1] >= 4 and f.shape[1] >= 4:
        lo, hi = s[:,2]-f[:,3], s[:,3]-f[:,2]
        print('  three-point U endpoint envelopes', ' '.join('[%.6f,%.6f]' % (lo[k],hi[k]) for k in (j-1,j,j+1)))
        dl = 1-f[:,3]/s[:,2]
        dh = 1-f[:,2]/s[:,3]
        print('  three-point D endpoint envelopes', ' '.join('[%.6f,%.6f]' % (dl[k],dh[k]) for k in (j-1,j,j+1)))

f4 = read_curves('Annalen_Fig4.txt')
for n in (14, 34):
    show_pair('rs=.5 theta=4 N=%d' % n, f4['N=%d, tau=0'%n], f4['N=%d, tau=beta/2'%n])
f2a, f2b = read_curves('Annalen_Fig2a.txt'), read_curves('Annalen_Fig2b.txt')
for p in (' P=1000', 'P=500', 'P=200', 'P=100'):
    show_pair('rs=30 theta=.5 N=14 '+p, f2a[p], f2b[p])
f5a, f5c = read_curves('Annalen_Fig5a.txt'), read_curves('Annalen_Fig5c.txt')
for n in (14,34,70):
    show_pair('rs=50 theta=1 N=%d'%n, f5a['N=%d'%n], f5c['N=%d'%n])
f7, f14 = read_curves('Annalen_Fig7.txt'), read_curves('Annalen_Fig14a.txt')
for t in ('16','8','4','2','1','0.5'):
    title = '{/Symbol Q}='+t
    s, d = f7[title], f14[title]
    mismatch = aligned(s,d)
    q, raw = s[:,0], s[:,1]*d[:,1]
    r = np.where((q >= 2) & (q <= 3.2))[0]
    j = r[np.argmin(d[r,1])]
    print('rs=30 theta=%s N=34 n=%d mismatch=%.8f D-window-min=(%.5f,%.6f) U=(%.6f,%.6f,%.6f)' % (t,len(q),mismatch,q[j],d[j,1],raw[j-1],raw[j],raw[j+1]))

f14b = read_curves('Annalen_Fig14b.txt')['r_s=30']
f14a = f14['{/Symbol Q}=4']
print('rs30 theta4 fig14 panels grid mismatch %.8f max value mismatch %.8f' % (aligned(f14a,f14b), np.max(abs(f14a[:,1]-f14b[:,1]))))

s, f = f5a['N=34'], f5c['N=34']
q = s[:,0]
for interp in (PchipInterpolator,CubicSpline):
    si, fi = interp(q,s[:,1]), interp(q,f[:,1])
    result = minimize_scalar(lambda x: 1-fi(x)/si(x), bounds=(2.43,2.72),method='bounded',options={'xatol':1e-12})
    x = result.x
    uprime = float(si.derivative()(x)-fi.derivative()(x))
    print('rs50 N34 %s D-min q %.9f D %.9f U-prime %.9f optimizer-success=%s' % (interp.__name__,x,result.fun,uprime,result.success))
    print('  U(x-0.01),U(x),U(x+0.01) %.9f %.9f %.9f' % tuple(float(si(y)-fi(y)) for y in (x-.01,x,x+.01)))
