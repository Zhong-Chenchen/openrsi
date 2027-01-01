import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])]; y=np.log10([r['tau'] for r in q]);ll=np.array([b.log_lum_from_flux(r['z'],r['logFHbeta'],.998,0,70) for r in q]);mu=1.275+.475*(ll-42);s=np.array([r['sig_logFHbeta'] for r in q]);
for t in [0,.02,.05,.1]:
 st=np.sqrt(t*t+(.475*s)**2+.152**2); print(t,np.sum(((y-mu)/st)**2+np.log(2*np.pi*st*st)))
