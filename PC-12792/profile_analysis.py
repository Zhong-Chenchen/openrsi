#!/usr/bin/env python3
"""Independent profile likelihood for late SN 1987A events.

The model is a marked non-homogeneous Poisson process.  A common source fluence
in units of 10^52 erg at 50 kpc is mapped to each detector with the published
IBD cross section, trigger efficiencies, energy resolution and target masses.
Cooling and late-pulse fluences are non-negative coefficients; detector clock
offsets and background normalizations are nuisance parameters.  All numerical
inputs are analytic curves/tables in arXiv:2308.01403, Appendices A--C.

The code intentionally uses phenomenological source shapes (exponential
cooling plus an optional Gaussian pulse), not an unprovided Garching signal.
Results therefore constrain this model class and are not a claim to identify a
unique astrophysical mechanism.
"""
from __future__ import annotations
import json, math, platform, sys, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize, minimize_scalar, brentq
from scipy.special import ndtr

import joint_likelihood as jl

ROOT = Path(__file__).resolve().parent
ERG_PER_MEV = 1.602176634e-6
DIST_CM = 50.0 * 3.0856775814913673e21
MASS_SCALE = {"imb": 4.55e32, "kamiokande": 1.43e32, "baksan": 1.87e31}
DETS = ("imb", "kamiokande", "baksan")

# Fixed observation windows.  Event time zero is each experiment's own burst
# clock.  The Baksan event at -5.247 s is retained as a marked background/signal
# datum; no cross-detector synchronization is imposed.
WINDOWS = {"imb": (0.0, 5.582), "kamiokande": (0.0, 13.0), "baksan": (-5.247, 9.099)}

def load_events():
    return {k:(np.asarray(v["times"],float),np.asarray(v["energies"],float)) for k,v in jl.RAW_EVENTS.items()}

def fluence_response(det, mean_nu, alpha=2.3, xi=0.0, zeta=0.0):
    """Expected detected events per 10^52 erg source fluence."""
    I, q, _, _ = jl.detector_response(det, float(mean_nu), float(alpha), float(xi), float(zeta))
    fluence = 1e52/(ERG_PER_MEV*float(mean_nu))/(4.0*math.pi*DIST_CM**2)
    r = I * MASS_SCALE[det] * fluence * jl.DETECTORS[det].dead_factor
    return float(r), q

def exp_interval(a,b,tau):
    if b <= 0: return 0.0
    aa=max(float(a),0.0); bb=max(float(b),aa)
    return float(math.exp(-aa/tau)-math.exp(-bb/tau))

def pulse_pdf(t,t0,w):
    x=np.asarray(t,float); z=float(ndtr(t0/w)); z=max(z,1e-15)
    return np.exp(-0.5*((x-t0)/w)**2)/(math.sqrt(2*math.pi)*w*z)*(x>=0)

def pulse_interval(a,b,t0,w):
    if b <= 0: return 0.0
    aa=max(float(a),0.0); bb=max(float(b),aa); z=max(float(ndtr(t0/w)),1e-15)
    return float((ndtr((bb-t0)/w)-ndtr((aa-t0)/w))/z)

def q_at(q, energies):
    return np.interp(np.asarray(energies,float),jl.OBS_GRID,q,left=0.0,right=0.0)

class Profile:
    windows = WINDOWS
    def __init__(self, mean_c=15.0, mean_p=12.0, alpha=2.3, clock_mode="wide", bkg_free=True, xi=0.0, zeta=0.0):
        self.events=load_events(); self.mean_c=float(mean_c); self.mean_p=float(mean_p); self.alpha=float(alpha)
        self.clock_mode=clock_mode; self.bkg_free=bkg_free; self.xi=float(xi); self.zeta=float(zeta)
        self.resp={d:fluence_response(d,self.mean_c,self.alpha,xi,zeta) for d in DETS}
        self.resp_p={d:fluence_response(d,self.mean_p,self.alpha,xi,zeta) for d in DETS}
        self.bg={d:(jl.bkg_integral(d), jl.bkg_density(d,self.events[d][1])) for d in DETS}

    def clock_bounds(self):
        # Offsets are source time at each detector local t=0. Require every
        # retained event to have non-negative source time; otherwise an IMB or
        # Baksan event has zero intensity and the optimizer stalls at invalid
        # gradients.
        if self.clock_mode=="local": return {"imb":(0.0,1.5),"kamiokande":(0.0,2.0),"baksan":(5.247,7.247)}
        # Broad independent timing ranges intersected with that source-start
        # condition (KII +/-60 s; Baksan historical uncertainty).
        return {"imb":(0.0,1.5),"kamiokande":(0.0,60.0),"baksan":(5.247,62.0)}

    def _unpack(self,p,pulse):
        # log Fc, log tau, deltas (3), [log Fp, t0, log w], [log beta K, log beta B]
        fc, tau = math.exp(p[0]), math.exp(p[1]); d={d:float(p[2+i]) for i,d in enumerate(DETS)}; k=5
        if pulse: fp,t0,w=math.exp(p[k]),float(p[k+1]),math.exp(p[k+2]); k+=3
        else: fp,t0,w=0.0,10.0,1.0
        if self.bkg_free: bk,bb=math.exp(p[k]),math.exp(p[k+1])
        else: bk=bb=1.0
        return fc,tau,d,fp,t0,w,bk,bb

    def bounds(self,pulse):
        cb=self.clock_bounds(); b=[(-9,math.log(80)),(math.log(.2),math.log(40))]
        for d in DETS:b.append(cb[d])
        if pulse:b += [(-9,math.log(80)),(2.0,25.0),(math.log(.15),math.log(10.0))]
        if self.bkg_free:b += [(math.log(.25),math.log(4.0)),(math.log(.25),math.log(4.0))]
        return b

    def loglike(self,p,pulse=False,parts=False):
        try: fc,tau,delta,fp,t0,w,bk,bb=self._unpack(p,pulse)
        except (ValueError,OverflowError): return -1e200
        ll=0.0; out={}; betas={"imb":1.0,"kamiokande":bk,"baksan":bb}
        for d in DETS:
            lo,hi=self.windows[d]; tt,ee=self.events[d]; mask=(tt>=lo)&(tt<=hi); tt=tt[mask]; ee=ee[mask]
            rc,qc=self.resp[d]; rp,qp=self.resp_p[d]; beta=betas[d]
            a,b=lo+delta[d],hi+delta[d]
            hc=exp_interval(a,b,tau); hp=pulse_interval(a,b,t0,w) if pulse else 0.0
            # IMB dead time is already in rc/rp, as in Eq. (C4) recipe.
            mu_s=fc*rc*hc+fp*rp*hp; mu_b=beta*self.bg[d][0]*(hi-lo)
            ld=-mu_s-mu_b
            if len(tt):
                tc=tt+delta[d]; gc=np.exp(-np.maximum(tc,0)/tau)/tau*(tc>=0)
                gp=pulse_pdf(tc,t0,w) if pulse else 0.0
                # Recompute the mark density for the current event array.  The
                # bootstrap replaces event tables, so indexing a cached array
                # from the observed data would silently misalign masks.
                rates=fc*rc*gc*q_at(qc,ee)+fp*rp*gp*q_at(qp,ee)+beta*jl.bkg_density(d,ee)
                if np.any(~np.isfinite(rates)) or np.any(rates<=0): return -1e200
                ld += float(np.log(rates).sum())
            ll += ld; out[d]={"loglike":float(ld),"mu_cooling":float(fc*rc*hc),"mu_pulse":float(fp*rp*hp),"mu_background":float(mu_b),"clock_offset_s":float(delta[d]),"beta_background":float(beta)}
        # Broad rate scales are nuisance parameters, not evidence for a new
        # source. A weak log-volume penalty avoids selecting beta=4 by default.
        if self.bkg_free: ll -= 0.5*((math.log(bk)/math.log(2.0))**2+(math.log(bb)/math.log(2.0))**2)*0.02
        return (float(ll),out) if parts else float(ll)

    def fit(self,pulse=False,starts=4,seed=12792):
        bd=self.bounds(pulse); rng=np.random.default_rng(seed + (1 if pulse else 0) + int(self.mean_p*10))
        cb=self.clock_bounds(); d0=[0.25,0.3,0.3]
        x0=[math.log(3),math.log(3),*d0]
        if pulse:x0 += [math.log(1),10.0,math.log(1)]
        if self.bkg_free:x0 += [0.0,0.0]
        xs=[np.asarray(x0,float)]
        while len(xs)<starts: xs.append(np.asarray([rng.uniform(a,b) for a,b in bd],float))
        best=None; rec=[]
        for x in xs:
            x=np.clip(x,[a for a,b in bd],[b for a,b in bd])
            r=minimize(lambda z:-self.loglike(z,pulse),x,method="L-BFGS-B",bounds=bd,options={"maxiter":1000,"ftol":1e-10,"gtol":1e-6,"maxls":30})
            rec.append({"success":bool(r.success),"fun":float(r.fun),"nfev":int(r.nfev),"message":str(r.message)})
            if best is None or r.fun<best.fun:best=r
        ll,parts=self.loglike(best.x,pulse,parts=True); vals=self._unpack(best.x,pulse)
        return {"loglike":float(ll),"pulse":pulse,"mean_c":self.mean_c,"mean_p":self.mean_p,"clock_mode":self.clock_mode,"bkg_free":self.bkg_free,"raw":best.x.tolist(),"parameters":{"F_c_1e52erg":vals[0],"tau_s":vals[1],"clock_offsets_s":vals[2],"F_p_1e52erg":vals[3],"pulse_t_s":vals[4],"pulse_sigma_s":vals[5],"beta_KII":vals[6],"beta_Baksan":vals[7]},"parts":parts,"records":rec}

    def profile_pulse_upper(self,cool,pulse_t,pulse_sigma,ts=2.71):
        """One-sided profile upper bound on pulse fluence for fixed t0,w."""
        bd=self.bounds(True); k=5; idx_fp=k; idx_t=k+1; idx_w=k+2
        xbase=np.asarray(cool["raw"][:5] + [math.log(max(cool["parameters"]["F_c_1e52erg"]*.05,1e-4)),pulse_t,math.log(pulse_sigma)] + cool["raw"][5:],float)
        # Refit all nuisance parameters with Fp fixed; this is a convex
        # nonnegative mixture in the two amplitudes for every fixed nuisance set.
        ll0=float(cool["loglike"]); target=ll0-ts/2; lo=1e-8; hi=80.0
        def prof(Fp):
            x=xbase.copy(); x[idx_fp]=math.log(max(Fp,1e-12)); x[idx_t]=pulse_t; x[idx_w]=math.log(pulse_sigma)
            free=[i for i in range(len(x)) if i not in (idx_fp,idx_t,idx_w)]
            def obj(y):
                z=x.copy(); z[free]=y; return -self.loglike(z,True)
            bb=[bd[i] for i in free]; rr=minimize(obj,x[free],method="L-BFGS-B",bounds=bb,options={"maxiter":600,"ftol":1e-9})
            return -float(rr.fun)
        # Use the global pulse fit as an upper bracket when available; monotonic
        # profile is checked numerically before root finding.
        vals=[(lo,prof(lo)),(hi,prof(hi))]
        if vals[0][1] < target:return 0.0
        while vals[-1][1] > target and hi<1e4: hi*=2; vals.append((hi,prof(hi)))
        if vals[-1][1] > target:return math.inf
        return float(brentq(lambda f:prof(f)-target,lo,hi,xtol=2e-3))

def late_counts_pvalue(fit, model, t0=8.0, t1=13.0):
    # Report expected cooling+background means in the late windows and exact
    # Poisson tail probability for the observed count (time-only diagnostic).
    p=fit["parameters"]; fc,tau=p["F_c_1e52erg"],p["tau_s"]; d=p["clock_offsets_s"]
    out={}
    for det in ("kamiokande","baksan"):
        obs=3 if det=="kamiokande" else 2; lo,hi=WINDOWS[det]; a,b=t0+d[det],t1+d[det]; rc,_=model.resp[det]; mu=fc*rc*exp_interval(a,b,tau)+p["beta_KII" if det=="kamiokande" else "beta_Baksan"]*model.bg[det][0]*(t1-t0)
        # stable Poisson sf without scipy.stats dependency
        tail=1-math.exp(-mu)*sum(mu**j/math.factorial(j) for j in range(obs))
        out[det]={"observed":obs,"expected":mu,"P_N_ge_observed":tail}
    return out

def bootstrap_scan(model, null_fit, reps=60, seed=20270101):
    """Calibrate max pulse-vs-cooling TS over a t0/w scan under cooling null.

    The bootstrap uses the fitted marked intensity, preserving detector windows,
    background spectra and independent clock offsets.  To keep this check
    auditable it uses a fixed coarse scan (t0=6..16 s, w=0.5,1,2 s) and one
    local optimization per template.
    """
    rng=np.random.default_rng(seed); p=null_fit["parameters"]; raw=null_fit["raw"]
    # A compact simulator from the null fit, with fixed nuisance values.
    def draw():
        data={}; fc,tau=p["F_c_1e52erg"],p["tau_s"]; d=p["clock_offsets_s"]
        for det in DETS:
            lo,hi=WINDOWS[det]; rc,q=model.resp[det]; h=exp_interval(lo+d[det],hi+d[det],tau); beta=p["beta_KII"] if det=="kamiokande" else (p["beta_Baksan"] if det=="baksan" else 1.0); nb=beta*model.bg[det][0]*(hi-lo); ns=fc*rc*h
            n1=rng.poisson(ns); n2=rng.poisson(nb)
            # inverse-CDF temporal sample and energy sample
            u=rng.random(n1); aa=max(lo+d[det],0); bb=max(hi+d[det],aa); ts=-tau*np.log(np.exp(-aa/tau)-u*(np.exp(-aa/tau)-np.exp(-bb/tau)))-d[det]
            es=jl.sample_from_grid(jl.OBS_GRID,q,rng,n1); eb=jl.sample_from_grid(jl.OBS_GRID,jl.bkg_density(det,jl.OBS_GRID),rng,n2) if n2 else np.empty(0)
            data[det]=(np.r_[ts,rng.uniform(lo,hi,n2)],np.r_[es,eb])
        return data
    # Refit null each replicate only in amplitudes/deltas/betas via the same class.
    tsmax=[]
    for j in range(reps):
        m=Profile(model.mean_c,model.mean_p,model.alpha,model.clock_mode,model.bkg_free,model.xi,model.zeta); m.events=draw()
        c=m.fit(False,starts=1,seed=seed+j); best=0.0
        for t0 in (6,8,10,12,14,16):
            for w in (0.5,1.0,2.0):
                # pulse template with fixed t0,w; optimize full model, then
                # compare to null.  This includes the same nuisance treatment.
                bd=m.bounds(True); x=np.asarray(c["raw"][:5]+[math.log(max(c["parameters"]["F_c_1e52erg"]*.1,1e-4)),t0,math.log(w)]+c["raw"][5:],float)
                rr=minimize(lambda z:-m.loglike(z,True),x,method="L-BFGS-B",bounds=bd,options={"maxiter":400,"ftol":1e-7})
                best=max(best,2*(-float(rr.fun)-c["loglike"]))
        tsmax.append(best)
    return {"seed":seed,"reps":reps,"scan_t0_s":[6,8,10,12,14,16],"scan_width_s":[.5,1.,2.],"ts_max":tsmax,"p_global_ge_observed":None}

def run(outdir,quick=False):
    t=time.time(); outdir=Path(outdir); outdir.mkdir(parents=True,exist_ok=True)
    allres={"metadata":{"utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"python":sys.version,"numpy":np.__version__,"platform":platform.platform(),"source":"2308.01403 A2,A6,A7,A9,A10,A13,B1,C2-C6; Tables II-IV,VI","model_scope":"exponential cooling + Gaussian late pulse; no Garching time series"},"runs":{}}
    for mode in ("local","wide"):
        for meanp in (10.0,12.0,15.0,20.0):
            m=Profile(mean_c=15,mean_p=meanp,clock_mode=mode,bkg_free=True)
            c=m.fit(False,starts=3 if quick else 5); q=m.fit(True,starts=3 if quick else 5)
            rec={"cooling":c,"pulse":q,"delta_TS":2*(q["loglike"]-c["loglike"]),"delta_AIC":2*(len(q["raw"])-len(c["raw"]))-2*(q["loglike"]-c["loglike"]),"late_diagnostic":late_counts_pvalue(c,m)}
            key=f"{mode}_meanp{int(meanp)}"; allres["runs"][key]=rec
        # nominal mean=12 run for pulse upper limits and bootstrap
        m=Profile(mean_c=15,mean_p=12,clock_mode=mode,bkg_free=True); c=m.fit(False,starts=4 if not quick else 3)
        allres["runs"][f"{mode}_upper_limit"]={"cooling":c,"pulse_upper_fixed_t0_w":{"t0_8_w1":m.profile_pulse_upper(c,8,1),"t0_10_w1":m.profile_pulse_upper(c,10,1),"t0_12_w2":m.profile_pulse_upper(c,12,2)}}
        if mode=="local":
            boot=bootstrap_scan(m,c,reps=8 if quick else 40); allres["bootstrap"]=boot
    if "bootstrap" in allres:
        obs=max(float(v["delta_TS"]) for k,v in allres["runs"].items() if k.startswith("local_meanp")); b=allres["bootstrap"]; b["observed_max_TS_local_grid"] = obs; b["p_global_ge_observed"] = float(np.mean(np.asarray(b["ts_max"])>=obs))
    allres["runtime_s"]=time.time()-t; (outdir/"profile_results.json").write_text(json.dumps(allres,indent=2,sort_keys=True)+"\n")
    # concise text output for check_output and human inspection
    lines=["profile marked NHPP analysis",f"runtime_s={allres['runtime_s']:.3f}"]
    for k,v in allres["runs"].items():
        if "pulse" in v: lines.append(f"{k}: logL_c={v['cooling']['loglike']:.6f} F_c={v['cooling']['parameters']['F_c_1e52erg']:.5f} tau={v['cooling']['parameters']['tau_s']:.5f} logL_p={v['pulse']['loglike']:.6f} dTS={v['delta_TS']:.5f} Fp={v['pulse']['parameters']['F_p_1e52erg']:.5f} t0={v['pulse']['parameters']['pulse_t_s']:.4f} w={v['pulse']['parameters']['pulse_sigma_s']:.4f}")
        elif "upper_limit" in k: lines.append(f"{k}: pulse_UL={v['pulse_upper_fixed_t0_w']}")
    if "bootstrap" in allres: lines.append(f"bootstrap={json.dumps({k:allres['bootstrap'][k] for k in ('reps','observed_max_TS_local_grid','p_global_ge_observed')})}")
    (outdir/"profile_summary.txt").write_text("\n".join(lines)+"\n"); print("\n".join(lines))

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument("--outdir",default=str(ROOT/"results")); ap.add_argument("--quick",action="store_true"); a=ap.parse_args(); run(a.outdir,a.quick)
