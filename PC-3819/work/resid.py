import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])];y=np.log10([r['tau'] for r in q]);ll=np.array([b.log_lum_from_flux(r['z'],r['logFHbeta'],.998,0,70) for r in q]);mu=1.275+.475*(ll-42);r=y-mu;print('rms',np.std(r),np.mean(r),'chi raw',np.sum(r*r));print(sorted(r)[:4],sorted(r)[-4:])
