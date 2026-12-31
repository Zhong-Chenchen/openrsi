#!/usr/bin/env python3
"""Reproduce the PC-16146 study from the *publicly supplied* article archive.

No paper PDFs or individual third-party resonance coordinates are redistributed.
The script opens only three explicitly named tar members and converts them to SVG
inside a temporary directory.  See submission/solution.md for all conventions.
"""
import argparse
import hashlib
import io
import platform
import subprocess
import tarfile
import tempfile
from pathlib import Path

import numpy as np
import scipy
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.signal import find_peaks
from scipy.special import roots_legendre

from explore_vector import COLORS, NS, POINTS, read_curve, read_spectrum
import xml.etree.ElementTree as ET

ARCHIVE_SHA = '21d3c5ed5fde58eee54d7327af5de570f958742492604554dc882a1bac64277a'
MEMBERS = {
    'fig05a.pdf':'4054b9e82ecf0c60a347142b48f5d48a971cce00cebffe4add1b51d62d2b88bb',
    'fig05b.pdf':'95343a9a9b975d95fefb16845ffd8517024b83ae9fae2e147f0445c8c50bd17a',
    'fig08a.pdf':'0d75c4b73ef4d9f14e859a614dba0a129bc88072578dd6891e4baeabaf0e3ac4',
}
Q = 5000/5560                 # R=1; original plotter's half-unit lattice
GAMMA = 0.57619              # article Table VII, converged n=4
ALPHA_REF = 1.1888           # article Table I; not a theorem for this strip
SEED = 16146


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unpack_vectors(archive, folder):
    raw=Path(archive).read_bytes()
    if sha(raw) != ARCHIVE_SHA:
        raise ValueError('source archive checksum mismatch; inspect the source version')
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tar:
        for name,expected in MEMBERS.items():
            member=tar.getmember(name)
            if not member.isfile(): raise ValueError('unexpected archive member type')
            data=tar.extractfile(member).read()
            if sha(data) != expected: raise ValueError('figure checksum mismatch: '+name)
            pdf=folder/name; pdf.write_bytes(data)
            subprocess.run(['pdftocairo','-svg',str(pdf),str(folder/(name+'.svg'))],check=True)
    return folder/'fig05a.pdf.svg',folder/'fig05b.pdf.svg',folder/'fig08a.pdf.svg'


def four_bounce(d):
    """Symmetry-reduced length of 0123; solve its convex KKT equation."""
    s=d/(2*np.sqrt(2))
    def equation(lam): return 2*s*s/(1+2*lam)**2+s*s/(1+lam)**2-1
    lam=brentq(equation,0,2*d,xtol=1e-14)
    a=s/(1+2*lam); b=s/(1+lam)
    return 2*np.hypot(s-b,s-a),a,b


def orbit(d):
    l2,_,_=four_bounce(d)
    return np.array([d-2,d-np.sqrt(3),l2])


def independent_orbit(d):
    """Unconstrained symmetry *not* imposed: optimize 12 Cartesian variables."""
    c=d/(2*np.sqrt(2))*np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1.]],float)
    start=np.roll(c,1,axis=0)+np.roll(c,-1,axis=0)-2*c
    start/=np.linalg.norm(start,axis=1)[:,None]
    def objective(x):
        p=c+x.reshape(4,3); delta=p-np.roll(p,1,axis=0)
        length=np.linalg.norm(delta,axis=1); u=delta/length[:,None]
        return length.sum(),(u-np.roll(u,-1,axis=0)).ravel()
    def constraint(x): return 1-np.sum(x.reshape(4,3)**2,axis=1)
    def jac(x): return -2*np.einsum('ij,ik->ijk',np.eye(4),x.reshape(4,3)).reshape(4,12)
    result=minimize(objective,start.ravel(),jac=True,method='SLSQP',
                    constraints={'type':'ineq','fun':constraint,'jac':jac},
                    options={'ftol':1e-12,'maxiter':400})
    normal=result.x.reshape(4,3); p=c+normal
    diff=np.roll(p,-1,axis=0)-p; direction=diff/np.linalg.norm(diff,axis=1)[:,None]
    grad=np.roll(direction,1,axis=0)-direction
    tangential=grad-np.sum(grad*normal,axis=1)[:,None]*normal
    return result.fun/4,np.max(np.abs(constraint(result.x))),np.max(np.linalg.norm(tangential,axis=1)),result.success


def fig8_curves(svg):
    colors=['100%,0%,0%','0%,100%,0%','0%,0%,100%','100%,0%,100%']
    curves={}
    for maximum,color in zip([2000,3000,4000,5000],colors):
        coords=[]
        for e in ET.parse(svg).iter(NS+'path'):
            if 'stroke:rgb('+color+')' in e.get('style',''):
                coords.extend(tuple(map(float,p)) for p in POINTS.findall(e.get('d','')))
        a=np.array(coords); start=np.flatnonzero(a[:,0]==610)
        if not len(start): raise ValueError('Fig. 8(a) axis calibration not found')
        a=a[start[0]:]
        x=1.05+(a[:,0]-610)*.5/2840
        y=1.10+(a[:,1]-420)*.6/1980
        if np.any(np.diff(x)<0): raise ValueError('non-monotone Fig. 8(a) curve')
        curves[maximum]=(x,y)
    return curves


def selected(a,c):
    return np.sort(a[(a[:,1]>-c)&(a[:,1]<0),0])


def countfit(points, maximum, stride=1):
    x=np.arange(stride,maximum+1,stride,dtype=float)
    y=np.searchsorted(points,x,side='right').astype(float)
    def obj(p):
        v=(x/maximum)**p; norm=v@v; amp=y@v/norm
        return np.mean((y-amp*v)**2)
    ans=minimize_scalar(obj,bounds=(.5,2.5),method='bounded',options={'xatol':1e-12})
    v=(x/maximum)**ans.x; amp=y@v/(v@v)
    m=x>=maximum*.2
    rr=y[m]/(amp*v[m])-1
    return ans.x,amp,np.sqrt(np.mean(rr**2)),np.max(np.abs(rr)),int(y[-1])


def hist_fft(points,lo,hi,nfft):
    v=points[(points>lo)&(points<hi)]
    ind=np.rint(v/Q).astype(int)
    k=ind*Q; w=.5-.5*np.cos(2*np.pi*(k-lo)/(hi-lo))
    h=np.bincount(ind,weights=w,minlength=5561)
    f=2*np.pi*np.fft.rfftfreq(nfft,d=Q)
    z=np.abs(np.fft.rfft(h,nfft))/h.sum()
    return f,z,ind,w


def peak_data(f,z,pred):
    out=[]
    for expected in pred:
        region=np.flatnonzero(np.abs(f-expected)<.004)
        ix=region[np.argmax(z[region])]
        out.append((f[ix],z[ix]))
    region=np.flatnonzero((f>.8)&(f<1.5))
    loc,_=find_peaks(z[region]); ix=region[loc]
    ix=sorted(ix,key=lambda i:z[i],reverse=True)
    return out,[(f[i],z[i]) for i in ix[:5]]


def surrogate(points,pred,n=500):
    """Uniformize positions inside 50-wide K blocks, preserving all block counts."""
    lo,hi=50,4950; nfft=2**17
    f,z,ind,_=hist_fft(points,lo,hi,nfft)
    regions=[np.flatnonzero(np.abs(f-t)<.004) for t in pred]
    observed=np.array([np.max(z[r]) for r in regions]); hits=np.zeros(3,int); joint=0
    rng=np.random.default_rng(SEED)
    blocks=np.floor((ind*Q)/50).astype(int)
    left=np.ceil(blocks*50/Q).astype(int)
    right=np.ceil((blocks+1)*50/Q).astype(int)
    for _ in range(n):
        sample=rng.integers(left,right); k=sample*Q
        weight=.5-.5*np.cos(2*np.pi*(k-lo)/(hi-lo))
        h=np.bincount(sample,weights=weight,minlength=5561)
        y=np.abs(np.fft.rfft(h,nfft))/np.sum(weight)
        trial=np.array([np.max(y[r]) for r in regions])
        hits+=(trial>=observed)
        joint+=np.all(trial>=observed)
    return observed,hits,joint


def response_check():
    # Independent continuous Gauss-Legendre quadrature and least-squares replay.
    nodes,weights=roots_legendre(2048); x=(nodes+1)/2; w=weights/2
    a=ALPHA_REF; phase=.37; ell=8.; maximum=50.; eps=1e-4
    basis=x**a; mu=np.sum(w*basis**2*np.log(x))/np.sum(w*basis**2)
    g=np.cos(ell*maximum*x+phase)
    derivative=np.sum(w*basis**2*(np.log(x)-mu)*g)/np.sum(w*basis**2*(np.log(x)-mu)**2)
    def fitted(e):
        target=basis*(1+e*g)
        def obj(p):
            v=x**p; amp=np.sum(w*target*v)/np.sum(w*v*v)
            return np.sum(w*(target-amp*v)**2)
        return minimize_scalar(obj,bounds=(a-.05,a+.05),method='bounded',options={'xatol':1e-14}).x
    finite=(fitted(eps)-fitted(-eps))/(2*eps)
    leading=(2*a+1)**2*np.sin(ell*maximum+phase)/(ell*maximum)
    return derivative,finite,leading


def three_harmonic_test(points,frequencies,maximum):
    """Restricted additive constant-amplitude sine model for the plotted count."""
    k=np.arange(1,maximum+1,dtype=float)
    y=np.searchsorted(points,k,side='right').astype(float)
    h=np.column_stack([column for f in frequencies for column in (np.cos(f*k),np.sin(f*k))])
    def solve(alpha,augmented):
        base=(k/maximum)**alpha
        matrix=np.column_stack((base,h)) if augmented else base[:,None]
        beta=np.linalg.lstsq(matrix,y,rcond=None)[0]
        residual=y-matrix@beta
        return np.mean(residual**2),beta
    out=[]
    for augmented in (False,True):
        opt=minimize_scalar(lambda a:solve(a,augmented)[0],bounds=(.5,2.5),
                            method='bounded',options={'xatol':1e-12})
        mse,beta=solve(opt.x,augmented)
        amp=sum(np.hypot(beta[i],beta[i+1]) for i in (1,3,5)) if augmented else 0
        out.append((opt.x,np.sqrt(mse),amp))
    return out


def study(archive,nsurrogate):
    print('PC-16146 reproducibility output; Python',platform.python_version(),
          'NumPy',np.__version__,'SciPy',scipy.__version__)
    print('input archive SHA256',ARCHIVE_SHA,'; RNG seed',SEED,'; simulations',nsurrogate)
    print('\nGEOMETRY (R=1; reduced lengths; full periods are 2, 3, 4 times these)')
    for d in [4,6,8,10]:
        lengths=orbit(d)
        print('d/R=%2d: 0 %.9f  1 %.9f  2 %.9f'%(d,*lengths))
    for d in [4,10]:
        length,bound,tangent,success=independent_orbit(d)
        delta=abs(length-orbit(d)[2])
        print('independent Cartesian SLSQP d=%d: length=%.9f abs_delta=%.3g ball=%.3g tangent=%.3g success=%s'%(d,length,delta,bound,tangent,success))
        assert success and delta<1e-8 and bound<1e-8 and tangent<1e-6
    assert np.max(np.abs(orbit(4)-[2,2.26795,2.31059]))<5e-6
    with tempfile.TemporaryDirectory(prefix='pc16146-') as td:
        a_svg,b_svg,e_svg=unpack_vectors(archive,Path(td))
        a,raw=read_spectrum(a_svg)
        assert len(a)==32725 and a[:,0].min()>=0 and a[:,0].max()<=5000.01
        nearest=np.rint(a[:,0]/Q)*Q
        print('\nEXTRACTION: %d paired red plus markers; grid q=%.12f; max SVG grid mismatch=%.6f k'%(len(a),Q,np.max(abs(a[:,0]-nearest))))
        print('actual visible graph region: 0<=k<=5000 and -0.46<=Im(k)<=-0.2')
        fig8=fig8_curves(e_svg)
        print('\nFIG. 8(a) BASELINE: unweighted count-space fit at integer k; fig8 is independent vector line')
        print(' C    Kmax   N(Kmax)  fit_alpha  published_alpha  difference   rms_relative_20_to_100_percent')
        for c in [.34,.35,.37,.40]:
            p=selected(a,c)
            for maximum in [2000,3000,4000,5000]:
                fitted,_,rms,_,count=countfit(p,maximum)
                fx,fy=fig8[maximum]; published=np.interp(2*c/GAMMA,fx,fy)
                print(' %.2f %5d %8d   %.6f      %.6f      %+.6f       %.5f'%(c,maximum,count,fitted,published,fitted-published,rms))
                assert abs(fitted-published)<.007
        print('reference 1+d_H=%.4f from source, conditional rather than an established strip limit'%ALPHA_REF)
        print('\nFIG. 5(b) CROSS-CHECK: median and 95%% absolute relative count differences, K=200..4900 in steps of 50')
        kval=np.arange(200,4901,50)
        for label in [.28,.34,.35,.36,.37,.45]:
            x,y=read_curve(b_svg,COLORS[label]); curve=10**np.interp(np.log10(kval),np.log10(x),np.log10(y))
            cs=[label] if label!=.45 else [.40,.45]
            for c in cs:
                reconstructed=np.searchsorted(selected(a,c),kval,side='right'); rel=(reconstructed-curve)/curve
                print(' curve_label=%.2f  marker_C=%.2f  median=%.6f  p95=%.6f  signed_mean=%+.6f'%(label,c,np.median(abs(rel)),np.quantile(abs(rel),.95),np.mean(rel)))
                if label!=.45: assert np.median(abs(rel))<.008
                if label==.45 and c==.40: assert np.median(abs(rel))<.008
                if label==.45 and c==.45: assert np.median(abs(rel))>.02
        print('\nFIG. 5(b) C=0.45 candidate scan against Fig. 5(a), 0.375..0.445 in increments of 0.000125')
        x,y=read_curve(b_svg,COLORS[.45]); target=10**np.interp(np.log10(kval),np.log10(x),np.log10(y))
        scan=[]
        for c in np.arange(.375,.4450001,.000125):
            count=np.searchsorted(selected(a,c),kval,side='right')
            scan.append((np.sqrt(np.mean(((count-target)/target)**2)),c))
        error,c=min(scan); print(' best marker strip C=%.6f  relative_RMS=%.6f'%(c,error)); assert abs(c-.40)<.003
        print('\nFIT AND STRIP SENSITIVITY: C=0.35 and +/- 0.00004 (SVG y quantization)')
        for c in [.34996,.35,.35004]:
            vals=[countfit(selected(a,c),k)[0] for k in [2000,3000,4000,5000]]
            print(' C=%.5f alpha='%c,' '.join('%.6f'%v for v in vals))
        print('\nDETRENDING SENSITIVITY: same C=0.35, integer K=100..5000')
        kval=np.arange(100,5001,dtype=float)
        counts=np.searchsorted(selected(a,.35),kval,side='right')
        def unlogged(alpha):
            v=(kval/5000)**alpha; amplitude=v@counts/(v@v)
            return np.mean((counts-amplitude*v)**2)
        rawfit=minimize_scalar(unlogged,bounds=(.5,2.5),method='bounded',options={'xatol':1e-12}).x
        logfit=np.polyfit(np.log(kval),np.log(counts),1)[0]
        print(' unweighted count-space alpha=%.6f; unweighted log-count-space alpha=%.6f'%(rawfit,logfit))
        print('\nALIASED FOURIER PEAKS: normalized Hann weighted amplitudes')
        fold=2*np.pi/Q; pred=orbit(10)-fold
        print(' length spacing 2pi/q=%.9f; Nyquist length=%.9f'%(fold,fold/2))
        print(' predicted reduced lengths:', ' '.join('%.9f'%v for v in orbit(10)))
        print(' predicted aliases:        ', ' '.join('%.9f'%v for v in pred))
        print(' hypothetical L2-L1 beat period: %.6f; a linear count need not contain this beat'%(2*np.pi/(orbit(10)[2]-orbit(10)[1])))
        for c in [.34,.35,.37]:
            points=selected(a,c)
            for lo,hi in [(50,2450),(2550,4950),(50,4950)]:
                f,z,ind,w=hist_fft(points,lo,hi,2**19)
                peaks,top=peak_data(f,z,pred)
                print(' C=%.2f K=[%d,%d] count=%d Fourier resolution=%.6f'%(c,lo,hi,len(ind),2*np.pi/(hi-lo)))
                print('  local peaks:', '  '.join('%.6f/%.6f'%(x,y) for x,y in peaks))
                print('  top 3 in [0.8,1.5]:','  '.join('%.6f/%.6f'%(x,y) for x,y in top[:3]))
                assert all(abs(x-t)<.004 for (x,_),t in zip(peaks,pred))
                assert all(any(abs(x-t)<.004 for t in pred) for x,_ in top[:3])
                if c==.35 and lo==50 and hi==4950:
                    for target in pred:
                        direct=abs(np.sum(w*np.exp(1j*target*ind*Q)))/w.sum()
                        interp=np.interp(target,f,z)
                        print('  direct DFT target=%.6f amplitude=%.8f FFT_interp=%.8f'%(target,direct,interp))
                        assert abs(direct-interp)<2e-6
        obs,hits,joint=surrogate(selected(a,.35),pred,nsurrogate)
        print('\nCONDITIONAL NULL: randomize each marker position within its 50-wide K block; seed=%d n=%d'%(SEED,nsurrogate))
        print(' observed target-band maxima:', ' '.join('%.6f'%v for v in obs))
        print(' null exceedance counts:',*hits,'; joint:',joint)
        print(' Monte Carlo p=(hits+1)/(n+1); null is an artificial within-block independence model, not a physical confidence level')
        print('\nRESTRICTED THREE-HARMONIC TEST: N=A(K/Kmax)^alpha plus constant sin/cos terms at the three predicted aliases')
        print(' C=0.35; fit uses integer K=1..Kmax, with 6 freely fitted harmonic coefficients')
        for maximum in (2000,3000,4000,5000):
            baseline,augmented=three_harmonic_test(selected(a,.35),pred,maximum)
            print(' K=%d alpha_base=%.9f alpha_aug=%.9f RMS_base=%.6f RMS_aug=%.6f sum_amplitudes=%.6f'%
                  (maximum,baseline[0],augmented[0],baseline[1],augmented[1],augmented[2]))
            assert abs(augmented[0]-baseline[0])<.00001
        print(' This only rejects the specified constant-amplitude additive model; it does not exclude a full cycle expansion or strip-crossing mechanism.')
        print('\nLINEAR-RESPONSE CHECK (synthetic continuum N=K^alpha[1+eps*cos(8K+0.37)])')
        analytic,finite,leading=response_check()
        print(' derivative d(alpha_fit)/d(eps): analytic=%.9f finite_difference=%.9f high_frequency_leading=%.9f'%(analytic,finite,leading))
        assert abs(analytic-finite)<2e-5
        print('\nPASS: all internal cross-checks above; no official checking program for this problem.')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--archive',required=True,help='arXiv:1008.0718 source archive (gzip tar)')
    p.add_argument('--surrogates',type=int,default=500)
    args=p.parse_args()
    if args.surrogates<1: p.error('--surrogates must be positive')
    study(args.archive,args.surrogates)
