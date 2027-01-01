#!/usr/bin/env python3
"""Reproduce the public numerical baseline in arXiv:2308.01403.

Only tables and analytic curves printed in the paper are used; no Garching
model file is downloaded.  Every number is recomputed with scipy quadrature.
"""
from __future__ import annotations
import json, math, platform, sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.stats import poisson

ROOT = Path(__file__).resolve().parents[1]
Q, ME = 1.293, 0.511
DIST_CM = 50.0 * 3.0856775814913673e21
ERG_PER_MEV = 1.602176634e-6

def sigma_ibd(enu):
    enu = np.asarray(enu, dtype=float)
    ee = enu - Q
    out = np.zeros_like(enu)
    ok = ee > ME
    ev = enu[ok]
    beta = -0.07056 + 0.02018*np.log(ev) - 0.001953*np.log(ev)**3
    out[ok] = 1e-43 * ee[ok] * np.sqrt(ee[ok]**2 - ME**2) * ev**beta
    return out if out.ndim else float(out)

def eta_imb(e):
    x = np.asarray(e, dtype=float)/10.0
    y = np.where((x > 1.9) & (x < 7.6), 0.3975*x - 0.02625*x*x - 0.59,
                 np.where(x >= 7.6, 0.915, 0.0))
    return np.maximum(y, 0.0)

def eta_kam(e):
    x = np.asarray(e, dtype=float)
    den = 12.0 - 7.0*x + x*x
    y = np.where(x > 4.0, 0.932/np.sqrt(1.0 + (34.0/np.maximum(den, 1e-12))**2), 0.0)
    return y

def eta_bak(e):
    x = np.asarray(e, dtype=float)
    return 0.8*(1.0-np.exp(-(np.maximum(x,0.0)/10.17)**9))

def eta_lsd(e):
    x = np.asarray(e, dtype=float)
    return np.where(x>3.7, (1.0 + 1.9684 - 1.124*x + 0.16*x*x)**(-1.0/2.3), 0.0)

def b_kam(e):
    x=np.asarray(e,float)
    return 0.84*x/(4.0+(x-6.0)**2)**3 + 0.001/(5.0+(x-12.0)**2)

def b_bak(e):
    x=np.asarray(e,float)
    return np.where((x>0)&(x<50), 1e-3*((13.3/x)**11 + (20.9/(50.0-x))**6)**(-0.2), 0.0)

def gamma_pdf(enu, mean, alpha=2.0):
    from scipy.special import gamma
    k=alpha+1.0; scale=mean/k
    e=np.asarray(enu,float)
    return np.where(e>0, e**(k-1)*np.exp(-e/scale)/(gamma(k)*scale**k), 0.0)

def response(det, mean=12.0, deadtime=True):
    pars={'IMB':(4.55e32,eta_imb,1.27), 'KII':(1.43e32,eta_kam,0.60),
          'Baksan':(1.87e31,eta_bak,0.72), 'LSD':(8.43e30,eta_lsd,0.15)}
    np_, eta, _ = pars[det]
    def f(e): return float(gamma_pdf(e,mean)*sigma_ibd(e)*eta(e-Q))
    fluence=(1e52/ERG_PER_MEV/mean)/(4*math.pi*DIST_CM**2)
    val=quad(f,Q+ME,100,epsabs=0,epsrel=2e-9,limit=300)[0]*np_*fluence
    if det=='IMB' and deadtime: val*=0.86
    return val

def integrate_background(fn,T):
    return quad(lambda e: float(fn(e)),0,100,epsabs=1e-12,epsrel=1e-9,limit=300)[0]*T

def main():
    bkg13={'KII':integrate_background(b_kam,13.0),'Baksan':integrate_background(b_bak,13.0)}
    bkg6={'KII':integrate_background(b_kam,6.0),'Baksan':integrate_background(b_bak,6.0)}
    probs={
      'Baksan_ge2_7to13': float(poisson.sf(1,0.034*6.0)),
      'Baksan_ge2_13': float(poisson.sf(1,0.034*13.0)),
      'KII_ge3_7to13': float(poisson.sf(2,0.0219*6.0)),
      'KII_ge1_7to13_Nhit_ge30': float(poisson.sf(0,0.00118*6.0)),
    }
    out={'environment':{'python':sys.version,'numpy':np.__version__,'platform':platform.platform()},
         'background_integrals_13s':bkg13,'background_integrals_6s':bkg6,
         'paper_background_means':{'KII_13s':0.187*13,'KII_6s':0.187*6,'Baksan_13s':0.034*13,'Baksan_6s':0.034*6},
         'observed_counts':{'KII':12,'Baksan':6,'IMB':8},'late_counts':{'KII':3,'Baksan':2},
         'quoted_poisson_probabilities':probs,
         'response_events_per_1e52erg_mean12':{d:response(d,12.0) for d in ('IMB','KII','Baksan','LSD')},
         'response_events_per_1e52erg_mean15':{d:response(d,15.0) for d in ('IMB','KII','Baksan','LSD')}}
    outpath=ROOT/'results'/'baseline.json'; outpath.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps(out,indent=2,sort_keys=True))

if __name__=='__main__': main()
