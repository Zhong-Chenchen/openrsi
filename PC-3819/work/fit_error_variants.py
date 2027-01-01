import sys,numpy as np,math
sys.path.insert(0,'PC-3819'); import baseline_repro as b
from scipy.optimize import minimize
D=b.read_2512(); q=[r for r in D if np.isfinite(r['logFHbeta'])]
z=np.array([r['z'] for r in q]); lf=np.array([r['logFHbeta'] for r in q]); sf=np.array([r['sig_logFHbeta'] for r in q]); t=np.array([r['tau'] for r in q]); lo=np.array([r['tau_lo'] for r in q]); hi=np.array([r['tau_hi'] for r in q]); y=np.log10(t)
for mode in ['sym_lin','barlow','direction_lin','direction_exact','sym_exact']:
 def obj(v):
  om,beta,gam,sig=v; ll=np.array([b.log_lum_from_flux(zz,ff,om,0,70) for zz,ff in zip(z,lf)]); mu=beta+gam*(ll-42)
  if mode=='sym_lin': sl=(lo+hi)/2/(t*np.log(10))
  elif mode=='barlow': sl=.5*(2*lo*hi/(lo+hi)+np.sqrt(lo*hi))/(t*np.log(10))
  elif mode=='direction_lin': sl=np.where(mu>y,hi,lo)/(t*np.log(10))
  elif mode=='direction_exact': sl=np.where(mu>y,np.log10((t+hi)/t),np.log10(t/(t-lo)))
  else: sl=.5*(np.log10((t+hi)/t)+np.log10(t/(t-lo)))
  st=np.sqrt(sl**2+(gam*sf)**2+sig**2); return .5*np.sum(((y-mu)/st)**2+np.log(2*np.pi*st*st))
 r=minimize(obj,[.9,1.3,.47,.17],method='Nelder-Mead',options={'maxiter':20000,'xatol':1e-11,'fatol':1e-11}); r2=minimize(obj,r.x,method='L-BFGS-B',bounds=[(.02,.999999),(1e-6,10),(1e-6,5),(1e-6,5)])
 print(mode,r2.x,2*obj(r2.x),r2.success)
