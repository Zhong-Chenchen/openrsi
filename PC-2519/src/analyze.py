"""Analyze the saved shell budgets and direct temporal correlations, without rerunning DNS."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.integrate import simpson


def slope(k, y, lo=3, hi=10):
    use=(k>=lo)&(k<=hi)&np.isfinite(y)&(y>0)
    if np.sum(use)<4:
        return None
    return float(np.polyfit(np.log(k[use]),np.log(y[use]),1)[0])


def first_crossing(series, dt, demean=True):
    """Unbiased lagged autocorrelation, first linearly interpolated 1/e crossing.

    series is (time, channels). Channels are summed before normalization;
    subtract each channel's sample mean when demean=True. This is an Eulerian
    correlation, not a Lagrangian or demonstrated interscale transfer time.
    """
    x=np.asarray(series)
    if x.ndim==1:
        x=x[:,None]
    if demean:
        x=x-x.mean(axis=0)
    n=len(x)
    size=1 << (2*n-1).bit_length()
    # Complex velocity Fourier coefficients require a complex FFT in time.
    f=np.fft.fft(x,n=size,axis=0)
    cov=np.fft.ifft(np.sum(np.conj(f)*f,axis=1)).real[:n]/np.arange(n,0,-1)
    if cov[0]<=0:
        return None,[]
    cov/=cov[0]
    end=max(2,n//3)  # do not trust the tiny-overlap tail
    hits=np.flatnonzero(cov[1:end]<=np.exp(-1))
    if not len(hits):
        return None,cov[:end].tolist()
    i=int(hits[0]+1)
    den=cov[i-1]-cov[i]
    fraction=(cov[i-1]-np.exp(-1))/den if den else 0
    return float((i-1+fraction)*dt),cov[:end].tolist()


def analyze(path,outdir):
    z=np.load(path)
    p=json.loads(str(z['args']))
    t=z['time']; e0=z['energy']; a0=z['adv']; c0=z['cubic']; l0=z['linear']; glob=z['global_']
    e=e0.mean(axis=0); adv=a0.mean(axis=0); cub=c0.mean(axis=0); lin=l0.mean(axis=0)
    k=np.arange(len(e),dtype=float); flux=-np.cumsum(adv); flux_series=-np.cumsum(a0,axis=1)
    tau=np.divide(k*e,np.abs(flux),out=np.full_like(e,np.nan),where=(np.abs(flux)>1e-14)&(k>0))
    local=np.divide(1.,p['lam']*np.sqrt(k**3*e),out=np.full_like(e,np.nan),where=(k>0)&(e>0))
    ta=np.divide(1.,p['lam']*np.sqrt(abs(p['alpha'])/p['beta'])*k,
                 out=np.full_like(e,np.nan),where=k>0)
    geo=np.sqrt(local*ta); ik=local**2/ta
    qna=-8*p['beta']*e.sum()*e
    # Endpoint differences and independent quadrature of instantaneous budget.
    total_power=(a0+c0+l0).sum(axis=1)
    predicted=simpson(total_power,x=t)
    actual=e0[-1].sum()-e0[0].sum()
    direct=[]; fluxcorr=[]; velcorr=[]; advectioncorr=[]
    ds=float(np.median(np.diff(t)))
    probe_shell=z['probe_shell']; probe_velocity=z['probe_velocity']; probe_adv=z['probe_adv']
    for j in (3,5,7,9,11,13):
        i=(probe_shell==j)
        v=probe_velocity[:,:,i].reshape(len(t),-1)
        a=probe_adv[:,:,i].reshape(len(t),-1)
        tv,cv=first_crossing(v,ds,demean=True)
        tn,cn=first_crossing(a,ds,demean=True)
        tf,cf=first_crossing(flux_series[:,j],ds,demean=True)
        velcorr.append(cv); advectioncorr.append(cn); fluxcorr.append(cf)
        direct.append(dict(k=j,velocity_eulerian_1e=tv,advection_eulerian_1e=tn,
                           flux_fluctuation_1e=tf,probe_modes=int(i.sum()),
                           flux_effective=float(tau[j]),paper_appendix_effective=float(p['lam']*tau[j]),
                           nonlinear_local=float(local[j]),geometric=float(geo[j]),ik=float(ik[j])))
    half=len(t)//2
    rate_scale=float(np.mean(np.abs(l0).sum(axis=1)+np.abs(c0).sum(axis=1)+np.abs(a0).sum(axis=1)))
    mask=(k>=3)&(k<=10)
    signs=np.sign(flux[mask]); sign_consistent=bool(np.all(signs==signs[0]) and signs[0]!=0)
    report={'source':str(path),'params':p,'samples':len(t),'sample_interval':ds,
      'time':{'start':float(t[0]),'end':float(t[-1])},
      'energy':{'mean':float(e.sum()),'first_half':float(e0[:half].sum(axis=1).mean()),
                'second_half':float(e0[half:].sum(axis=1).mean()),
                'mean_mode_fraction':float(glob[:,5].mean()/glob[:,0].mean()),
                'slope_k3_10':slope(k,e)},
      'budget':{'adv_global_abs_max':float(np.max(np.abs(a0.sum(axis=1)))),
                'cubic_realspace_max_abs_error':float(np.max(np.abs(c0.sum(axis=1)-glob[:,1]))),
                'parseval_max_abs_error':float(np.max(np.abs(e0.sum(axis=1)-glob[:,0]))),
                'total_energy_change':float(actual),'integrated_power_simpson':float(predicted),
                'energy_balance_quadrature_error':float(actual-predicted),
                'mean_power':float(np.mean(total_power)), 'mean_abs_shell_power':rate_scale},
      'flux':{'slope_abs_k3_10':slope(k,np.abs(flux)), 'sign_consistent_k3_10':sign_consistent,
              'sign_k3_10':signs.tolist(),'tau_flux_slope_k3_10':slope(k,tau),
              'tau_geometric_slope_k3_10':slope(k,geo),'tau_ik_slope_k3_10':slope(k,ik)},
      'direct_correlation_times':direct,
      'definition_note':'Eulerian 1/e decorrelation of Fourier modes or instantaneous cumulative advective flux; not a proven cascade time.',
      're_act_2026':float((abs(p['alpha'])*p['g2']/p['g0']**2)**3/(p['beta']*p['g0']/p['lam']**2))}
    outdir.mkdir(parents=True,exist_ok=True)
    with open(outdir/(path.stem+'-summary.json'),'w') as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write('\n')
    with open(outdir/(path.stem+'-shells.csv'),'w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['k','E','T_adv','T_cubic','T_linear','Pi','tau_flux',
                                    'tau_eddy','tau_alpha','tau_geometric','tau_IK','T_cubic_QNA'])
        for j in range(1,min(30,len(k))):
            w.writerow([int(k[j]),e[j],adv[j],cub[j],lin[j],flux[j],tau[j],local[j],ta[j],geo[j],ik[j],qna[j]])
    np.savez_compressed(outdir/(path.stem+'-correlations.npz'),k=[3,5,7,9,11,13],
                        velocity=velcorr,advection=advectioncorr,flux=fluxcorr,dt=ds)
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('files',nargs='+',type=Path)
    p.add_argument('--outdir',type=Path,default=Path('results/analysis'))
    a=p.parse_args()
    for f in a.files:
        analyze(f,a.outdir)
