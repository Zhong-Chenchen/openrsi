#!/usr/bin/env python3
"""Controlled paired substitutions for PC-3819.

All decomposition fits use one common convention: fixed H0=70, flat Lambda-CDM,
flux-derived luminosities, log10 lags, symmetric first-order lag errors (the
printed symmetrized error for 2112 and the mean of the two printed errors for
2512), and the same flat priors. The source-faithful directional likelihood is
kept in baseline_repro.py; this script is explicitly the common-口径 audit.
"""
from __future__ import annotations
import sys
import csv, json, itertools, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT))
import baseline_repro as br
OUT=ROOT/'work'
LN10=math.log(10.0)
GL_X, GL_W=np.polynomial.legendre.leggauss(64)

def fast_loglum(rows, om):
    z=np.asarray([r['z'] for r in rows],float)
    zz=(GL_X[:,None]+1.0)*z[None,:]/2.0
    ee=np.sqrt(np.maximum(1e-15,om*(1.0+zz)**3+(1.0-om)))
    integ=(z/2.0)*np.sum(GL_W[:,None]/ee,axis=0)
    dl=(1.0+z)*br.C_KMS/70.0*integ*br.MPC_CM
    return np.asarray([r['logf'] for r in rows],float)+math.log10(4*math.pi)+2*np.log10(dl)-44.0

def load_csv(name):
    with open(ROOT/'work/baseline'/name,newline='') as f:
        return list(csv.DictReader(f))

a=load_csv('table_2112_118.csv')
b=load_csv('table_2512_113.csv')
with open(OUT/'baseline'/'name_crosswalk.json') as f: exact_cw=json.load(f)['rows']
with open(OUT/'rm_id_audit.json') as f: rm_cw=json.load(f)['rows']
with open(OUT/'baseline'/'coordinate_audit.json') as f: coord_cw=json.load(f)['aliases']

# Each row used by the common fit has z, logf, sigf, tau and a symmetric day error.
def old_record(r):
    return dict(name=r['source'], z=float(r['z']), logf=float(r['logF']), sigf=float(r['sig_logF']),
                tau=float(r['tau']), se=float(r['tau_sym']), rfe=float(r['RFe']),
                rfe_se=float(r['sig_RFe']), origin='2112', line=int(r['line']))
def new_record(r):
    return dict(name=r['source'], z=float(r['z']), logf=float(r['logF5100']), sigf=float(r['sig_logF5100']),
                tau=float(r['tau']), se=0.5*(float(r['tau_lo'])+float(r['tau_hi'])),
                rfe=float('nan'), rfe_se=float('nan'), origin='2512', line=int(r['line']))
old=[old_record(r) for r in a]
new=[new_record(r) for r in b]

def nll(theta, rows, fixed_om=None, include_rfe=False):
    if fixed_om is None:
        if include_rfe: om,gam,k,sig=theta
        else: om,gam,sig=theta; k=0.0
    else:
        om=float(fixed_om)
        if include_rfe: gam,k,sig=theta
        else: gam,sig=theta; k=0.0
    if not (0 <= om <= 1 and 0 < gam <= 5 and 0 < sig <= 5): return 1e100
    if include_rfe and not -10 <= k <= 10: return 1e100
    x=fast_loglum(rows,om)
    y=np.log10(np.asarray([r['tau'] for r in rows],float))
    sf=np.asarray([r['sigf'] for r in rows],float)
    sl=np.asarray([r['se']/(r['tau']*LN10) for r in rows],float)
    rr=np.asarray([r['rfe'] if include_rfe else 0.0 for r in rows],float)
    sr=np.asarray([r['rfe_se'] if include_rfe else 0.0 for r in rows],float)
    var=sig*sig+(gam*sf)**2+sl*sl+(k*sr)**2
    base=gam*x+k*rr
    beta=float(np.sum((y-base)/var)/np.sum(1.0/var))
    res=y-beta-base
    return float(0.5*np.sum(res*res/var+np.log(2*math.pi*var)))

def fit(rows, include_rfe=False, fixed_om=None):
    if fixed_om is None:
        bounds=[(0,1),(0,5),(1e-8,5)] if not include_rfe else [(0,1),(0,5),(-10,10),(1e-8,5)]
        starts=[[0.3,0.45,0.2],[0.99,0.45,0.2]] if not include_rfe else [[0.3,0.45,-0.2,0.2],[0.99,0.45,-0.2,0.2]]
    else:
        bounds=[(0,5),(1e-8,5)] if not include_rfe else [(0,5),(-10,10),(1e-8,5)]
        starts=[[0.45,0.2]] if not include_rfe else [[0.45,-0.2,0.2]]
    best=None
    for st in starts:
        r=minimize(lambda x:nll(x,rows,fixed_om,include_rfe),st,method='Nelder-Mead',options={'maxiter':3000,'xatol':1e-8,'fatol':1e-9})
        x=np.clip(r.x,[z[0] for z in bounds],[z[1] for z in bounds])
        q=minimize(lambda z:nll(z,rows,fixed_om,include_rfe),x,method='L-BFGS-B',bounds=bounds,options={'maxiter':3000,'ftol':1e-12,'gtol':1e-8})
        if best is None or q.fun < best.fun: best=q
    th=best.x
    if fixed_om is None:
        om=float(th[0]); gam=float(th[1]); k=float(th[2]) if include_rfe else 0.0; sig=float(th[-1])
    else:
        om=float(fixed_om); gam=float(th[0]); k=float(th[1]) if include_rfe else 0.0; sig=float(th[-1])
    # derive beta at final parameters
    x=fast_loglum(rows,om); y=np.log10(np.asarray([r['tau'] for r in rows],float))
    rr=np.asarray([r['rfe'] if include_rfe else 0.0 for r in rows],float); sf=np.asarray([r['sigf'] for r in rows],float)
    sr=np.asarray([r['rfe_se'] if include_rfe else 0.0 for r in rows],float); sl=np.asarray([r['se']/(r['tau']*LN10) for r in rows],float)
    var=sig*sig+(gam*sf)**2+sl*sl+(k*sr)**2
    beta=float(np.sum((y-gam*x-k*rr)/var)/np.sum(1/var))
    return dict(n=len(rows), success=bool(best.success), message=str(best.message), nll=float(best.fun), neg2loglike=float(2*best.fun), om=om,beta=beta,gamma=gam,k=k,sigma=sig,om_boundary=(om<1e-6 or om>1-1e-6))

def metric(rows, include_rfe=False):
    free=fit(rows,include_rfe)
    f03=fit(rows,include_rfe,fixed_om=0.3)
    f23=fit(rows,include_rfe,fixed_om=2/3)
    free['delta2lnL_om03']=float(2*(f03['nll']-free['nll']))
    free['delta2lnL_om23']=float(2*(f23['nll']-free['nll']))
    free['fixed_om03']=f03; free['fixed_om23']=f23
    return free

def paired_rows():
    out=[]
    by_old={r['name']:r for r in old}; by_new={r['name']:r for r in new}
    specs=[(m['a'],m['b'],'exact-name',m['ref']) for m in exact_cw]
    specs += [(m['a'],m['b'],'coordinate-validated',m['ref2112']) for m in coord_cw if m.get('arcsec_sep') is not None]
    specs += [(m['old_name'],'RM'+m['rmid'],'grier-table1-coordinate',m['old_ref']) for m in rm_cw]
    for sa,sb,method,ref in specs:
        if sa not in by_old or sb not in by_new: continue
        o=dict(by_old[sa]); n=dict(by_new[sb]); m={'source2112':sa,'source2512':sb,'method':method,'ref2112':ref}
        o['match_method']=method; n['match_method']=method
        out.append((o,n,m))
    return out

pairs=paired_rows()
old_match=[x[0] for x in pairs]; new_match=[x[1] for x in pairs]

def substituted(pair, active):
    o,n,_=pair
    r=dict(o)
    if 'delay' in active:
        r['tau']=n['tau']; r['se']=n['se']
    if 'flux' in active:
        r['logf']=n['logf']; r['sigf']=n['sigf']
    if 'redshift' in active:
        r['z']=n['z']
    return r

def state(active):
    return [substituted(p,active) for p in pairs]

def scalar(m): return float(m['delta2lnL_om03'])

def decomposition():
    fac=['delay','flux','redshift']; order_rows=[]; marg={f:[] for f in fac}
    start=metric(state([])); end=metric(state(fac))
    for perm in itertools.permutations(fac):
        prev=metric(state([])); active=[]
        for f in perm:
            active.append(f); cur=metric(state(active)); d=scalar(cur)-scalar(prev)
            marg[f].append(d)
            order_rows.append(dict(order='>'.join(perm),step=f,delta2lnL_om03=d,om=cur['om'],gamma=cur['gamma'],sigma=cur['sigma']))
            prev=cur
    avg={f:dict(mean=float(np.mean(v)),minimum=float(np.min(v)),maximum=float(np.max(v)),values=v) for f,v in marg.items()}
    return dict(start=start,end=end,total_change=scalar(end)-scalar(start),orders=order_rows,average=avg)

# Bootstrap only the paired scalar contrast; this is a paired-object uncertainty audit,
# not an independent posterior.  Seed and B are recorded explicitly.
def bootstrap(B=500,seed=3819):
    rng=np.random.default_rng(seed); vals=[]; fails=0
    for bidx in range(B):
        ix=rng.integers(0,len(pairs),size=len(pairs))
        oo=[old_match[i] for i in ix]; nn=[new_match[i] for i in ix]
        try:
            fo=metric(oo); fn=metric(nn)
            vals.append(dict(old=float(fo['delta2lnL_om03']),new=float(fn['delta2lnL_om03']),change=float(fn['delta2lnL_om03']-fo['delta2lnL_om03']),old_om=fo['om'],new_om=fn['om']))
        except Exception:
            fails+=1
    ch=np.array([v['change'] for v in vals])
    return dict(B=B,seed=seed,successful=len(vals),failed=fails,change_mean=float(np.mean(ch)) if len(ch) else None,
                change_p05=float(np.quantile(ch,.05)) if len(ch) else None,change_median=float(np.quantile(ch,.5)) if len(ch) else None,
                change_p95=float(np.quantile(ch,.95)) if len(ch) else None,rows=vals)

summary={
 'convention':{'H0':70.0,'flat_LCDM_prior_Om':[0,1],'lag_error':'symmetric first-order; old printed sym, new mean(lower,upper)','luminosity':'recomputed from flux at every Om; no reference logL frozen','seed_bootstrap':3819},
 'counts':{'old_full':len(old),'new_full':len(new),'matched':len(pairs),'crosswalk_methods':{k:sum(m['method']==k for _,_,m in pairs) for k in sorted(set(m['method'] for _,_,m in pairs))}},
 'fit_old_full':metric(old), 'fit_old_matched':metric(old_match), 'fit_new_matched':metric(new_match), 'fit_new_full':metric(new),
 'fit_old_RFe_2p':metric(old), 'fit_old_RFe_3p':metric(old,True), 'fit_old_matched_RFe_3p':metric(old_match,True),
 'fit_old_exact39_2p':metric([p[0] for p in pairs if p[2]['method']=='exact-name']),
 'fit_old_exact39_RFe_3p':metric([p[0] for p in pairs if p[2]['method']=='exact-name'],True),
 'fit_old_coordinate11_2p':metric([p[0] for p in pairs if p[2]['method']=='coordinate-validated']),
 'paired_substitution':decomposition(),
 'bootstrap':bootstrap(500,3819)
}
(OUT/'incremental_expanded_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False))
# Human-readable compact output
print(json.dumps({k:summary[k] for k in ('counts','fit_old_full','fit_old_matched','fit_new_matched','fit_new_full','fit_old_RFe_2p','fit_old_RFe_3p')},indent=2,ensure_ascii=False))
print('decomp',json.dumps(summary['paired_substitution']['average'],indent=2))
print('bootstrap',json.dumps({k:summary['bootstrap'][k] for k in ('B','seed','successful','failed','change_mean','change_p05','change_median','change_p95')},indent=2))
