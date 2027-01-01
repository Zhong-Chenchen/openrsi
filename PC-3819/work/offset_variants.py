import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
from scipy.stats import spearmanr,linregress
D=b.read_2112()
for label,om,beta,gam in [('table',.998,1.361,.422),('mle',.999999,1.36069,.42048),('fixed03',.3,1.32456,.40201)]:
 print(label)
 for name,q in [('full',D),('low',[r for r in D if r['subset']=='low']),('high',[r for r in D if r['subset']=='high'])]:
  x=np.array([r['RFe'] for r in q]); y=np.array([np.log10(r['tau'])-(beta+gam*(b.log_lum_from_flux(r['z'],r['logF'],om,0,70)-44)) for r in q]); z=linregress(x,y);sp=spearmanr(x,y); print(name,z.slope,z.stderr,sp.statistic,sp.pvalue)
