import sys,json,numpy as np
sys.path.insert(0,'PC-3819'); import baseline_repro as b
from scipy.stats import spearmanr,linregress
D=b.read_2512();Q=[r for r in D if r['has_all3']]
# Flux/log-lum offsets; distance cancels exactly for same z, so these are cosmology independent.
for key in ('Hbeta','OIII'):
 f='logF'+key; d=np.array([r[f]-r['logF5100'] for r in Q]); print(key,'N',len(d),'mean',d.mean(),'median',np.median(d),'std',d.std(ddof=1),'q16/84',np.quantile(d,[.16,.84]))
# Fit the same lag against each proxy at fixed Om=.3 to inspect paired residual differences.
def fit_fixed(f,pivot):
 q=Q; z=[r['z'] for r in q];lf=[r[f] for r in q];sf=[r['sig_'+f] for r in q];tau=[r['tau'] for r in q];st=[r['sig_logtau_sym'] for r in q];return b.fit_rl(z,lf,sf,tau,st,om_free=False,pivot=pivot)
for key,f,p in [('5100','logF5100',44),('Hbeta','logFHbeta',42),('OIII','logFOIII',42)]: print(key,fit_fixed(f,p))
