#!/usr/bin/env python3
"""Standalone PC-3819 common-口径 replay.

Run from any directory: python replay.py. Inputs are relative to this file in
submission/data, and the output is JSON on stdout. It uses measured fluxes and
recomputes luminosity distances at every trial Omega_m.
"""
import csv,json,math,itertools
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
D=Path(__file__).resolve().parents[1]/'data'
with open(D/'table_2112_118.csv',newline='') as f: A=list(csv.DictReader(f))
with open(D/'table_2512_113.csv',newline='') as f: B=list(csv.DictReader(f))
with open(D/'name_crosswalk_exact39.json') as f: E=json.load(f)['rows']
with open(D/'coordinate_audit.json') as f: C=json.load(f)['aliases']
C=[x for x in C if x.get('arcsec_sep') is not None]
K=math.log(10.0); CK=299792.458; MPC=3.0856775814913673e24
GX,GW=np.polynomial.legendre.leggauss(64)
def old(r): return dict(name=r['source'],z=float(r['z']),lf=float(r['logF']),sf=float(r['sig_logF']),tau=float(r['tau']),se=float(r['tau_sym']),rfe=float(r['RFe']),rse=float(r['sig_RFe']))
def new(r): return dict(name=r['source'],z=float(r['z']),lf=float(r['logF5100']),sf=float(r['sig_logF5100']),tau=float(r['tau']),se=.5*(float(r['tau_lo'])+float(r['tau_hi'])),rfe=float('nan'),rse=float('nan'))
OA=[old(x) for x in A]; NB=[new(x) for x in B]; BO={x['name']:x for x in OA}; BN={x['name']:x for x in NB}
pairs=[]
for x in E: pairs.append((BO[x['a']],BN[x['b']]))
for x in C: pairs.append((BO[x['a']],BN[x['b']]))

def xlum(rows,om):
 z=np.asarray([r['z'] for r in rows],float); zz=(GX[:,None]+1)*z[None,:]/2
 integ=z/2*np.sum(GW[:,None]/np.sqrt(np.maximum(1e-15,om*(1+zz)**3+1-om)),axis=0)
 dl=(1+z)*CK/70*integ*MPC
 return np.asarray([r['lf'] for r in rows])+math.log10(4*math.pi)+2*np.log10(dl)-44

def nll(t,rows,fixed=None,rfe=False):
 if fixed is None:
  if rfe: om,g,k,s=t
  else: om,g,s=t; k=0
 else:
  om=fixed
  if rfe: g,k,s=t
  else: g,s=t; k=0
 if not(0<=om<=1 and 0<g<=5 and 0<s<=5 and (not rfe or -10<=k<=10)): return 1e99
 x=xlum(rows,om); y=np.log10([r['tau'] for r in rows]); sf=np.array([r['sf'] for r in rows]); sl=np.array([r['se']/(r['tau']*K) for r in rows])
 rr=np.array([r['rfe'] if rfe else 0 for r in rows]); rs=np.array([r['rse'] if rfe else 0 for r in rows]); v=s*s+(g*sf)**2+sl*sl+(k*rs)**2; q=g*x+k*rr
 b=float(np.sum((y-q)/v)/np.sum(1/v)); return float(.5*np.sum((y-b-q)**2/v+np.log(2*math.pi*v)))
def fit(rows,rfe=False,fixed=None):
 if fixed is None:
  bounds=[(0,1),(0,5),(1e-8,5)] if not rfe else [(0,1),(0,5),(-10,10),(1e-8,5)]
  starts=[[.3,.45,.2],[.99,.45,.2]] if not rfe else [[.3,.45,-.2,.2],[.99,.45,-.2,.2]]
 else:
  bounds=[(0,5),(1e-8,5)] if not rfe else [(0,5),(-10,10),(1e-8,5)]
  starts=[[.45,.2]] if not rfe else [[.45,-.2,.2]]
 best=None
 for st in starts:
  a=minimize(lambda q:nll(q,rows,fixed,rfe),st,method='Nelder-Mead',options={'maxiter':3000,'xatol':1e-8,'fatol':1e-9})
  q=np.clip(a.x,[z[0] for z in bounds],[z[1] for z in bounds])
  a=minimize(lambda q:nll(q,rows,fixed,rfe),q,method='L-BFGS-B',bounds=bounds,options={'maxiter':3000,'ftol':1e-12})
  if best is None or a.fun<best.fun: best=a
 t=best.x; om=float(fixed if fixed is not None else t[0]); g=float(t[0] if fixed is not None else t[1]); k=float(t[1] if fixed is not None else (t[2] if rfe else 0)); s=float(t[-1])
 x=xlum(rows,om); y=np.log10([r['tau'] for r in rows]); rr=np.array([r['rfe'] if rfe else 0 for r in rows]); sf=np.array([r['sf'] for r in rows]); rs=np.array([r['rse'] if rfe else 0 for r in rows]); sl=np.array([r['se']/(r['tau']*K) for r in rows]); v=s*s+(g*sf)**2+sl*sl+(k*rs)**2; beta=float(np.sum((y-g*x-k*rr)/v)/np.sum(1/v)); out={'n':len(rows),'om':om,'beta':beta,'gamma':g,'k':k,'sigma':s,'nll':float(best.fun),'neg2loglike':float(2*best.fun)}
 if fixed is None:
  out['delta2lnL_om03']=2*(fit(rows,rfe,.3)['nll']-out['nll']); out['delta2lnL_om23']=2*(fit(rows,rfe,2/3)['nll']-out['nll'])
 return out
oldm=[p[0] for p in pairs]; newm=[p[1] for p in pairs]
def subst(active):
 out=[]
 for o,n in pairs:
  q=dict(o)
  if 'delay' in active: q['tau'],q['se']=n['tau'],n['se']
  if 'flux' in active: q['lf'],q['sf']=n['lf'],n['sf']
  if 'redshift' in active: q['z']=n['z']
  out.append(q)
 return out
start=fit(subst([])); end=fit(subst(['delay','flux','redshift'])); marg={x:[] for x in ('delay','flux','redshift')}
for order in itertools.permutations(marg):
 prev=fit(subst([]))
 active=[]
 for f in order:
  active.append(f); cur=fit(subst(active)); marg[f].append(cur['delta2lnL_om03']-prev['delta2lnL_om03']); prev=cur
out={'counts':{'old_full':len(OA),'new_full':len(NB),'validated_pairs':len(pairs)},'old_full':fit(OA),'new_full':fit(NB),'old_matched':fit(oldm),'new_matched':fit(newm),'old_matched_RFe3p':fit(oldm,True),'decomposition':{'start_delta2lnL_om03':start['delta2lnL_om03'],'end_delta2lnL_om03':end['delta2lnL_om03'],'total_change':end['delta2lnL_om03']-start['delta2lnL_om03'],'marginal_mean_range':{k:[float(np.mean(v)),float(np.min(v)),float(np.max(v))] for k,v in marg.items()}}}
print(json.dumps(out,indent=2))
