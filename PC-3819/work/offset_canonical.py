import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
from scipy.stats import spearmanr,linregress
D=b.read_2112(); beta=1.527; gam=.533; om=.998
for name,q in [('full',D),('low',[r for r in D if r['subset']=='low']),('high',[r for r in D if r['subset']=='high'])]:
 x=np.array([r['RFe'] for r in q]); y=np.array([np.log10(r['tau'])-(beta+gam*(b.log_lum_from_flux(r['z'],r['logF'],om,0,70)-44)) for r in q]);z=linregress(x,y);sp=spearmanr(x,y);print(name,'intercept',z.intercept,'slope',z.slope,'se',z.stderr,'rho',sp.statistic,'p',sp.pvalue)
