#!/usr/bin/env python3
"""Independent Powell-parameterization check for replay_expanded.py.

This deliberately avoids the SLSQP analytic-gradient optimizer: it profiles
beta but uses Powell in transformed coordinates
(logit(Omega_m), log(gamma), log(sigma), atanh(k/10)).
It checks the two main samples and the most extreme eligible bootstrap draws.
"""
from __future__ import annotations
import argparse,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
import replay_expanded as re

TOL=1e-5

def sigmoid(x):
    x=float(x)
    if x >= 0.0:
        q=math.exp(-x); return 1.0/(1.0+q)
    q=math.exp(x); return q/(1.0+q)

def logit(p):
    # Keep transformed starts inside the finite Powell box [-12, 12].
    p=min(sigmoid(12.0),max(sigmoid(-12.0),float(p)))
    return math.log(p/(1.0-p))

def unpack(u,fixed=None,rfe=False):
    j=0
    if fixed is None:
        om=sigmoid(u[j]); j+=1
    else:
        om=float(fixed)
    g=math.exp(u[j]); j+=1
    if rfe:
        k=10.0*math.tanh(u[j]); j+=1
    else:
        k=0.0
    s=math.exp(u[j])
    return om,g,k,s

def p_nll(theta,d,fixed=None,rfe=False):
    om,g,k,s=unpack(theta,fixed,rfe)
    if not(0<=om<=1 and 0<g<=5 and 0<s<=5 and (not rfe or -10<=k<=10)):return 1e99
    x,_=re.lum_and_deriv(d,om); y=np.log10(d['tau']); sf=d['sf']; sl=d['se']/(d['tau']*re.K); rr=d['rfe'] if rfe else np.zeros_like(y); rs=d['rse'] if rfe else np.zeros_like(y)
    var=s*s+(g*sf)**2+sl*sl+(k*rs)**2; q=g*x+k*rr; w=1/var; beta=float(np.sum((y-q)*w)/np.sum(w)); z=y-beta-q
    return float(.5*np.sum(z*z*w+np.log(2*np.pi*var)))

def p_fit(rows,rfe=False,fixed=None,start_hint=None):
    d=re.prep(rows)
    if fixed is None:
        bounds=[(-12,12),(math.log(1e-6),math.log(5)),(math.log(1e-8),math.log(5))] if not rfe else [(-12,12),(math.log(1e-6),math.log(5)),(-5,5),(math.log(1e-8),math.log(5))]
        starts=( [logit(.99),math.log(.45),math.log(.2)], [logit(.3),math.log(.45),math.log(.2)] ) if not rfe else ( [logit(.99),math.log(.45),math.atanh(-.2/10.0),math.log(.2)], [logit(.3),math.log(.45),math.atanh(-.2/10.0),math.log(.2)] )
    else:
        bounds=[(math.log(1e-6),math.log(5)),(math.log(1e-8),math.log(5))] if not rfe else [(math.log(1e-6),math.log(5)),(-5,5),(math.log(1e-8),math.log(5))]
        starts=( [math.log(.45),math.log(.2)], ) if not rfe else ( [math.log(.45),math.atanh(-.2/10.0),math.log(.2)], )
    if start_hint is not None and fixed is None:
        hs=[logit(start_hint['om']),math.log(start_hint['gamma'])] + ([math.atanh(max(-.999999,min(.999999,start_hint['k']/10.0)))] if rfe else []) + [math.log(start_hint['sigma'])]
        starts=tuple(starts)+(tuple(hs),)
    starts=tuple(tuple(min(hi,max(lo,float(v))) for v,(lo,hi) in zip(st,bounds)) for st in starts)
    results=[minimize(lambda q:p_nll(q,d,fixed,rfe),st,method='Powell',bounds=bounds,options={'maxiter':10000,'xtol':1e-11,'ftol':1e-11}) for st in starts]
    successful=[a for a in results if a.success]
    a=min(successful if successful else results,key=lambda q:q.fun)
    om,g,k,s=unpack(a.x,fixed,rfe); out={'success':bool(a.success),'message':str(a.message),'nll':float(a.fun),'om':om,'gamma':g,'k':k,'sigma':s}
    if fixed is None:
        f03=p_fit(rows,rfe,.3); f23=p_fit(rows,rfe,2/3); out['delta2lnL_om03']=2*(f03['nll']-out['nll']); out['delta2lnL_om23']=2*(f23['nll']-out['nll'])
    return out

def rows_for(pairs,indices):
    return [pairs[i][0] for i in indices],[pairs[i][1] for i in indices]
def cmp(a,b):
    keys=('om','gamma','k','sigma','nll','delta2lnL_om03','delta2lnL_om23')
    return {k:{'powell':a.get(k),'slsqp':b.get(k),'absdiff':abs(a[k]-b[k]) if k in a and k in b else None} for k in keys if k in a and k in b}
def main_recheck():
    out={}
    for name,pairs in [('50',re.pairs50),('68',re.pairs68)]:
        old=[p[0] for p in pairs]; new=[p[1] for p in pairs]; main=re.main_point(pairs)
        out[name]={'old_2p':{'powell':p_fit(old,start_hint=main['old_matched']),'slsqp':main['old_matched']},'new_2p':{'powell':p_fit(new,start_hint=main['new_matched']),'slsqp':main['new_matched']},'old_rfe':{'powell':p_fit(old,True,start_hint=main['old_matched_RFe3p']),'slsqp':main['old_matched_RFe3p']}}
        for q in out[name].values(): q['comparison']=cmp(q['powell'],q['slsqp'])
    return out

def anomaly_recheck(replay):
    out={}
    for name,pairs in [('50',re.pairs50),('68',re.pairs68)]:
        rows=[r for r in replay['bootstrap']['sample'+name]['rows'] if r.get('eligible')]
        chosen=[]
        for metric in ('net_change_2p','old_rfe_effect'):
            if rows:
                chosen += [('min_'+metric,min(rows,key=lambda x:x[metric])),('max_'+metric,max(rows,key=lambda x:x[metric]))]
        rec=[]
        seen=set()
        for label,row in chosen:
            if row['replicate'] in seen: continue
            seen.add(row['replicate']); ix=row['indices']; old,new=rows_for(pairs,ix)
            rec.append({'label':label,'replicate':row['replicate'],'indices':ix,'stored':{'net_change_2p':row['net_change_2p'],'old_rfe_effect':row['old_rfe_effect']},'old_2p':{'powell':p_fit(old,start_hint=row['old_2p']),'slsqp':row['old_2p']},'new_2p':{'powell':p_fit(new,start_hint=row['new_2p']),'slsqp':row['new_2p']},'old_rfe':{'powell':p_fit(old,True,start_hint=row['old_rfe']),'slsqp':row['old_rfe']}})
            for k in ('old_2p','new_2p','old_rfe'):rec[-1][k]['comparison']=cmp(rec[-1][k]['powell'],rec[-1][k]['slsqp'])
        out[name]=rec
    return out

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--replay-output',type=Path,default=Path('../data/replay_expanded_output.json')); ap.add_argument('--output',type=Path,default=Path('../data/independent_validation.json')); args=ap.parse_args()
    replay=json.load(open(args.replay_output)); out={'optimizer':'Powell transformed profile-beta parameterization: logit(Omega_m), log(gamma), log(sigma), atanh(k/10)','main':main_recheck()}
    if replay.get('bootstrap',{}).get('B',0)>0: out['anomalies']=anomaly_recheck(replay)
    else: out['anomalies_status']='bootstrap output not supplied'
    args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n'); print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
if __name__=='__main__':main()
