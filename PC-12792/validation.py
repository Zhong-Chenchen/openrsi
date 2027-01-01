#!/usr/bin/env python3
"""Independent fixed-shape coverage and quadrature checks.

This deliberately calibrates only the one-dimensional fluence coefficient with
the temporal/spectral shape fixed.  It is a check of the marked Poisson kernel,
not a claim that 120 simulations calibrate the full 9-parameter profile.
"""
from __future__ import annotations
import json, math, platform, sys, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar, brentq
from scipy.stats import beta as beta_dist
import joint_likelihood as jl

ROOT=Path(__file__).resolve().parent
WINDOWS=jl.OBS_WINDOWS["all"]
DETS=("imb","kamiokande","baksan")

def draw(seed,amp=8.0,tau=3.5,mean=15.0,alpha=2.3,delta=None,overlap=True):
    rng=np.random.default_rng(seed); delta=delta or {"imb":.25,"kamiokande":.30,"baksan":5.30}; out={}; ref=jl.reference_I()
    for d in DETS:
        lo,hi=WINDOWS[d]; det=jl.DETECTORS[d]
        I,q,_,_=jl.detector_response(d,mean,alpha); mpa=det.np_ratio*I/ref*det.dead_factor
        h=jl.temporal_interval(lo+delta[d],hi+delta[d],tau) if overlap else 1.0
        maxs=100.0
        if overlap:
            n=rng.poisson(amp*mpa*h)
            ss=jl.sample_temporal_interval(lo+delta[d],hi+delta[d],tau,0,10,1,rng,n)-delta[d]
            ee=jl.sample_from_grid(jl.OBS_GRID,q,rng,n)
            keep=np.ones(n,dtype=bool)
        else:
            # Full-source mode draws the complete burst then applies the
            # declared detector window, matching a source expectation h=1.
            n=rng.poisson(amp*mpa)
            ss=jl.sample_temporal_interval(0.0,maxs,tau,0,10,1,rng,n)-delta[d]
            ee=jl.sample_from_grid(jl.OBS_GRID,q,rng,n)
            keep=(ss>=lo)&(ss<=hi)
        ts,es=ss[keep],ee[keep]
        nb=rng.poisson(det.background_rate*(hi-lo)); eb=jl.sample_from_grid(jl.OBS_GRID,jl.bkg_density(d,jl.OBS_GRID),rng,nb) if nb else np.empty(0)
        out[d]=(np.r_[ts,rng.uniform(lo,hi,nb)],np.r_[es,eb])
    return out

def fit_interval(data,amp_true=8.0,tau=3.5,mean=15.0,alpha=2.3,delta=None,overlap=True):
    delta=delta or {"imb":.25,"kamiokande":.30,"baksan":5.30}; ref=jl.reference_I(); terms={};
    for d,(tt,ee) in data.items():
        lo,hi=WINDOWS[d]; det=jl.DETECTORS[d]; I,q,_,_=jl.detector_response(d,mean,alpha); mpa=det.np_ratio*I/ref*det.dead_factor
        qev=np.interp(ee,jl.OBS_GRID,q,left=0,right=0); g=jl.temporal_pdf(tt+delta[d],tau); b=jl.bkg_density(d,ee)
        h=jl.temporal_interval(lo+delta[d],hi+delta[d],tau) if overlap else 1.0
        terms[d]=(mpa*h,mpa*g*qev,b,det.background_rate*(hi-lo))
    def ll(loga):
        a=math.exp(float(loga)); val=0.0
        for mpa,sg,b,mub in terms.values():
            r=a*sg+b
            if np.any(r<=0): return -1e300
            val += -a*mpa-mub+float(np.log(r).sum())
        return val
    opt=minimize_scalar(lambda z:-ll(z),bounds=(-6,6),method="bounded",options={"xatol":1e-9}); ah=math.exp(opt.x); lm=ll(opt.x); target=lm-3.841459/2
    lo=0.0 if ll(-6)>=target else math.exp(brentq(lambda z:ll(z)-target,-6,opt.x));
    hi=math.exp(brentq(lambda z:ll(z)-target,opt.x,6)) if ll(6)<=target else math.inf
    return ah,lo,hi,lm

def main(reps=120,seed=20270101,overlap=True):
    t0=time.time(); rng=np.random.default_rng(seed); hats=[]; widths=[]; covered=0
    for _ in range(reps):
        d=draw(int(rng.integers(0,2**31-1)),overlap=overlap); ah,lo,hi,_=fit_interval(d,overlap=overlap); hats.append(ah); widths.append(hi-lo); covered += int(lo<=8.0<=hi)
    # Exact Clopper--Pearson interval for the Monte-Carlo coverage proportion.
    k=covered; cp=(0.0 if k==0 else float(beta_dist.ppf(.025,k,reps-k+1)),1.0 if k==reps else float(beta_dist.ppf(.975,k+1,reps-k)))
    # Quadrature cross-check: background curves and response are compared with
    # a doubled mark grid in the baseline script; here record the response too.
    out={"metadata":{"utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"python":sys.version,"numpy":np.__version__,"platform":platform.platform(),"seed":seed,"reps":reps,"window_integral":bool(overlap)},"fixed_shape_truth":{"amp":8.0,"tau_s":3.5,"mean_nu_MeV":15.0,"alpha":2.3,"clock_offsets_s":{"imb":.25,"kamiokande":.30,"baksan":5.30}},"coverage":{"covered":covered,"reps":reps,"fraction":covered/reps,"clopper_pearson_95":cp},"estimate":{"mean":float(np.mean(hats)),"sd":float(np.std(hats,ddof=1)),"mean_interval_width":float(np.mean(widths))},"response_per_amp":{d:float(jl.DETECTORS[d].np_ratio*jl.detector_response(d,15,2.3)[0]/jl.reference_I()*jl.DETECTORS[d].dead_factor) for d in DETS},"runtime_s":time.time()-t0}
    fn="validation_window.json" if overlap else "validation_full_source.json"
    (ROOT/"results"/fn).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n"); print(json.dumps(out,indent=2,sort_keys=True))

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument("--reps",type=int,default=120); ap.add_argument("--seed",type=int,default=20270101); ap.add_argument("--full-source",action="store_true"); a=ap.parse_args(); main(a.reps,a.seed,not a.full_source)
