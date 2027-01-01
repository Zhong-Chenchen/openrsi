import sys,numpy as np
sys.path.insert(0,'PC-3819');import baseline_repro as b
D=b.read_2512();q=D; y=np.log10([r['tau'] for r in q]);ll=np.array([b.log_lum_from_flux(r['z'],r['logF5100'],.998,0,70) for r in q]);mu=1.383+.453*(ll-44);s=np.array([r['sig_logF5100'] for r in q]);
for t in [0,.05,.1,.15]:
 st=np.sqrt(t*t+(.453*s)**2+.165**2); print(t,np.sum(((y-mu)/st)**2+np.log(2*np.pi*st*st)))
