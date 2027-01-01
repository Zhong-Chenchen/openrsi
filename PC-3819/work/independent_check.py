#!/usr/bin/env python3
"""Independent quadrature and objective replay for the PC-3819 fits."""
import csv,json,math,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import baseline_repro as br
with open(ROOT/'work/baseline/table_2112_118.csv',newline='') as f: a=list(csv.DictReader(f))
with open(ROOT/'work/baseline/table_2512_113.csv',newline='') as f: b=list(csv.DictReader(f))
with open(ROOT/'work/incremental_summary.json') as f: s=json.load(f)
# Independent 96-node Gauss-Legendre luminosity distance (different quadrature from scipy.quad).
x,w=np.polynomial.legendre.leggauss(96)
def dl_gl(z,om):
    zz=(x+1)*z/2
    integ=z/2*np.sum(w/np.sqrt(om*(1+zz)**3+1-om))
    return (1+z)*br.C_KMS/70*integ*br.MPC_CM
def relerr(z,om): return abs(dl_gl(z,om)-br.dl_mpc(z,om)*br.MPC_CM)/(br.dl_mpc(z,om)*br.MPC_CM)
errs=[relerr(z,om) for z in (0.00308,0.02,0.1,0.3,0.6,0.8429) for om in (0.0,0.3,2/3,1.0)]
print('quadrature_max_relative_error',max(errs))
# Independent direct common symmetric NLL at the stored fitted parameters.
def rows_old():
    return [dict(z=float(r['z']),logf=float(r['logF']),sf=float(r['sig_logF']),tau=float(r['tau']),se=float(r['tau_sym'])) for r in a]
def rows_new():
    return [dict(z=float(r['z']),logf=float(r['logF5100']),sf=float(r['sig_logF5100']),tau=float(r['tau']),se=.5*(float(r['tau_lo'])+float(r['tau_hi']))) for r in b]
def direct(rows,fit):
    om=fit['om']; gam=fit['gamma']; sig=fit['sigma']; beta=fit['beta']; n=0
    for r in rows:
        ll=math.log10(4*math.pi)+2*math.log10(dl_gl(r['z'],om))+r['logf']-44
        y=math.log10(r['tau']); sl=r['se']/(r['tau']*math.log(10)); var=sig**2+(gam*r['sf'])**2+sl**2
        n += (y-beta-gam*ll)**2/var+math.log(2*math.pi*var)
    return .5*n
for key,rows in [('fit_old_full',rows_old()),('fit_new_full',rows_new())]:
    v=direct(rows,s[key]); print(key,'direct_nll',v,'stored_nll',s[key]['nll'],'absdiff',abs(v-s[key]['nll']))
# decomposition arithmetic and identity checks
d=s['paired_substitution']; print('decomp_total',d['total_change'],'sum_means',sum(v['mean'] for v in d['average'].values()),'identity_error',d['total_change']-sum(v['mean'] for v in d['average'].values()))
print('bootstrap_success',s['bootstrap']['successful'],'seed',s['bootstrap']['seed'])
