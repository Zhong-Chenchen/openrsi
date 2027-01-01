#!/usr/bin/env python3
"""Exploratory late-pulse and late-window scans.

The pulse grid (six start times x four widths) is an exploratory sensitivity
family.  For each template the marked Poisson likelihood profiles
the cooling normalization/tau, three independent clocks and IMB efficiency
nuisances while holding the gamma spectral shape at the all-event cooling fit.
The grid maximum includes a nominal chi-square reference multiplied by 24.
The pulse mixture is nonregular and the grid was chosen after inspecting
the data. A separate table uses the full 7--13 s Baksan
exposure and computes a discrete joint Poisson tail (sum over all count pairs
whose product of one-sided tails is no larger than the observed product).
"""
from __future__ import annotations
import json, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2, poisson
import joint_likelihood as jl

ROOT=Path(__file__).resolve().parent
T0_GRID=(6.,8.,10.,12.,14.,16.)
W_GRID=(.5,1.,2.,3.)

def fit_fixed_template(model,p_null,t0,w,pulse=True):
    bounds=model.bounds(True)
    # p=[logA,logtau,mean,alpha,deltaI,deltaK,deltaB,xi,zeta,logitf,t0,logw]
    x=np.zeros(12,float); x[:9]=p_null; x[9]=math.log(.1/.9); x[10]=t0; x[11]=math.log(w)
    free=[0,1,4,5,6,7,8,9]
    bb=[bounds[i] for i in free]
    def obj(y):
        z=x.copy(); z[free]=y; return -model.loglike(z,True)
    starts=[x[free],np.array([math.log(10),math.log(3),0,0,5.3,0,0,math.log(.2/.8)])]
    best=None; rec=[]
    for y in starts:
        y=np.clip(y,[a for a,b in bb],[b for a,b in bb]); r=minimize(obj,y,method="Nelder-Mead",options={"maxiter":1200,"xatol":2e-4,"fatol":2e-4});
        rb=minimize(obj,np.clip(r.x,[a for a,b in bb],[b for a,b in bb]),method="L-BFGS-B",bounds=bb,options={"maxiter":1000,"ftol":1e-10,"gtol":1e-6}); rr=rb
        rec.append({"success":bool(rr.success),"fun":float(rr.fun),"nfev":int(rr.nfev)}); best=rr if best is None or rr.fun<best.fun else best
    z=x.copy(); z[free]=best.x; return float(-best.fun),z,rec

def main():
    t=time.time(); m=jl.JointLikelihood("all"); full=m.fit(False,starts=4)
    p0=np.asarray([full["parameters_raw"][n] for n in ("log_amp","log_tau","mean_nu","alpha","delta_imb","delta_kam","delta_baksan","xi_imb","zeta_imb")],float)
    # Fixed-shape null (same Ebar and alpha as the reported global fit); profile
    # only normalization, tau, clocks and IMB nuisance.
    free=[0,1,4,5,6,7,8]; b=m.bounds(False); bb=[b[i] for i in free]
    def nobj(y):
        z=p0.copy(); z[free]=y; return -m.loglike(z,False)
    r=minimize(nobj,p0[free],method="L-BFGS-B",bounds=bb,options={"maxiter":1000,"ftol":1e-10}); pnull=p0.copy(); pnull[free]=r.x; ll0=-float(r.fun)
    rows=[]
    for t0 in T0_GRID:
        for w in W_GRID:
            ll,z,rec=fit_fixed_template(m,pnull,t0,w); ts=max(0.,2*(ll-ll0)); rows.append({"t0_s":t0,"width_s":w,"loglike":ll,"TS":ts,"local_p_chi2_1":float(chi2.sf(ts,1)),"records":rec})
    maxrow=max(rows,key=lambda q:q["TS"]); pglob=min(1.,24*maxrow["local_p_chi2_1"])
    late_rows_pulse=[q for q in rows if q["t0_s"]>=8.0]
    late_maxrow=max(late_rows_pulse,key=lambda q:q["TS"]); late_pglob=min(1.,len(late_rows_pulse)*late_maxrow["local_p_chi2_1"])
    # Background-only late-window scan.  Use the observed table directly and
    # a fixed list of starts; this makes the trials factor explicit.
    late=[]
    kt=np.asarray(jl.RAW_EVENTS["kamiokande"]["times"]); bt=np.asarray(jl.RAW_EVENTS["baksan"]["times"])
    for s in (6.,7.,8.,9.):
        nk=int(np.sum((kt>=s)&(kt<=13.))); nb=int(np.sum((bt>=s)&(bt<=13.)))
        mk=.187*(13-s); mb=.0345*(13-s)
        pk=float(poisson.sf(nk-1,mk)) if nk else 1.; pb=float(poisson.sf(nb-1,mb)) if nb else 1.
        product=pk*pb
        discrete=0.0
        for k in range(60):
            for bcount in range(60):
                pk0=float(poisson.sf(k-1,mk)) if k else 1.0; pb0=float(poisson.sf(bcount-1,mb)) if bcount else 1.0
                if pk0*pb0 <= product + 1e-15: discrete += float(poisson.pmf(k,mk)*poisson.pmf(bcount,mb))
        late.append({"start_s":s,"KII_count":nk,"KII_bkg_mean":mk,"KII_P_ge_observed":pk,"Baksan_count":nb,"Baksan_bkg_mean":mb,"Baksan_P_ge_observed":pb,"joint_tail_product":product,"discrete_joint_tail":discrete})
    best_late=min(late,key=lambda q:q["discrete_joint_tail"]); late_corr=min(1.,len(late)*best_late["discrete_joint_tail"])
    # Cooling tail expectation from the all-event fit, using the same source
    # temporal coordinate and the selected detector-specific windows.
    pars=full["parameters"]; tail={}
    for d,a,b in (("kamiokande",9.,13.),("baksan",7.,13.)):
        part=full["detector_parts"][d]; tail[d]={"observed_late":3 if d=="kamiokande" else 2,"expected_cooling_plus_fixed_background":part["mu_signal"]*jl.temporal_interval(a+pars["clock_offsets_s"][d],b+pars["clock_offsets_s"][d],pars["tau_s"])+part["mu_background"]*(b-a)/(part["window_s"] or 1)}
    out={"metadata":{"utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"pulse_grid_t0_s":T0_GRID,"pulse_grid_width_s":W_GRID,"n_templates":24,"correction":"Nominal chi-square multiples for pulse templates, separate union bound for discrete count tails","source":"joint_likelihood.py; 2308.01403 C4"},"null":{"loglike":ll0,"fixed_shape_parameters":pnull.tolist()},"pulse_scan":{"rows":rows,"maximum":maxrow,"nominal_chi2_times_24":pglob,"late_only_maximum":late_maxrow,"late_only_nominal_chi2_times_20":late_pglob},"late_window_scan":{"rows":late,"minimum_discrete_tail":best_late,"discrete_tail_union_bound":late_corr},"cooling_tail":tail,"runtime_s":time.time()-t}
    (ROOT/"results"/"scan_results.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    lines=[f"null_logL={ll0:.8f}",f"pulse_max_t0={maxrow['t0_s']} width={maxrow['width_s']} TS={maxrow['TS']:.6f} local_p={maxrow['local_p_chi2_1']:.6g} nominal_grid_reference={pglob:.6g}",f"late_pulse_max_t0={late_maxrow['t0_s']} width={late_maxrow['width_s']} TS={late_maxrow['TS']:.6f} nominal_grid_reference={late_pglob:.6g}",f"late_best_start={best_late['start_s']} discrete_joint_tail={best_late['discrete_joint_tail']:.6g} four_start_union_bound={late_corr:.6g}","late_rows="+json.dumps(late,sort_keys=True),"runtime_s=%.3f"%(time.time()-t)]
    (ROOT/"results"/"scan_summary.txt").write_text("\n".join(lines)+"\n"); print("\n".join(lines))

if __name__=="__main__": main()
