#!/usr/bin/env python3
"""Joint marked non-homogeneous Poisson likelihood for SN 1987A.

The script is self-contained: all event tables and detector response functions
are transcribed from the openly available source 2308.01403, Appendix A--C.
It fits a common source normalization and temporal shape to IMB, Kamiokande-II,
and Baksan while profiling independent detector clock offsets. The marked
likelihood keeps reconstructed energy as a mark and includes detector
background spectra, energy resolution, trigger efficiency, IMB dead time, and
optional late pulse. No external project files are needed.
"""
from __future__ import annotations
import argparse, json, math, os, sys, time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Dict, List, Tuple, Iterable, Optional

import numpy as np
from scipy.optimize import minimize, minimize_scalar, brentq
from scipy.special import gammaln, ndtr

Q = 1.293
ME = 0.511
RAW_EVENTS = {
    "imb": {"times": [0.000, 0.412, 0.650, 1.141, 1.562, 2.684, 5.010, 5.582], "energies": [38.0, 37.0, 28.0, 39.0, 36.0, 36.0, 19.0, 22.0]},
    "kamiokande": {"times": [0.000, 0.107, 0.303, 0.324, 0.507, 0.686, 1.541, 1.728, 1.915, 9.219, 10.433, 12.439, 17.641, 20.257, 21.355, 23.814], "energies": [20.0, 13.5, 7.5, 9.2, 12.8, 6.3, 35.4, 21.0, 19.8, 8.6, 13.0, 8.9, 6.5, 5.4, 4.6, 6.5]},
    "baksan": {"times": [-5.247, 0.000, 0.435, 1.710, 7.687, 9.099], "energies": [17.5, 12.0, 18.0, 23.3, 17.0, 20.1]},
}
NP = {"imb": 4.55e32, "kamiokande": 1.43e32, "baksan": 1.87e31}
@dataclass(frozen=True)
class Detector:
    name: str
    np_ratio: float
    resolution: float
    dead_factor: float
    background_rate: float
DETECTORS = {
    "imb": Detector("imb", NP["imb"] / NP["kamiokande"], 1.27, 0.86, 0.0),
    "kamiokande": Detector("kamiokande", 1.0, 0.60, 1.0, 0.187),
    "baksan": Detector("baksan", NP["baksan"] / NP["kamiokande"], 0.72, 1.0, 0.0345),
}
# Analysis windows are fixed during fits and simulation. Their endpoints
# use the recorded spans and our local 13 s cutoff for the late analysis.
OBS_WINDOWS = {
    # The all-event likelihood retains the four post-17-s KII marks as
    # background, hence the Appendix-C first-to-last exposure through 23.814 s.
    "all": {"imb": (0.0, 5.582), "kamiokande": (0.0, 23.814), "baksan": (-5.247, 13.0)},
    "early": {"imb": (0.0, 5.582), "kamiokande": (0.0, 1.915), "baksan": (0.0, 1.710)},
    "late": {"imb": (0.0, 5.582), "kamiokande": (9.0, 13.0), "baksan": (7.0, 13.0)},
}
EE_GRID = np.linspace(0.001, 100.0, 800)
OBS_GRID = np.linspace(0.0, 100.0, 401)

def imb_eff(ee, xi=0.0, zeta=0.0):
    # Eq. C6 continues the polynomial to low energies, adds the nuisance
    # shift, then clips the resulting effective efficiency at zero.
    x = np.asarray(ee) * (1.0 + 0.1 * zeta) / 10.0
    base = np.where(x < 7.6, 0.3975*x - 0.02625*x**2 - 0.59, 0.915)
    return np.maximum(0.0, base + 0.05 * xi)

def kami_eff(ee):
    x = np.asarray(ee)
    den = 12.0 - 7.0 * x + x * x
    out = np.zeros_like(x, dtype=float)
    ok = x > 4.0
    # Eq. (A6): 0.932 / sqrt(1 + [34/(12-7x+x^2)]^2), x=Ee/MeV.
    out[ok] = 0.932 / np.sqrt(1.0 + (34.0 / den[ok]) ** 2)
    return np.clip(out, 0.0, 1.0)

def baksan_eff(ee):
    x = np.asarray(ee)
    return 0.8 * (1.0 - np.exp(-np.maximum(x, 0.0) ** 9 / 10.17 ** 9))

def bkg_kam(e):
    x = np.asarray(e)
    return 0.84 * x / (4.0 + (x - 6.0) ** 2) ** 3 + 0.001 / (5.0 + (x - 12.0) ** 2)

def bkg_baksan(e):
    x = np.asarray(e)
    out = np.zeros_like(x, dtype=float)
    ok = (x > 0.0) & (x < 50.0)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        z1 = 11.0 * (np.log(13.3) - np.log(np.maximum(x, 1e-300)))
        z2 = 6.0 * (np.log(20.9) - np.log(np.maximum(50.0 - x, 1e-300)))
        m = np.maximum(z1, z2)
        logsum = m + np.log(np.exp(z1 - m) + np.exp(z2 - m))
        out[ok] = 1e-3 * np.exp(-0.2 * logsum[ok])
    return out

def bkg_density(det, e):
    if det == "imb": return np.zeros_like(np.asarray(e), dtype=float)
    return bkg_kam(np.asarray(e)) if det == "kamiokande" else bkg_baksan(np.asarray(e))

def bkg_integral(det):
    return float(np.trapezoid(bkg_density(det, OBS_GRID), OBS_GRID))

def ibd_sigma(e_nu):
    en = np.asarray(e_nu)
    ee = en - Q
    p = np.sqrt(np.maximum(ee * ee - ME * ME, 0.0))
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        beta = -0.07056 + 0.02018 * np.log(np.maximum(en, 1e-12)) - 0.001953 * np.log(np.maximum(en, 1e-12)) ** 3
        sig = 1e-43 * np.maximum(ee, 0.0) * p * np.exp(beta * np.log(np.maximum(en, 1e-12)))
    sig[(en <= Q + ME)] = 0.0
    return sig

def nu_gamma_pdf(e_nu, mean_nu, alpha):
    k = alpha + 1.0
    scale = mean_nu / k
    x = np.asarray(e_nu)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        logp = (k - 1.0) * np.log(np.maximum(x, 1e-300)) - x / scale - gammaln(k) - k * np.log(scale)
        out = np.exp(logp)
    out[~np.isfinite(out)] = 0.0
    return out

def detector_true_spectrum(det, mean_nu, alpha, xi=0.0, zeta=0.0):
    ee = EE_GRID
    en = ee + Q
    f = nu_gamma_pdf(en, mean_nu, alpha)
    s = f * ibd_sigma(en)
    eff = imb_eff(ee, xi, zeta) if det == "imb" else (kami_eff(ee) if det == "kamiokande" else baksan_eff(ee))
    s *= eff
    I = float(np.trapezoid(s, ee))
    return I, ee, s

def detector_marks(det, mean_nu, alpha, eobs, xi=0.0, zeta=0.0):
    """Integrated detection weight and Gaussian-smeared mark density at events."""
    I, ee, s = detector_true_spectrum(det, mean_nu, alpha, xi, zeta)
    eobs = np.asarray(eobs, dtype=float)
    if I <= 0 or len(eobs) == 0:
        return I, np.zeros(len(eobs), dtype=float)
    sig = DETECTORS[det].resolution * np.sqrt(np.maximum(ee, 1e-9))
    z = (eobs[:, None] - ee[None, :]) / sig[None, :]
    ker = np.exp(-0.5 * z * z) / (np.sqrt(2.0 * np.pi) * sig[None, :])
    q = np.trapezoid(ker * s[None, :], ee, axis=1) / I
    return I, q

def detector_response(det, mean_nu, alpha, xi=0.0, zeta=0.0):
    I, ee, s = detector_true_spectrum(det, mean_nu, alpha, xi, zeta)
    if not np.isfinite(I) or I <= 0: return 0.0, np.zeros_like(OBS_GRID), ee, s
    q_obs = np.zeros_like(OBS_GRID)
    for j in range(0, len(ee)-1, 200):
        # Adjacent trapezoidal blocks must share their boundary node.
        eej, sj = ee[j:j+201], s[j:j+201]
        sig = DETECTORS[det].resolution * np.sqrt(np.maximum(eej, 1e-9))
        z = (OBS_GRID[:, None] - eej[None, :]) / sig[None, :]
        ker = np.exp(-0.5*z*z) / (np.sqrt(2*np.pi)*sig[None, :])
        q_obs += np.trapezoid(ker * sj[None, :], eej, axis=1)
    norm = float(np.trapezoid(q_obs, OBS_GRID))
    if norm > 0: q_obs *= I / norm
    return I, q_obs / I, ee, s

_REF_I = None
def reference_I():
    global _REF_I
    if _REF_I is None: _REF_I = detector_response("kamiokande", 15.0, 2.3)[0]
    return float(_REF_I)

def temporal_pdf(t, tau, frac=0.0, pulse_t=10.0, pulse_sigma=1.0):
    x = np.asarray(t, dtype=float)
    out = np.zeros_like(x)
    ok = x >= 0.0
    out[ok] = (1.0-frac)*np.exp(-x[ok]/tau)/tau
    if frac > 0:
        z = ndtr(pulse_t/pulse_sigma)
        out[ok] += frac*np.exp(-0.5*((x[ok]-pulse_t)/pulse_sigma)**2)/(np.sqrt(2*np.pi)*pulse_sigma*z)
    return out

def temporal_interval(a, b, tau, frac=0.0, pulse_t=10.0, pulse_sigma=1.0):
    if b <= a or b <= 0: return 0.0
    aa = max(a, 0.0)
    base = math.exp(-aa/tau) - math.exp(-b/tau)
    if frac <= 0: return base
    z = float(ndtr(pulse_t/pulse_sigma))
    pulse = (float(ndtr((b-pulse_t)/pulse_sigma))-float(ndtr((aa-pulse_t)/pulse_sigma)))/z
    return (1.0-frac)*base + frac*max(0.0, pulse)

def as_events(subset=None):
    if subset is not None: return subset
    return {k:(np.asarray(v["times"],dtype=float),np.asarray(v["energies"],dtype=float)) for k,v in RAW_EVENTS.items()}

def make_subset(kind):
    allv = as_events()
    if kind == "all": return allv
    if kind == "early":
        out={"imb":allv["imb"]}
        t,e=allv["kamiokande"]; m=(t<=1.915)&(np.arange(len(t))!=5); out["kamiokande"]=(t[m],e[m])
        t,e=allv["baksan"]; m=(t>=0.0)&(t<=1.710); out["baksan"]=(t[m],e[m]); return out
    if kind == "late":
        out={"imb":(np.array([],float),np.array([],float))}
        t,e=allv["kamiokande"]; m=(t>=9.0)&(t<=13.0); out["kamiokande"]=(t[m],e[m])
        t,e=allv["baksan"]; m=t>=7.0; out["baksan"]=(t[m],e[m]); return out
    raise ValueError(f"unknown subset {kind}")

class JointLikelihood:
    def __init__(self, subset="all", dead_factor=0.86):
        self.subset_name=subset; self.events=make_subset(subset)
        self.windows=OBS_WINDOWS[subset]
        self.detectors={k:replace(v,dead_factor=(dead_factor if k=="imb" else v.dead_factor)) for k,v in DETECTORS.items()}
        self._resp_cache={}
    def _response(self, det, mean, alpha, xi, zeta):
        key=(det,round(float(mean),6),round(float(alpha),6),round(float(xi),6),round(float(zeta),6))
        if key not in self._resp_cache: self._resp_cache[key]=detector_response(det,mean,alpha,xi,zeta)
        return self._resp_cache[key]
    def unpack(self,p,pulse=False):
        amp,tau=np.exp(p[0]),np.exp(p[1]); mean,alpha=float(p[2]),float(p[3])
        delta={"imb":float(p[4]),"kamiokande":float(p[5]),"baksan":float(p[6])}; xi,zeta=float(p[7]),float(p[8])
        if pulse: frac=1/(1+np.exp(-p[9])); pulse_t=float(p[10]); pulse_sigma=float(np.exp(p[11]))
        else: frac,pulse_t,pulse_sigma=0.0,10.0,1.0
        return float(amp),float(tau),mean,alpha,delta,xi,zeta,float(frac),pulse_t,pulse_sigma
    def loglike(self,p,pulse=False,return_parts=False):
        try: amp,tau,mean,alpha,delta,xi,zeta,frac,pulse_t,pulse_sigma=self.unpack(p,pulse)
        except Exception: return -1e100
        if amp<=0 or tau<=0 or mean<=0 or alpha<=0 or pulse_sigma<=0 or not (0<=frac<1): return -1e100
        ll=0.0; parts={}; ref=reference_I()
        for det,(times,energies) in self.events.items():
            d=self.detectors[det];
            if len(energies):
                I,qev=detector_marks(det,mean,alpha,energies,xi if det=="imb" else 0.0,zeta if det=="imb" else 0.0)
            else:
                I,_,_=detector_true_spectrum(det,mean,alpha,xi if det=="imb" else 0.0,zeta if det=="imb" else 0.0); qev=np.empty(0)
            if I<=0:return -1e100
            td=delta[det]; tsource=np.asarray(times)+td
            mu_full=amp*d.np_ratio*I/ref*d.dead_factor
            tlo,thi=self.windows[det]
            # The source term is integrated over the complete modeled burst
            # (Eq. C4 of 2308.01403), so the expected signal count is
            # independent of an unknown detector clock offset.  The local
            # event window only enters the background exposure and event-time
            # marks.  This prevents the normalization/clock degeneracy that
            # appears if one integrates only between the first and last
            # recorded event.
            h=1.0
            mu_sig=mu_full; mu_bkg=d.background_rate*max(0.0,thi-tlo); ll_d=-mu_sig-mu_bkg
            if len(times):
                g=temporal_pdf(tsource,tau,frac,pulse_t,pulse_sigma)
                rates=mu_full*g*qev+bkg_density(det,energies)
                if np.any(rates<=0) or np.any(~np.isfinite(rates)): return -1e100
                ll_d += float(np.log(rates).sum())
            ll += ll_d
            parts[det]={"loglike":float(ll_d),"mu_signal":float(mu_sig),"mu_background":float(mu_bkg),"window_s":float(max(0.0,thi-tlo)),"clock_offset_s":float(td)}
        return (float(ll),parts) if return_parts else float(ll)
    def bounds(self,pulse=False):
        # IMB is background-free and has an event at t=0, so its source clock
        # remains non-negative.  KII/Baksan have positive published
        # backgrounds; their pre-source marks are valid background controls,
        # so do not force delta >= -min(t). These search ranges concern
        # source offsets. Table IV quotes +2/-54 s on the Baksan UTC record.
        b=[(-5,5),(math.log(.15),math.log(40)),(8,32),(2.0,3.0),(0,12),(-60,60),(-54,20),(-1,1),(-1,1)]
        if pulse:b += [(-8,8),(4,22),(math.log(.2),math.log(8))]
        return b
    def fit(self,pulse=False,starts=5,seed=12792):
        rng=np.random.default_rng(seed+(1000 if pulse else 0)+{"all":0,"early":101,"late":202}[self.subset_name]); bnd=self.bounds(pulse); starts_list=[]
        starts_list.append(np.array([math.log(8),math.log(3),15,2.3,.25,.3,5.3,0,0]+([math.log(.2/.8),10,math.log(1)] if pulse else []),float))
        starts_list.append(np.array([math.log(10),math.log(5),17,2.5,.8,.1,5.4,0,0]+([math.log(.1/.9),11,math.log(1.5)] if pulse else []),float))
        # A reproducible physical start near the public-source fit prevents a
        # broad-clock random start from becoming a spurious low-likelihood
        # local optimum.  KII/Baksan offsets remain free in the optimization;
        # this is only a starting point, not a synchronization assumption.
        starts_list.append(np.array([math.log(24.3),math.log(2.6),11.4,2.0,0.0,0.0,5.247,0.0,1.0]+([math.log(.134/.866),11.6,math.log(1.58)] if pulse else []),float))
        while len(starts_list)<starts: starts_list.append(np.array([rng.uniform(lo,hi) for lo,hi in bnd],float))
        best=None; records=[]
        for x0 in starts_list:
            x0=np.clip(x0,[lo for lo,_ in bnd],[hi for _,hi in bnd])
            res=minimize(lambda p:-self.loglike(p,pulse=pulse),x0,method="Nelder-Mead",options={"maxiter":1400,"xatol":2e-4,"fatol":2e-4})
            rb=minimize(lambda p:-self.loglike(p,pulse=pulse),np.clip(res.x,[lo for lo,_ in bnd],[hi for _,hi in bnd]),method="L-BFGS-B",bounds=bnd,options={"maxiter":1200,"ftol":1e-10,"gtol":1e-6,"maxls":40})
            # Always retain the box-constrained result.  The exploratory
            # Nelder--Mead step is allowed to leave the box and is used only
            # as a warm start; selecting it could produce unphysical alpha or
            # source amplitudes.
            # Compare the bounded quasi-Newton result with the clipped
            # Nelder--Mead candidate.  NM is useful for the non-smooth zero
            # source-time boundary, but its raw unconstrained point is never
            # accepted; clipping enforces all physical boxes.
            nm_x=np.clip(res.x,[lo for lo,_ in bnd],[hi for _,hi in bnd]); nm_fun=-self.loglike(nm_x,pulse=pulse)
            if np.isfinite(nm_fun) and nm_fun < rb.fun:
                rr=rb; rr.x=nm_x; rr.fun=nm_fun; rr.message=str(res.message)
            else:
                rr=rb
            if not np.isfinite(rr.fun):
                rr=res
                rr.x=nm_x
                rr.fun=nm_fun
            records.append({"success":bool(rr.success),"fun":float(rr.fun),"message":str(rr.message),"nfev":int(getattr(rr,"nfev",-1))})
            if best is None or rr.fun<best.fun:best=rr
        # Nested fixed-clock candidates are mandatory.  A broad-clock
        # optimizer must never report a lower likelihood than the admissible
        # delta=(0,0,0) and delta=(0,0,5.247) controls.  For the pulse model
        # these candidates fix t_p=11 s and sigma=1.5 s, so they add one free
        # pulse fraction; the fully free pulse still has three added
        # parameters in its AIC.
        for dfix in ((0.0,0.0,0.0),(0.0,0.0,5.247)):
            xc=np.array([math.log(8),math.log(3),15,2.3,dfix[0],dfix[1],dfix[2],0,0]+([math.log(.1/.9),11.0,math.log(1.5)] if pulse else []),float)
            fixed={4,5,6}
            if pulse: fixed |= {10,11}
            free=[i for i in range(len(xc)) if i not in fixed]; bb=[bnd[i] for i in free]
            def cobj(y):
                z=xc.copy(); z[free]=y; return -self.loglike(z,pulse=pulse)
            y=np.clip(xc[free],[lo for lo,hi in bb],[hi for lo,hi in bb])
            cr=minimize(cobj,y,method="L-BFGS-B",bounds=bb,options={"maxiter":1600,"ftol":1e-11,"gtol":1e-7,"maxls":80})
            z=xc.copy(); z[free]=cr.x; cll=self.loglike(z,pulse=pulse)
            records.append({"candidate_clock":dfix,"fixed_pulse_template":bool(pulse),"success":bool(cr.success),"loglike":float(cll),"nfev":int(getattr(cr,"nfev",-1))})
            if best is None or cll > -best.fun:
                best=cr; best.x=z; best.fun=-cll
            if pulse:
                # Optimize all shape parameters within this onset stratum
                # before releasing the clocks across discontinuous boundaries.
                active = [i for i in range(len(z)) if i not in (4, 5, 6)]
                def within_stratum(y):
                    candidate = z.copy()
                    candidate[active] = y
                    return -self.loglike(candidate, pulse=True)
                local = minimize(within_stratum, z[active], method="L-BFGS-B",
                                 bounds=[bnd[i] for i in active],
                                 options={"maxiter":800, "ftol":1e-12, "maxls":60})
                if local.fun < -cll:
                    z = z.copy()
                    z[active] = local.x
                    records.append({"free_shape_at_clock":dfix,"loglike":float(-local.fun),
                                    "success":bool(local.success),"nfev":int(local.nfev)})
                    if local.fun < best.fun:
                        best = local
                        best.x = z.copy()
                # Release the template center/width from the same candidate;
                # this nested start guarantees the free pulse fit is at least
                # as good as the one-parameter fixed-template control.
                fr=minimize(lambda q:-self.loglike(q,pulse=True),z,method="L-BFGS-B",bounds=bnd,options={"maxiter":1800,"ftol":1e-11,"gtol":1e-7,"maxls":80})
                fll=self.loglike(fr.x,pulse=True)
                records.append({"released_clock":dfix,"success":bool(fr.success),"loglike":float(fll),"nfev":int(getattr(fr,"nfev",-1))})
                if best is None or fll > -best.fun: best=fr; best.fun=-fll
        ll,parts=self.loglike(best.x,pulse=pulse,return_parts=True); pars=self.unpack(best.x,pulse)
        names=["log_amp","log_tau","mean_nu","alpha","delta_imb","delta_kam","delta_baksan","xi_imb","zeta_imb"]+(["logit_pulse_fraction","pulse_time","log_pulse_sigma"] if pulse else [])
        return {"subset":self.subset_name,"pulse":bool(pulse),"loglike":float(ll),"n_parameters":len(names),"parameters_raw":{n:float(x) for n,x in zip(names,best.x)},"parameters":{"amplitude_kam_reference":float(pars[0]),"tau_s":float(pars[1]),"mean_nu_MeV":float(pars[2]),"alpha":float(pars[3]),"clock_offsets_s":{"imb":float(pars[4]["imb"]),"kamiokande":float(pars[4]["kamiokande"]),"baksan":float(pars[4]["baksan"])},"imb_xi":float(pars[5]),"imb_zeta":float(pars[6]),"pulse_fraction":float(pars[7]) if pulse else 0.0,"pulse_time_s":float(pars[8]) if pulse else None,"pulse_sigma_s":float(pars[9]) if pulse else None},"pulse_template_fixed_candidate":bool(pulse and abs(pars[8]-11.0)<1e-6 and abs(pars[9]-1.5)<1e-6),"detector_parts":parts,"optimization_records":records}

def poisson_count_interval(llfun,mle,llmax,target_ts=3.841459):
    target=llmax-target_ts/2; lo_bound=1e-8; hi_bound=max(100,mle*2+1); ll0=llfun(lo_bound)
    lower=0.0 if ll0>=target else brentq(lambda x:llfun(x)-target,lo_bound,mle,maxiter=100)
    while llfun(hi_bound)>target and hi_bound<1e6:hi_bound*=2
    upper=brentq(lambda x:llfun(x)-target,mle,hi_bound,maxiter=100) if llfun(hi_bound)<=target else float("inf")
    return float(lower),float(upper)

def sample_from_grid(grid,density,rng,n):
    d=np.maximum(np.asarray(density,float),0); c=np.zeros_like(grid); c[1:]=np.cumsum(.5*(d[1:]+d[:-1])*np.diff(grid))
    if c[-1]<=0:return np.full(n,grid[0])
    c/=c[-1]; return np.interp(rng.random(n),c,grid)

def sample_temporal_interval(a,b,tau,frac,pulse_t,pulse_sigma,rng,n):
    if n<=0:return np.empty(0)
    lo,hi=max(a,0),max(b,0)
    if hi<=lo:return np.full(n,lo)
    grid=np.linspace(lo,hi,1000); return sample_from_grid(grid,temporal_pdf(grid,tau,frac,pulse_t,pulse_sigma),rng,n)

def simulate_dataset(theta,seed,subset="all",dead_factor=.86):
    rng=np.random.default_rng(seed); jl=JointLikelihood(subset,dead_factor); ref=reference_I(); out={}
    for det,d in jl.detectors.items():
        tlo,thi=jl.windows[det]
        I,q,_,_=jl._response(det,theta["mean"],theta["alpha"],theta.get("xi",0) if det=="imb" else 0,theta.get("zeta",0) if det=="imb" else 0)
        # Eq. (C4) integrates the source over the full modeled burst.  Draw
        # that full Poisson count, then retain only marks in the declared
        # detector window.  This avoids conditioning on a realization's first
        # and last event when clocks are unknown.
        mu_full=theta["amp"]*d.np_ratio*I/ref*d.dead_factor
        ns_total=rng.poisson(mu_full)
        max_source=max(100.0,theta.get("pulse_t",10)+8*theta.get("pulse_sigma",1))
        ss=sample_temporal_interval(0.0,max_source,theta["tau"],theta.get("frac",0),theta.get("pulse_t",10),theta.get("pulse_sigma",1),rng,ns_total)-theta["delta"][det]
        es_all=sample_from_grid(OBS_GRID,q,rng,ns_total)
        keep=(ss>=tlo)&(ss<=thi); ts=ss[keep]; es=es_all[keep]
        nb=rng.poisson(d.background_rate*max(0,thi-tlo)); eb=sample_from_grid(OBS_GRID,bkg_density(det,OBS_GRID),rng,nb) if nb else np.empty(0)
        out[det]=(np.r_[ts,rng.uniform(tlo,thi,nb)],np.r_[es,eb])
    return out

def coverage(seed=20270101,reps=80):
    theta={"amp":8.,"tau":3.5,"mean":15.,"alpha":2.3,"delta":{"imb":.25,"kamiokande":.30,"baksan":5.30}}
    rng=np.random.default_rng(seed); covered=0; estimates=[]; widths=[]; failures=0
    for _ in range(reps):
        # Calibration uses the same declared finite windows as the fitted
        # marked process.  Draw the thinned Poisson count in each window
        # (rather than silently discarding full-burst events outside the
        # observed interval), so the amplitude interval is calibrated for the
        # exact likelihood used below.
        jl=JointLikelihood("all"); ref=reference_I(); simrng=np.random.default_rng(int(rng.integers(0,2**31-1))); data={}
        for det,d in jl.detectors.items():
            tlo,thi=jl.windows[det]; I,q,_,_=jl._response(det,theta["mean"],theta["alpha"],0,0); mu_full=theta["amp"]*d.np_ratio*I/ref*d.dead_factor; h=temporal_interval(tlo+theta["delta"][det],thi+theta["delta"][det],theta["tau"]); ns=simrng.poisson(mu_full*h); nb=simrng.poisson(d.background_rate*max(0,thi-tlo)); ts=sample_temporal_interval(tlo+theta["delta"][det],thi+theta["delta"][det],theta["tau"],0,10,1,simrng,ns)-theta["delta"][det]; es=sample_from_grid(OBS_GRID,q,simrng,ns); eb=sample_from_grid(OBS_GRID,bkg_density(det,OBS_GRID),simrng,nb) if nb else np.empty(0); data[det]=(np.r_[ts,simrng.uniform(tlo,thi,nb)],np.r_[es,eb])
        jl.events=data; fixed={}
        for det,(tt,ee) in data.items():
            I,q,_,_=jl._response(det,theta["mean"],theta["alpha"],0,0); d=jl.detectors[det]
            # Keep the pre-declared detector exposure when a realization has
            # no events; deriving the window from generated events would
            # condition on an unusually short span and bias the amplitude.
            tlo,thi=jl.windows[det]
            h=temporal_interval(tlo+theta["delta"][det],thi+theta["delta"][det],theta["tau"]); mu_per_amp=d.np_ratio*I/ref*d.dead_factor*h; qev=np.array([np.interp(float(x),OBS_GRID,q,left=0,right=0) for x in ee]); gev=temporal_pdf(np.asarray(tt)+theta["delta"][det],theta["tau"]); fixed[det]=(mu_per_amp,mu_per_amp*gev*qev,bkg_density(det,ee),d.background_rate*max(0,thi-tlo))
        def lla(a):
            if a<=0:return -1e300
            ll=0.
            for mu,sev,b,mub in fixed.values():
                rates=a*sev+b
                if np.any(rates<=0):return -1e300
                ll += -a*mu-mub+float(np.log(rates).sum())
            return ll
        rr=minimize_scalar(lambda x:-lla(math.exp(x)),bounds=(-8,8),method="bounded",options={"xatol":1e-8}); ah=float(math.exp(rr.x)); llmax=-float(rr.fun)
        try:
            lo,hi=poisson_count_interval(lla,ah,llmax); covered+=int(lo<=theta["amp"]<=hi); estimates.append(ah); widths.append(hi-lo)
        except Exception: failures+=1
    return {"seed":seed,"replicates":reps,"failures":failures,"true_amp":theta["amp"],"coverage_95pct":float(covered/max(1,reps-failures)),"mean_hat":float(np.mean(estimates)) if estimates else None,"sd_hat":float(np.std(estimates,ddof=1)) if len(estimates)>1 else None,"mean_interval_width":float(np.mean(widths)) if widths else None,"truth":theta}

def fit_suite(outdir,quick=False):
    t0=time.time(); outdir=Path(outdir); fit_starts=3 if quick else 5
    results={"metadata":{"utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"python": "Python 3 with NumPy 2.0.1 and SciPy 1.14.1","numpy":np.__version__,"script":Path(__file__).name,"source":"2308.01403 Appendix A-C; Tables II-IV, VI; equations A2,A6,A7,A9,A10,B1,C2-C6"},"detector_background_integrals_Hz":{k:bkg_integral(k) for k in DETECTORS},"fits":{},"comparisons":{}}
    for subset in ("all","early","late"):
        jl=JointLikelihood(subset); cool=jl.fit(False,fit_starts); pulse=jl.fit(True,max(2,fit_starts-1)); results["fits"][subset]={"cooling":cool,"cooling_plus_pulse":pulse,"delta_TS_pulse":float(2*(pulse["loglike"]-cool["loglike"])),"delta_AIC_pulse":float(2*(pulse["n_parameters"]-cool["n_parameters"])-2*(pulse["loglike"]-cool["loglike"]))}
    results["sensitivity"]={}
    for dead in (.86,1.):
        rr=JointLikelihood("all",dead).fit(False,max(2,fit_starts-1)); results["sensitivity"][f"imb_dead_factor_{dead:.2f}"]={"loglike":rr["loglike"],"parameters":rr["parameters"]}
    # Coverage for the full nuisance profile is intentionally delegated to the
    # independent fixed-shape, window-aware validation.py (120 replicates).
    # The old in-function smoke calibration used full-burst normalization with
    # window-truncated marks and is retained only in failures/ for audit.
    results["coverage"]={"status":"see validation.py; fixed-shape overlap-window calibration","result_file":"results/validation_window.json"}; results["runtime_s"]=float(time.time()-t0); outdir.mkdir(parents=True,exist_ok=True); (outdir/"likelihood_results.json").write_text(json.dumps(results,indent=2,sort_keys=True)+"\n")
    lines=["joint marked Poisson likelihood",f"runtime_s={results['runtime_s']:.3f}","background_integrals_Hz="+json.dumps(results["detector_background_integrals_Hz"],sort_keys=True)]
    for subset,rr in results["fits"].items():
        c,p=rr["cooling"],rr["cooling_plus_pulse"]; lines.append(f"{subset}: cooling logL={c['loglike']:.8f} amp={c['parameters']['amplitude_kam_reference']:.6f} tau={c['parameters']['tau_s']:.6f} mean={c['parameters']['mean_nu_MeV']:.6f} alpha={c['parameters']['alpha']:.6f}"); lines.append(f"{subset}: pulse logL={p['loglike']:.8f} delta_TS={rr['delta_TS_pulse']:.6f} delta_AIC={rr['delta_AIC_pulse']:.6f} f={p['parameters']['pulse_fraction']:.6f} tp={p['parameters']['pulse_time_s']}")
    lines.append("coverage="+json.dumps(results["coverage"],sort_keys=True)); (outdir/"likelihood_summary.txt").write_text("\n".join(lines)+"\n"); return results

def main(argv=None):
    ap=argparse.ArgumentParser(); ap.add_argument("--outdir",default=str(Path(__file__).resolve().parent)); ap.add_argument("--quick",action="store_true"); args=ap.parse_args(argv); fit_suite(Path(args.outdir),args.quick); print((Path(args.outdir)/"likelihood_summary.txt").read_text())
if __name__=="__main__": main()
