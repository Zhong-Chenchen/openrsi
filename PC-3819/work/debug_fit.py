import sys, numpy as np
sys.path.insert(0,'PC-3819')
import baseline_repro as b
D=b.read_2512(); q=[r for r in D if np.isfinite(r['logFHbeta'])]
# reproduce objective manually
for om,beta,gamma,sig in [(0.998,1.275,.475,.152),(.998,1.263,.465,.179),(.3,1.275,.475,.152)]:
  y=np.log10(np.array([r['tau'] for r in q])); ll=np.array([b.log_lum_from_flux(r['z'],r['logFHbeta'],om,0,70) for r in q]); x=ll-42; mu=beta+gamma*x
  st=np.sqrt((np.where(mu>y,[r['tau_hi'] for r in q],[r['tau_lo'] for r in q])/(np.array([r['tau'] for r in q])*np.log(10)))**2 +(gamma*np.array([r['sig_logFHbeta'] for r in q]))**2+sig**2)
  n2=np.sum(((y-mu)/st)**2+np.log(2*np.pi*st*st)); print(om,beta,gamma,sig,n2)
