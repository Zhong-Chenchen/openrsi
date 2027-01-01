#!/usr/bin/env python3
"""Compare HNC convergence, independent FFTLog transform, and 1978 table OCR."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from hnc_fftlog import FFTLogHankel
P=Path('baseline/results')
states=[1,10,36,90]
rref=np.array([1.17,1.30,1.44,1.57,1.70,1.84,1.97,2.10,2.24,2.37,2.50,2.64,2.77,2.90,3.04,3.17,3.31,3.44,3.57])
gref=np.array([.01,.12,.67,1.53,2.20,1.96,1.61,1.25,.98,.80,.70,.65,.66,.72,.83,.99,1.14,1.24,1.25])
# NASA scan OCR reads HNC(1.70)=2.20; may be a scan or table error.
kref=np.array([.75,.90,1.06,1.22,1.53,1.69,1.85,2.00,2.16,2.32,2.63,2.79,2.95,3.10,3.26,3.42,3.57,3.73,3.89,4.04,4.20,4.36,4.52,4.67,4.83,4.99,5.14,5.30,5.46,5.62,5.77,5.93,6.09,6.24,6.40,6.56,6.72,6.87,7.03,7.19,7.34,7.50])
sref=np.array([.01,.01,.01,.02,.03,.04,.05,.06,.09,.12,.24,.34,.51,.78,1.18,1.69,2.14,2.26,2.07,1.75,1.45,1.23,1.06,.94,.85,.79,.75,.73,.71,.71,.72,.73,.76,.80,.84,.90,.96,1.03,1.10,1.15,1.19,1.20])
rows={}
for G in states:
    b=np.load(P/'N2048_R40_a10'/f'G{G}.npz')
    base_r,base_k=b['r'],b['k']
    # Compare numerical resolutions on common physical intervals.
    conv={}
    for d in ['N768_R30','N1536_R30_a10','N1024_R40_a07','N1536_R60_a14']:
        o=np.load(P/d/f'G{G}.npz')
        rp=np.linspace(.5,8,1000);kp=np.linspace(.5,8,1000)
        interp=lambda x,y,z:CubicSpline(x,y)(z)
        conv[d]={'g_maxabs':float(np.max(abs(interp(base_r,b['g'],rp)-interp(o['r'],o['g'],rp)))),
                 'S_maxabs':float(np.max(abs(interp(base_k,b['sk'],kp)-interp(o['k'],o['sk'],kp))))}
    # Fourier--Bessel c_short sampled on log grid, with even Taylor expansion
    # at the origin and zero short-range part beyond the Bessel domain.
    t=FFTLogHankel(8192,1e-8,3000.)
    cs=np.empty_like(t.r); mid=(t.r>=base_r[0])&(t.r<=base_r[-1]);below=t.r<base_r[0]
    cs[mid]=CubicSpline(base_r,b['cshort'])(t.r[mid]);cs[~(mid|below)]=0.
    coeff=np.polynomial.polynomial.polyfit(base_r[:12]**2,b['cshort'][:12],2)
    cs[below]=np.polynomial.polynomial.polyval(t.r[below]**2,coeff)
    cft=t.forward(cs)-2*np.pi*G*__import__('scipy').special.erfc(t.k/2)/t.k
    sfft=1/(1-cft/np.pi)
    sample_mask=(base_k >= .2)&(base_k <= 12)
    sample=base_k[sample_mask]
    # Compare exactly at the Fourier--Bessel nodes; interpolating its coarser
    # k grid adds spurious peak errors.  This is not a nonlinear re-solve.
    fferr=np.max(abs(CubicSpline(t.k,sfft)(sample)-b['sk'][sample_mask]))
    meta=json.loads(str(b['metadata']))
    rows[str(G)]={'meta':meta,'convergence':conv,'fftlog_S_maxabs_k_0p2_to_12':float(fferr)}
    if G==90:
        gp=CubicSpline(base_r,b['g'])(rref);sp=CubicSpline(base_k,b['sk'])(kref)
        good=np.arange(len(rref))!=4
        rows['90']['OCR_HNC_g']={'data':list(map(list,zip(rref.tolist(),gref.tolist(),gp.tolist()))),
                'max_abs_excluding_ambiguous':float(np.max(abs(gp[good]-gref[good]))),
                'r1p70_ambiguous_OCR_2p20_prediction':float(gp[4])}
        rows['90']['OCR_HNC_S']={'data':list(map(list,zip(kref.tolist(),sref.tolist(),sp.tolist()))),
                'max_abs':float(np.max(abs(sp-sref))),'rmse':float(np.sqrt(np.mean((sp-sref)**2)))}
        # Values transcribed from the automatically indexed OCR.  N=100 in the original MC.
        rows['90']['OCR_MC_examples']={'g_at_1p80_table_2p63':float(CubicSpline(base_r,b['g'])(1.80)),
                                      'S_at_3p66_table_3p37':float(CubicSpline(base_k,b['sk'])(3.66))}
print(json.dumps(rows,indent=2))
