#!/usr/bin/env python3
"""PC-3819 paired replay with status-aware 50/68-source bootstrap.

Default stdout is one JSON object and retains the historical old_full,
new_full, old_matched, new_matched and decomposition keys.  --bootstrap N
adds two N-replicate paired whole-source resampling blocks and a paired
68-minus-50 contrast block.  All intervals count only fits whose free and both
fixed-Omega constrained optimizations converged and whose profile likelihood
penalties are nonnegative within the stated tolerance.
"""
from __future__ import annotations
import argparse, csv, itertools, json, math, sys
import warnings
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

D = Path(__file__).resolve().parents[1] / "data"
with open(D / "table_2112_118.csv", newline="") as f: A = list(csv.DictReader(f))
with open(D / "table_2512_113.csv", newline="") as f: B = list(csv.DictReader(f))
with open(D / "name_crosswalk_exact39.json") as f: E = json.load(f)["rows"]
with open(D / "coordinate_audit.json") as f: C = [x for x in json.load(f)["aliases"] if x.get("arcsec_sep") is not None]
with open(D / "rm_id_audit.json") as f: R = json.load(f)["rows"]
K = math.log(10.0); CK = 299792.458; MPC = 3.0856775814913673e24
GX, GW = np.polynomial.legendre.leggauss(64)
TOL = 1e-7
warnings.filterwarnings("ignore", category=RuntimeWarning, module="scipy.optimize")

def old_record(r):
    return dict(name=r["source"], z=float(r["z"]), lf=float(r["logF"]), sf=float(r["sig_logF"]), tau=float(r["tau"]), se=float(r["tau_sym"]), rfe=float(r["RFe"]), rse=float(r["sig_RFe"]))
def new_record(r):
    return dict(name=r["source"], z=float(r["z"]), lf=float(r["logF5100"]), sf=float(r["sig_logF5100"],), tau=float(r["tau"]), se=.5*(float(r["tau_lo"])+float(r["tau_hi"])), rfe=float("nan"), rse=float("nan"))
OA=[old_record(x) for x in A]; NB=[new_record(x) for x in B]
BO={x["name"]:x for x in OA}; BN={x["name"]:x for x in NB}
pairs50=[(BO[x["a"]],BN[x["b"]],"exact-name") for x in E]
pairs50 += [(BO[x["a"]],BN[x["b"]],"coordinate-validated") for x in C]
pairs68=list(pairs50)+[(BO[x["old_name"]],BN["RM"+x["rmid"]],"grier-table1-coordinate") for x in R]

def prep(rows):
    return {k:np.asarray([r[k] for r in rows],float) for k in ("z","lf","sf","tau","se","rfe","rse")}
def lum_and_deriv(d,om):
    z=d["z"]; zz=(GX[:,None]+1.0)*z[None,:]/2.0
    e2=om*(1.0+zz)**3+1.0-om; e=np.sqrt(np.maximum(1e-15,e2))
    integ=z/2.0*np.sum(GW[:,None]/e,axis=0)
    de=-.5*((1.0+zz)**3-1.0)/(e**3)
    dinteg=z/2.0*np.sum(GW[:,None]*de,axis=0)
    dl=(1.0+z)*CK/70.0*integ*MPC
    x=d["lf"]+math.log10(4.0*math.pi)+2.0*np.log10(dl)-44.0
    dx=2.0/ K * np.divide(dinteg,integ,out=np.zeros_like(integ),where=integ!=0)
    return x,dx

def objective_grad(theta,d,fixed=None,rfe=False):
    if fixed is None:
        if rfe: om,g,k,s=theta
        else: om,g,s=theta; k=0.0
    else:
        om=float(fixed)
        if rfe: g,k,s=theta
        else: g,s=theta; k=0.0
    if not(0.0<=om<=1.0 and 0.0<g<=5.0 and 0.0<s<=5.0 and (not rfe or -10.0<=k<=10.0)):
        return 1e99,np.zeros(len(theta))
    x,dx=lum_and_deriv(d,om); y=np.log10(d["tau"]); sf=d["sf"]; sl=d["se"]/(d["tau"]*K); rr=d["rfe"] if rfe else np.zeros_like(y); rs=d["rse"] if rfe else np.zeros_like(y)
    var=s*s+(g*sf)**2+sl*sl+(k*rs)**2; q=g*x+k*rr; w=1.0/var; beta=float(np.sum((y-q)*w)/np.sum(w)); res=y-beta-q
    val=float(.5*np.sum(res*res*w+np.log(2.0*math.pi*var)))
    common=.5*(1.0-res*res*w)*w
    grads=[]
    if fixed is None: grads.append(float(np.sum(-res*g*dx*w)))
    grads.append(float(np.sum(-res*x*w)+np.sum(common*(2.0*g*sf*sf))))
    if rfe: grads.append(float(np.sum(-res*rr*w)+np.sum(common*(2.0*k*rs*rs))))
    grads.append(float(np.sum(common*(2.0*s))))
    return val,np.asarray(grads,float)

def fit(rows_or_data,rfe=False,fixed=None):
    d=rows_or_data if isinstance(rows_or_data,dict) else prep(rows_or_data)
    if fixed is None:
        bounds=([(0.0,1.0),(0.0,5.0),(1e-8,5.0)] if not rfe else [(0.0,1.0),(0.0,5.0),(-10.0,10.0),(1e-8,5.0)])
        starts=([[.3,.45,.2],[.99,.45,.2]] if not rfe else [[.3,.45,-.2,.2],[.99,.45,-.2,.2]])
    else:
        bounds=([(0.0,5.0),(1e-8,5.0)] if not rfe else [(0.0,5.0),(-10.0,10.0),(1e-8,5.0)])
        starts=([[.45,.2]] if not rfe else [[.45,-.2,.2]])
    best=None; attempts=[]
    for st in starts:
        fun=lambda q: objective_grad(q,d,fixed,rfe)
        a=minimize(lambda q: objective_grad(q,d,fixed,rfe)[0], st,
                   jac=lambda q: objective_grad(q,d,fixed,rfe)[1],
                   method="SLSQP", bounds=bounds,
                   options={"maxiter":3000,"ftol":1e-12,"disp":False})
        attempts.append({"success":bool(a.success),"message":str(a.message),"fun":float(a.fun),"nit":int(getattr(a,"nit",-1))})
        if best is None:
            best=a
        elif bool(a.success) and not bool(best.success):
            best=a
        elif bool(a.success)==bool(best.success) and a.fun<best.fun:
            best=a
    t=best.x; om=float(fixed if fixed is not None else t[0]); g=float(t[0] if fixed is not None else t[1]); k=float(t[1] if fixed is not None else (t[2] if rfe else 0.0)); s=float(t[-1]); x,_=lum_and_deriv(d,om); y=np.log10(d["tau"]); rr=d["rfe"] if rfe else np.zeros_like(y); sf=d["sf"]; rs=d["rse"] if rfe else np.zeros_like(y); sl=d["se"]/(d["tau"]*K); var=s*s+(g*sf)**2+sl*sl+(k*rs)**2; beta=float(np.sum((y-g*x-k*rr)/var)/np.sum(1.0/var))
    out={"n":int(len(y)),"success":bool(best.success),"message":str(best.message),"attempts":attempts,"om":om,"beta":beta,"gamma":g,"k":k,"sigma":s,"nll":float(best.fun),"neg2loglike":float(2.0*best.fun),"om_boundary_upper":bool(om>=1.0-1e-6),"om_boundary_lower":bool(om<=1e-6),"k_boundary":bool(rfe and abs(k)>=10.0-1e-6),"sigma_floor":bool(s<=1e-6)}
    if fixed is None:
        f03=fit(d,rfe,.3); f23=fit(d,rfe,2.0/3.0); out["delta2lnL_om03"]=float(2.0*(f03["nll"]-out["nll"])); out["delta2lnL_om23"]=float(2.0*(f23["nll"]-out["nll"])); out["fixed_om03_success"]=bool(f03["success"]); out["fixed_om23_success"]=bool(f23["success"]); out["fixed_om03"]=f03; out["fixed_om23"]=f23
    return out

def compact(f):
    ks=("n","success","message","om","beta","gamma","k","sigma","nll","neg2loglike","delta2lnL_om03","delta2lnL_om23","om_boundary_upper","om_boundary_lower","k_boundary","sigma_floor","fixed_om03_success","fixed_om23_success")
    return {k:f[k] for k in ks if k in f}
def substituted(pair,active):
    o,n,_=pair; q=dict(o)
    if "delay" in active:q["tau"],q["se"]=n["tau"],n["se"]
    if "flux" in active:q["lf"],q["sf"]=n["lf"],n["sf"]
    if "redshift" in active:q["z"]=n["z"]
    return q
def decomposition(pairs):
    fac=["delay","flux","redshift"]; marg={f:[] for f in fac}; start=fit([p[0] for p in pairs]); end=fit([substituted(p,fac) for p in pairs]); orders=[]
    for perm in itertools.permutations(fac):
        prev=fit([p[0] for p in pairs]); active=[]
        for f in perm:
            active.append(f); cur=fit([substituted(p,active) for p in pairs]); d=cur["delta2lnL_om03"]-prev["delta2lnL_om03"]; marg[f].append(float(d)); orders.append({"order":">".join(perm),"step":f,"delta2lnL_om03":float(d),"om":cur["om"],"gamma":cur["gamma"],"sigma":cur["sigma"]}); prev=cur
    return {"start_delta2lnL_om03":float(start["delta2lnL_om03"]),"end_delta2lnL_om03":float(end["delta2lnL_om03"]),"total_change":float(end["delta2lnL_om03"]-start["delta2lnL_om03"]),"orders":orders,"marginal_mean_range":{k:{"mean":float(np.mean(v)),"minimum":float(np.min(v)),"maximum":float(np.max(v)),"values":v} for k,v in marg.items()}}
def qblock(vals):
    a=np.asarray(vals,float)
    if len(a)==0:return {"n":0}
    return {"n":int(len(a)),"mean":float(np.mean(a)),"sd":float(np.std(a,ddof=1)) if len(a)>1 else 0.0,"p05":float(np.quantile(a,.05)),"p16":float(np.quantile(a,.16)),"median":float(np.quantile(a,.5)),"p84":float(np.quantile(a,.84)),"p95":float(np.quantile(a,.95)),"minimum":float(np.min(a)),"maximum":float(np.max(a))}
def status_summary(good,key):
    a=np.asarray([r[key] for r in good],float); return {"negative_count":int(np.sum(a<-TOL)),"minimum":float(np.min(a)) if len(a) else None,"maximum":float(np.max(a)) if len(a) else None,"interval":qblock(a)}
def bootstrap_sample(pairs,B,seed,keep_rows=True,draws=None,sampling_scheme="iid whole-pair"):
    rng=np.random.default_rng(seed) if draws is None else None; old=[p[0] for p in pairs]; new=[p[1] for p in pairs]; rows=[]
    for rep in range(B):
        ix=np.asarray(draws[rep],dtype=int) if draws is not None else rng.integers(0,len(pairs),size=len(pairs)); oo=[old[i] for i in ix]; nn=[new[i] for i in ix]
        try:
            o2=fit(oo); n2=fit(nn); orf=fit(oo,True)
            fits=[o2,n2,orf]; nonneg=all(f["delta2lnL_om03"]>=-TOL and f["delta2lnL_om23"]>=-TOL for f in fits); conv=all(f["success"] and f.get("fixed_om03_success",False) and f.get("fixed_om23_success",False) for f in fits); eligible=bool(conv and nonneg)
            rows.append({"replicate":rep,"indices":ix.tolist() if keep_rows else None,"sampling_scheme":sampling_scheme,"eligible":eligible,"converged":conv,"profile_nonnegative":nonneg,"net_change_2p":float(n2["delta2lnL_om03"]-o2["delta2lnL_om03"]),"old_2p_delta":float(o2["delta2lnL_om03"]),"new_2p_delta":float(n2["delta2lnL_om03"]),"old_rfe_delta":float(orf["delta2lnL_om03"]),"old_rfe_effect":float(orf["delta2lnL_om03"]-o2["delta2lnL_om03"]),"old_2p":compact(o2),"new_2p":compact(n2),"old_rfe":compact(orf)})
        except Exception as exc:
            rows.append({"replicate":rep,"indices":ix.tolist() if keep_rows else None,"sampling_scheme":sampling_scheme,"eligible":False,"converged":False,"profile_nonnegative":False,"exception":repr(exc)})
    good=[r for r in rows if r.get("eligible")]; conv=[r for r in rows if r.get("converged")]; raw=[r for r in rows if "net_change_2p" in r]
    profkeys={"old_2p_om03":("old_2p","delta2lnL_om03"),"old_2p_om23":("old_2p","delta2lnL_om23"),"new_2p_om03":("new_2p","delta2lnL_om03"),"new_2p_om23":("new_2p","delta2lnL_om23"),"old_rfe_om03":("old_rfe","delta2lnL_om03"),"old_rfe_om23":("old_rfe","delta2lnL_om23")}
    profile_nonnegative={}
    for name,(fitkey,delta_key) in profkeys.items():
        vals=[r[fitkey][delta_key] for r in raw]
        profile_nonnegative[name]={"count":len(vals),"nonnegative_count":sum(v>=-TOL for v in vals),"negative_count":sum(v<-TOL for v in vals),"minimum":min(vals) if vals else None,"maximum":max(vals) if vals else None}
    fixed_counts={}
    for fitkey in ("old_2p","new_2p","old_rfe"):
        fixed_counts[fitkey+"_om03_success"]=sum(bool(r[fitkey].get("fixed_om03_success",False)) for r in raw)
        fixed_counts[fitkey+"_om23_success"]=sum(bool(r[fitkey].get("fixed_om23_success",False)) for r in raw)
        fixed_counts[fitkey+"_free_success"]=sum(bool(r[fitkey].get("success",False)) for r in raw)
    return {"sample_size":len(pairs),"B":B,"seed":seed,"sampling_scheme":sampling_scheme,"raw_successful_replicates":len(raw),"eligible_replicates":len(good),"converged_replicates":len(conv),"exception_replicates":B-len(raw),"constraint_success_replicates":sum(bool(r.get("converged")) for r in raw),"profile_nonnegative_replicates":sum(bool(r.get("profile_nonnegative")) for r in raw),"fixed_constraint_success_counts":fixed_counts,"profile_nonnegative":profile_nonnegative,"new_rfe_control":{"available":False,"reason":"2512 table has no R_Fe measurement; no old R_Fe value is inherited into later rows"},"net_change_2p_interval":qblock([r["net_change_2p"] for r in good]),"old_rfe_effect_interval":qblock([r["old_rfe_effect"] for r in good]),"old_rfe_delta_interval":qblock([r["old_rfe_delta"] for r in good]),"boundary_counts":{"old_2p_om_upper":sum(r["old_2p"]["om_boundary_upper"] for r in raw),"new_2p_om_upper":sum(r["new_2p"]["om_boundary_upper"] for r in raw),"old_rfe_om_upper":sum(r["old_rfe"]["om_boundary_upper"] for r in raw),"old_rfe_k_boundary":sum(r["old_rfe"]["k_boundary"] for r in raw)},"rows":rows}
def main_point(pairs):
    old=[p[0] for p in pairs]; new=[p[1] for p in pairs]
    return {"old_matched":fit(old),"new_matched":fit(new),"old_matched_RFe3p":fit(old,True),"new_rfe_control":{"available":False,"reason":"2512 table has no R_Fe measurement; old R_Fe is not inherited into later rows"},"decomposition":decomposition(pairs)}
def pair_difference(b50,b68):
    r50=[r for r in b50["rows"] if r.get("eligible")]; r68=[r for r in b68["rows"] if r.get("eligible")]; by50={r["replicate"]:r for r in r50}; by68={r["replicate"]:r for r in r68}; ids=sorted(set(by50)&set(by68)); return {"paired_eligible_replicates":len(ids),"difference_68_minus_50":{"net_change_2p":qblock([by68[i]["net_change_2p"]-by50[i]["net_change_2p"] for i in ids]),"old_rfe_effect":qblock([by68[i]["old_rfe_effect"]-by50[i]["old_rfe_effect"] for i in ids])}}
def build(B=0,seed=3819):
    full_old=fit(OA); full_new=fit(NB); p68=main_point(pairs68); p50=main_point(pairs50); out={"counts":{"old_full":len(OA),"new_full":len(NB),"validated_pairs":len(pairs68)},"old_full":full_old,"new_full":full_new,"old_matched":p68["old_matched"],"new_matched":p68["new_matched"],"old_matched_RFe3p":p68["old_matched_RFe3p"],"new_rfe_control":p68["new_rfe_control"],"decomposition":p68["decomposition"],"samples":{"50":{"counts":{"pairs":len(pairs50)},**p50},"68":{"counts":{"pairs":len(pairs68)},**p68}},"bootstrap":{"B":0,"seed":seed,"status":"not_requested"}}
    if B>0:
        rng=np.random.default_rng(seed)
        draws50=[]; draws68=[]
        for _ in range(B):
            primary=rng.integers(0,len(pairs50),size=len(pairs50))
            extra=rng.integers(len(pairs50),len(pairs68),size=len(pairs68)-len(pairs50))
            draws50.append(primary)
            draws68.append(np.concatenate([primary,extra]))
        scheme50="shared primary-layer whole-pair resample: 50 draws from validated exact-name/coordinate layer"
        scheme68="the same 50 primary draws plus 18 independent whole-pair draws from the Grier-coordinate RM layer"
        b50=bootstrap_sample(pairs50,B,seed,draws=draws50,sampling_scheme=scheme50)
        b68=bootstrap_sample(pairs68,B,seed,draws=draws68,sampling_scheme=scheme68)
        out["bootstrap"]={"B":B,"seed":seed,"sampling_scheme":{"sample50":scheme50,"sample68":scheme68,"shared_primary_draws":True,"extra_rm_layer_size":18},"sample50":b50,"sample68":b68,**pair_difference(b50,b68)}
    independent_path=D / "independent_validation.json"
    if independent_path.exists():
        out["independent_validation"]=json.loads(independent_path.read_text())
    return out

def parse_args():
    ap=argparse.ArgumentParser(); ap.add_argument("--bootstrap",type=int,default=0); ap.add_argument("--seed",type=int,default=3819); ap.add_argument("--output",type=Path,default=None); return ap.parse_args()
if __name__=="__main__":
    args=parse_args(); result=build(args.bootstrap,args.seed); payload=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n";
    if args.output is not None: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(payload)
    sys.stdout.write(payload)
