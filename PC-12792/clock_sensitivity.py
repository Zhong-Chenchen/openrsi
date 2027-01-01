#!/usr/bin/env python3
"""Clock-identifiability controls for the full all-event likelihood."""
from __future__ import annotations
import json, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
import joint_likelihood as jl
ROOT=Path(__file__).resolve().parent
def fit_fixed(delta,pulse=False):
    m=jl.JointLikelihood('all'); b=m.bounds(pulse); n=12 if pulse else 9
    x=np.array([math.log(8),math.log(3),15,2.3,delta['imb'],delta['kamiokande'],delta['baksan'],0,0]+([math.log(.15/.85),11,math.log(1.5)] if pulse else []),float)
    fixed={4,5,6,10,11} if pulse else {4,5,6}; free=[i for i in range(n) if i not in fixed]; bb=[b[i] for i in free]
    def obj(y):
        z=x.copy(); z[free]=y; return -m.loglike(z,pulse)
    y=np.clip(x[free],[a for a,b in bb],[b for a,b in bb])
    r=minimize(obj,y,method='Nelder-Mead',options={'maxiter':1800,'xatol':2e-4,'fatol':2e-4})
    rb=minimize(obj,np.clip(r.x,[a for a,b in bb],[b for a,b in bb]),method='L-BFGS-B',bounds=bb,options={'maxiter':1200,'ftol':1e-10})
    # Include a second bounded fit starting from the undeformed spectrum.
    direct = minimize(obj, y, method="L-BFGS-B", bounds=bb,
                      options={"maxiter":1600, "ftol":1e-12, "gtol":1e-7, "maxls":80})
    z=x.copy()
    z[free] = min((rb,direct), key=lambda result:result.fun).x
    ll,parts=m.loglike(z,pulse,return_parts=True)
    return {'loglike':ll,'raw':z.tolist(),'parameters':m.unpack(z,pulse),'parts':parts}
def main():
    t=time.time(); out={}
    for name,d in [('all_zero',{'imb':0.,'kamiokande':0.,'baksan':0.}),('baksan_start',{'imb':0.,'kamiokande':0.,'baksan':5.247})]:
        c=fit_fixed(d,False); p=fit_fixed(d,True); ts=2*(p['loglike']-c['loglike']); out[name]={'cooling':c,'pulse':p,'delta_TS':ts,'delta_AIC_fixed_template':2-ts}
    out['runtime_s']=time.time()-t; (ROOT/'results'/'clock_sensitivity.json').write_text(json.dumps(out,indent=2,sort_keys=True))
    for k,v in out.items():
        if isinstance(v,dict) and 'cooling' in v: print(k,'cool',v['cooling']['loglike'],'pulse',v['pulse']['loglike'],'dTS',v['delta_TS'],'fixed_template_dAIC',v['delta_AIC_fixed_template'])
if __name__=='__main__': main()
