import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=[r for r in D if np.isfinite(r['logFHbeta'])]
y=np.log10([r['tau'] for r in q]);ll=np.array([b.log_lum_from_flux(r['z'],r['logFHbeta'],.998,0,70) for r in q]);mu=1.275+.475*(ll-42);t=np.array([r['tau'] for r in q]);s=np.array([r['sig_logFHbeta'] for r in q]);
for mode in ['avg','barlow','exact']:
 lo=np.array([r['tau_lo'] for r in q]);hi=np.array([r['tau_hi'] for r in q]);
 if mode=='avg': stlag=.5*(lo+hi)/(t*np.log(10))
 elif mode=='barlow': stlag=.5*(2*lo*hi/(lo+hi)+np.sqrt(lo*hi))/(t*np.log(10))
 else: stlag=np.where(mu>y,np.log10((t+hi)/t),np.log10(t/(t-lo)))
 st=np.sqrt(stlag**2+(.475*s)**2+.152**2);print(mode,np.sum(((y-mu)/st)**2+np.log(2*np.pi*st*st)),np.mean(stlag),np.max(stlag))
