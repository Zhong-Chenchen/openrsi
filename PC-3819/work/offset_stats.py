import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
from scipy.stats import spearmanr,linregress
D=b.read_2112(); fit=b.json.load(open('PC-3819/work/baseline/baseline_summary.json'))['fits']['2112_all_flatLCDM_freeOm']; om=fit['om']; beta=fit['beta']; gam=fit['gamma'];
for name,q in [('full',D),('low',[r for r in D if r['subset']=='low']),('high',[r for r in D if r['subset']=='high'])]:
 x=np.array([r['RFe'] for r in q]); y=[]
 for r in q:
  ll=b.log_lum_from_flux(r['z'],r['logF'],om,0,70); y.append(np.log10(r['tau'])-(beta+gam*(ll-44)))
 y=np.array(y); z=linregress(x,y); sp=spearmanr(x,y)
 print(name,len(q),'intercept',z.intercept,'slope',z.slope,'se',z.stderr,'rho',sp.statistic,'p',sp.pvalue,'mean',y.mean(),'std',y.std())
