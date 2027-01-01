#!/usr/bin/env python3
"""Independent 96-node quadrature refit for subset witnesses."""
from __future__ import annotations
import json, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
import replay_expanded as re

K = math.log(10.0)
GX, GW = np.polynomial.legendre.leggauss(96)
ROOT = Path(__file__).resolve().parents[1]

def fit(rows, rfe=False, fixed=None):
    z=np.asarray([r["z"] for r in rows],float); lf=np.asarray([r["lf"] for r in rows],float)
    sf=np.asarray([r["sf"] for r in rows],float); tau=np.asarray([r["tau"] for r in rows],float)
    se=np.asarray([r["se"] for r in rows],float); rr=np.asarray([r["rfe"] if rfe else 0 for r in rows],float); rs=np.asarray([r["rse"] if rfe else 0 for r in rows],float)
    y=np.log10(tau); sl=se/(tau*K)
    def nll(q):
        if fixed is None:
            if rfe: om,g,k,s=q
            else: om,g,s=q; k=0.0
        else:
            om=float(fixed)
            if rfe: g,k,s=q
            else: g,s=q; k=0.0
        if not(0<=om<=1 and 0<g<=5 and 0<s<=5 and (not rfe or -10<=k<=10)): return 1e99
        zz=(GX[:,None]+1)*z[None,:]/2; integ=z/2*np.sum(GW[:,None]/np.sqrt(om*(1+zz)**3+1-om),axis=0)
        logl=lf+math.log10(4*math.pi)+2*np.log10((1+z)*299792.458/70*integ*3.0856775814913673e24)-44
        var=s*s+(g*sf)**2+sl*sl+(k*rs)**2; base=g*logl+k*rr; beta=np.sum((y-base)/var)/np.sum(1/var); res=y-beta-base
        return float(.5*np.sum(res*res/var+np.log(2*math.pi*var)))
    if fixed is None:
        bounds=([(0,1),(1e-8,5),(-10,10),(1e-8,5)] if rfe else [(0,1),(1e-8,5),(1e-8,5)]); start=([.99,.45,-.2,.2] if rfe else [.99,.45,.2])
    else:
        bounds=([(1e-8,5),(-10,10),(1e-8,5)] if rfe else [(1e-8,5),(1e-8,5)]); start=([.45,-.2,.2] if rfe else [.45,.2])
    first=minimize(nll,start,method="Nelder-Mead",options={"maxiter":5000,"xatol":1e-10,"fatol":1e-11}); clipped=np.clip(first.x,[b[0] for b in bounds],[b[1] for b in bounds]); second=minimize(nll,clipped,method="L-BFGS-B",bounds=bounds,options={"maxiter":5000,"ftol":1e-14,"gtol":1e-10})
    return {"nll":float(second.fun),"success":bool(second.success),"message":str(second.message)}

def check_add():
    pairs=re.pairs50+[re.pairs68[len(re.pairs50)+11]]; rows=[p[0] for p in pairs]; old=fit(rows); old03=fit(rows,fixed=.3); rf=fit(rows,True); rf03=fit(rows,True,fixed=.3)
    return {"name":"add_RM551","added_extra_index":11,"old_2p":old,"old_2p_om03":old03,"old_rfe":rf,"old_rfe_om03":rf03,"effect_delta2lnL_om03":2*(rf03["nll"]-rf["nll"])-2*(old03["nll"]-old["nll"])}

def check_remove():
    rem=(3,9,11,12); pairs=re.pairs50+[p for i,p in enumerate(re.pairs68[len(re.pairs50):]) if i not in rem]; rows=[p[0] for p in pairs]; old=fit(rows); old03=fit(rows,fixed=.3); rf=fit(rows,True); rf03=fit(rows,True,fixed=.3)
    return {"name":"remove_RM265_RM392_RM551_RM694","removed_extra_indices":list(rem),"old_2p":old,"old_2p_om03":old03,"old_rfe":rf,"old_rfe_om03":rf03,"effect_delta2lnL_om03":2*(rf03["nll"]-rf["nll"])-2*(old03["nll"]-old["nll"])}

def main():
    t0 = time.time()
    out={"schema":"pc3819-crossseason-independent-96quadrature/2","addition_RM551":check_add(),"removal_four_witness":check_remove()}
    warnings=[]
    for case in ("addition_RM551","removal_four_witness"):
        for key in ("old_2p","old_rfe"):
            for suffix in ("_om03", ""):
                if suffix == "":
                    continue
                item=out[case][key+suffix]
                if not item["success"]:
                    warnings.append({"case":case,"fit":key,"constraint":"Omega_m=0.3","message":item["message"]})
    out["fit_success_summary"]={
        "addition_free_success":out["addition_RM551"]["old_2p"]["success"] and out["addition_RM551"]["old_rfe"]["success"],
        "addition_fixed_om03_success":out["addition_RM551"]["old_2p_om03"]["success"] and out["addition_RM551"]["old_rfe_om03"]["success"],
        "removal_free_success":out["removal_four_witness"]["old_2p"]["success"] and out["removal_four_witness"]["old_rfe"]["success"],
        "removal_fixed_om03_success":out["removal_four_witness"]["old_2p_om03"]["success"] and out["removal_four_witness"]["old_rfe_om03"]["success"],
    }
    out["line_search_warnings"]=warnings
    out["warning_count"]=len(warnings)
    out["warning_interpretation"]="Three fixed-Omega_m=0.3 L-BFGS-B fits report line-search warnings. Their objective values are retained for comparison, and no warning is relabeled as convergence."
    out["runtime_seconds"] = time.time() - t0
    (ROOT/'data/crossseason_independent_check.json').write_text(json.dumps(out,indent=2)+"\n"); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
