#!/usr/bin/env python3
"""Independent replay and per-object covariance/PSD validation for PC-5816."""
from __future__ import annotations
import json, math, pathlib
import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution
from run_analysis import (log_lum, lag_log_errors, lag_log_error_mean, fit_rl,
                          fwl_slope, MASS_BETA, MASS_ALPHA, LOG_EDD, LOG_BOL_CORR)
ROOT=pathlib.Path(__file__).resolve().parents[1]
SEED=5816
DF=pd.read_csv(ROOT/'data/agn_table.csv',lineterminator='\n')
SIG=pd.read_csv(ROOT/'data/sigma_proxy.csv',skipinitialspace=True,lineterminator='\n')
MATCH=DF.merge(SIG,on='name',how='inner',validate='one_to_one')
AN=json.loads((ROOT/'results/analysis.json').read_text())
COMB=[('Ha','Ha','logF_Ha','elogF_Ha'),('Ha','5100','logF_5100','elogF_5100'),('Hb','Ha','logF_Ha','elogF_Ha'),('Hb','5100','logF_5100','elogF_5100')]
OUT={'seed':SEED,'independent_solver':{},'lag_sign_branch_audit':{},'leave_one_out_from_analysis':{},'covariance_decomposition':{}}

# Independent optimizer and sign-branch audit.
for line,lum,fc,efc in COMB:
    x=log_lum(DF,fc)-44; y=np.log10(DF['tau_'+line]); su,sd=lag_log_errors(DF,'tau_'+line,'tau_'+line+'_up','tau_'+line+'_dn'); sx=DF[efc].to_numpy(float)
    def nll(p):
        b,g,s=p; pred=b+g*x; sy=np.where(pred>y,su,sd); var=s*s+sy*sy+(g*sx)**2; r=y-pred
        return .5*np.sum(r*r/var+np.log(2*np.pi*var))
    de=differential_evolution(nll,[(-1,4),(0,2),(1e-6,1)],seed=SEED,polish=True,tol=1e-9)
    key=f'{line}_{lum}'; ref=AN['fits'][key]
    OUT['independent_solver'][key]={'beta':float(de.x[0]),'gamma':float(de.x[1]),'sigma_int':float(de.x[2]),
      'max_abs_difference_vs_primary':float(np.max(np.abs(de.x-np.array([ref['beta'],ref['gamma'],ref['sigma_int']]))))}
    pred=ref['beta']+ref['gamma']*x
    OUT['lag_sign_branch_audit'][key]={'upper_branch_count':int(np.sum(pred>y)),'lower_branch_count':int(np.sum(pred<=y)),
      'upper_error_positive':bool(np.all(su>0)),'lower_error_positive':bool(np.all(sd>0)),
      'min_upper_error':float(np.min(su)),'min_lower_error':float(np.min(sd))}
    OUT['leave_one_out_from_analysis'][key]=AN['independent_sigma_slopes'][key]['leave_one_out']

# Exact covariance decomposition. Variables are [log F_Halpha, log F_5100,
# log tau_Halpha, log tau_Hbeta, log DeltaV_Hbeta].  A residual is a^T u;
# lambda_RM is b^T u plus a constant. The opened package has no per-object
# DeltaV uncertainty/covariance, so sigma_v is an explicit sensitivity scale.
SCALE_LIST=[0.0,0.05,0.10]
SIGMA_LHA=DF.elogF_Ha.to_numpy(float)
SIGMA_L5100=DF.elogF_5100.to_numpy(float)
SIGMA_YA=lag_log_error_mean(DF,'tau_Ha','tau_Ha_up','tau_Ha_dn')
SIGMA_YB=lag_log_error_mean(DF,'tau_Hb','tau_Hb_up','tau_Hb_dn')
NAMES=DF.name.to_numpy()

def vectors(gamma,line,lum):
    a=np.zeros(5); a[2 if line=='Ha' else 3]=1.0
    a[0 if lum=='Ha' else 1]=-gamma
    b=np.array([0.,1.,0.,-1.,-2.])
    return a,b

def cov_bound(a,b,s):
    return float(sum(abs(a[i]*b[j]+a[j]*b[i])*s[i]*s[j] for i in range(5) for j in range(i+1,5)))

def psd_check(a,b,s,rng,n_draw=300):
    max_violation=0.0; max_abs=0.0
    D=np.diag(s)
    for _ in range(n_draw):
        z=rng.normal(size=(5,5)); R=z@z.T
        d=np.sqrt(np.diag(R)); R=R/np.outer(d,d)
        Sigma=D@R@D
        c=float(a@Sigma@b); cdiag=float(np.sum(a*b*s*s)); bound=cov_bound(a,b,s)
        max_abs=max(max_abs,abs(c-cdiag)); max_violation=max(max_violation,abs(c-cdiag)-bound)
    return {'n_psd_draws':n_draw,'max_abs_offdiagonal_term':float(max_abs),'max_bound_violation':float(max(0,max_violation))}

for line,lum,fc,efc in COMB:
    key=f'{line}_{lum}'; gamma=AN['fits'][key]['gamma']; a,b=vectors(gamma,line,lum)
    recs=[]; sums={}
    for sv in SCALE_LIST:
        vals=[]; bounds=[]; psdmax=0.0
        for i,name in enumerate(NAMES):
            s=np.array([SIGMA_LHA[i],SIGMA_L5100[i],SIGMA_YA[i],SIGMA_YB[i],sv],float)
            cdiag=float(np.sum(a*b*s*s)); bound=cov_bound(a,b,s)
            chk=psd_check(a,b,s,np.random.default_rng(SEED+100000+i+int(1000*sv)),n_draw=300)
            psdmax=max(psdmax,chk['max_bound_violation'])
            recs.append({'name':str(name),'sigma_v_assumed_dex':sv,'sigma_vector':s.tolist(),
              'a_vector':a.tolist(),'b_vector':b.tolist(),'independent_diagonal_covariance':cdiag,
              'unknown_cross_covariance_absolute_bound':bound,'psd_check':chk,
              'interpretation':'a^T Sigma b decomposition; not a population correction'})
            vals.append(cdiag); bounds.append(bound)
        group=np.array([n in set(MATCH.name) for n in NAMES])
        for label,mask in [('all_41',np.ones(len(NAMES),dtype=bool)),(f'sigma_intersection_{sum(group)}',group)]:
            vv=np.asarray(vals)[mask]; bb=np.asarray(bounds)[mask]
            sums[f'{label}_sigma_v_{sv}']={'n':int(mask.sum()),'median_independent_diagonal_covariance':float(np.median(vv)),
              'mean_independent_diagonal_covariance':float(np.mean(vv)),'max_abs_independent_diagonal_covariance':float(np.max(np.abs(vv)),),
              'median_unknown_cross_covariance_bound':float(np.median(bb)),'max_unknown_cross_covariance_bound':float(np.max(bb)),
              'psd_bound_max_violation':float(psdmax)}
    OUT['covariance_decomposition'][key]={'variable_order':['logF_Halpha','logF_5100','logtau_Halpha','logtau_Hbeta','logDeltaV_Hbeta'],
      'lambda_formula':'log L5100 - log tau_Hbeta - 2 log DeltaV_Hbeta + constant',
      'error_scale_definition':'log-flux errors from Table I; log-lag sigma is the mean of upper/lower first-order propagated errors; sigma_v is an explicit 0/0.05/0.10 dex assumption because per-object line-width errors are absent.',
      'records':recs,'summaries':sums,
      'bound_formula':'sum_{i<j} |a_i b_j + a_j b_i| sigma_i sigma_j',
      'psd_statement':'Random positive-semidefinite correlation matrices satisfy the bound; maximum reported violation is zero up to floating-point tolerance.',
      'limitation':'No per-object H-beta line-width covariance is released; these are identified diagonal terms and valid cross-covariance bounds, not a numerical correction.'}

OUT['matching']={'n_all':len(DF),'n_sigma_intersection':len(MATCH),'n_missing':len(DF)-len(MATCH),
  'duplicate_names_in_sigma':int(SIG.name.duplicated().sum()),'matched_names':MATCH.name.tolist()}
OUT['fwl_statement']='Controlled slopes are evaluated by exact FWL residualization; no-control Spearman values are separate rank statistics.'
(ROOT/'results/validation.json').write_text(json.dumps(OUT,indent=2,sort_keys=True))
print(json.dumps(OUT,indent=2))
