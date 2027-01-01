#!/usr/bin/env python3
"""Descriptive analysis of AFINO labels; not a population occurrence estimate."""
import csv, json, math
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr, pearsonr, norm

HERE=Path(__file__).resolve().parent
rows=list(csv.DictReader((HERE/'results/afino_catalogue.csv').open()))
r=[v for v in rows if '20110101'<=v['date']<='20181231' and
   v['instrument']=='GOES' and v['waveband']=='1-8A' and
   v['class'][:1] in ('M','X') and int(v['duration_s'])>=400]

def flux(v):
    return float(v['class'][1:]) * (1e-5 if v['class'][0]=='M' else 1e-4)

def logistic(data):
    x=np.array([[1,math.log2(int(v['duration_s'])/600),math.log10(flux(v)/1e-5)] for v in data])
    y=np.array([v['detection']=='Yes' for v in data],dtype=float)
    def obj(beta):
        z=x@beta
        return float(np.logaddexp(0,z).sum()-np.dot(y,z))
    def grad(beta): return x.T@(expit(x@beta)-y)
    fit=minimize(obj,np.zeros(3),jac=grad,method='BFGS',tol=1e-10)
    if not fit.success and np.linalg.norm(fit.jac)>1e-6: raise RuntimeError(fit.message)
    p=expit(x@fit.x)
    bread=np.linalg.inv(x.T@(x*(p*(1-p))[:,None]))
    meat=np.zeros((3,3))
    for day in sorted(set(v['date'] for v in data)):
        mask=np.array([v['date']==day for v in data]); score=(x[mask].T@(y[mask]-p[mask])); meat+=np.outer(score,score)
    g=len(set(v['date'] for v in data)); n=len(data); k=3
    cov=bread@meat@bread * (g/(g-1))*((n-1)/(n-k))
    se=np.sqrt(np.diag(cov)); out={}
    for name,b,s in zip(('intercept','per_doubling_duration','per_decade_class_flux'),fit.x,se):
        out[name]={'log_odds':float(b),'se_cluster_day':float(s),'odds_ratio':float(np.exp(b)),
                   'or_ci_95':[float(np.exp(b-1.96*s)),float(np.exp(b+1.96*s))],
                   'p_normal_two_sided':float(2*norm.sf(abs(b/s)))}
    return {'n':len(data),'dates':g,'predictors':'intercept, log2(duration/600 s), log10(reported GOES peak-class flux/1e-5)',
            'uncertainty':'Wald sandwich errors clustered by UTC date, finite-sample correction', 'coefficients':out}

def by_bins(data):
    acc=defaultdict(lambda: Counter())
    for v in data:
        t=int(v['duration_s']); b='400-899' if t<900 else '900-1799' if t<1800 else '1800+'
        acc[b][v['detection']]+=1
    return {k:{'yes':c['Yes'],'no':c['No'],'fraction_yes':c['Yes']/(c['Yes']+c['No'])} for k,c in sorted(acc.items())}

def correlations(data):
    det=[v for v in data if v['detection']=='Yes' and v['period_s']]
    periods=np.array([float(v['period_s']) for v in det]); dur=np.array([int(v['duration_s']) for v in det]); cl=np.array([flux(v) for v in det]);
    return {'n':len(det),'spearman_period_duration':float(spearmanr(periods,dur).statistic),
            'spearman_period_class':float(spearmanr(periods,cl).statistic),
            'pearson_logperiod_logduration':float(pearsonr(np.log(periods),np.log(dur)).statistic),
            'pearson_logperiod_logclass':float(pearsonr(np.log(periods),np.log(cl)).statistic)}

summary={'filter':'2011-2018 inclusive; GOES 1-8 A; reported M/X; duration >=400 s',
         'caveat':'selected catalogue, unknown trigger denominator; class is reported observed class, not background-subtracted; full flare window, not phase separated',
         'n':len(r),'labels':dict(Counter(v['detection'] for v in r)),
         'quality_by_label':{d:dict(Counter(v['flags'] for v in r if v['detection']==d)) for d in ['Yes','No']},
         'duration_bins':by_bins(r),'logistic':logistic(r),'detected_only_correlations':correlations(r)}
# Sensitivity analysis: keep rows without short-series S flag and without poor S1
# fit B1 flag, applied uniformly to both detection labels. This is a post-fit
# selection and is not a replacement for the paper's actual 5519-event cohort.
clean=[v for v in r if "'S'" not in v['flags'] and "'B1'" not in v['flags']]
summary['sensitivity_exclude_S_and_B1']={'n':len(clean),'labels':dict(Counter(v['detection'] for v in clean)),
                                        'logistic':logistic(clean),'detected_only_correlations':correlations(clean)}
(HERE/'results/catalogue_analysis.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
