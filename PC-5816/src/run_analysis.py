#!/usr/bin/env python3
"""PC-5816 baseline fits and paired, lag-independent sigma* residual tests.

The historical fixed-source slope bootstrap from revision 0a665ca is retained in
results/history_analysis_0a665ca.json.  The current slope analysis separates:
(1) source-only identity bootstrap, (2) paired source plus shared measurement
and calibration draws, and (3) a fixed-source measurement pressure test.
"""
from __future__ import annotations
import csv, json, math, pathlib
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from scipy.integrate import quad
from scipy.optimize import minimize

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED = 5816
C_KMS = 299792.458
MPC_CM = 3.0856775814913673e24
LOG_EDD = math.log10(1.26e38)
LOG_BOL_CORR = math.log10(9.26)
MASS_ALPHA = 8.53
MASS_BETA = 4.53
MASS_SCATTER = 0.34
N_BASE_BOOT = 400
N_SLOPE_BOOT = 2000


def luminosity_distance(z, H0=70.0, Om=0.30):
    e = lambda zz: 1.0 / math.sqrt(Om*(1+zz)**3 + 1-Om)
    return C_KMS/H0*(1+z)*quad(e, 0, float(z), epsabs=1e-10, epsrel=1e-10)[0]


def log_lum(df, flux_col, H0=70.0, Om=0.30):
    dl = np.array([luminosity_distance(z, H0, Om) for z in df.z])
    return df[flux_col].to_numpy(float) + np.log10(4*np.pi) + 2*np.log10(dl*MPC_CM)


def lag_log_errors(df, col, up_col, dn_col):
    t = df[col].to_numpy(float)
    return (df[up_col].to_numpy(float)/(t*np.log(10.0)),
            df[dn_col].to_numpy(float)/(t*np.log(10.0)))


def lag_log_error_mean(df, col, up_col, dn_col):
    up, dn = lag_log_errors(df, col, up_col, dn_col)
    return 0.5*(up+dn)


def fit_rl(x, y, sx, sy_up, sy_dn, seed=(1.5, 0.6, 0.25)):
    x, y, sx = map(np.asarray, (x, y, sx))
    sy_up, sy_dn = map(np.asarray, (sy_up, sy_dn))
    def nll(p):
        b, g, s = p
        pred = b + g*x
        sy = np.where(pred > y, sy_up, sy_dn)
        var = s*s + sy*sy + (g*sx)**2
        r = y-pred
        return 0.5*np.sum(r*r/var + np.log(2*np.pi*var))
    best = minimize(nll, seed, method='Nelder-Mead',
                    options={'maxiter': 20000, 'xatol': 1e-11, 'fatol': 1e-11})
    if not best.success:
        best = minimize(nll, best.x, method='L-BFGS-B', bounds=[(-5,10),(0,5),(1e-8,5)])
    return {'beta': float(best.x[0]), 'gamma': float(best.x[1]), 'sigma_int': float(best.x[2]),
            'nll': float(best.fun), 'success': bool(best.success)}


def baseline_bootstrap(x, y, sx, sy_up, sy_dn, nboot=N_BASE_BOOT, seed=5816):
    rng = np.random.default_rng(seed)
    x, y, sx = map(np.asarray, (x, y, sx)); sy_up=np.asarray(sy_up); sy_dn=np.asarray(sy_dn)
    vals=[]
    for _ in range(nboot):
        ii = rng.integers(0,len(x),len(x))
        branch = rng.random(len(ii)) < 0.5
        xd = x[ii] + rng.normal(0, sx[ii])
        yd = y[ii] + rng.normal(0, np.where(branch,sy_up[ii],sy_dn[ii]))
        vals.append(fit_rl(xd,yd,sx[ii],sy_up[ii],sy_dn[ii]))
    a=np.array([[v['beta'],v['gamma'],v['sigma_int']] for v in vals])
    return {k:{'median':float(np.nanmedian(a[:,j])), 'lo':float(np.nanpercentile(a[:,j],16)),
               'hi':float(np.nanpercentile(a[:,j],84))} for j,k in enumerate(['beta','gamma','sigma_int'])}


def fwl_slope(delta, lam, control):
    """Frisch-Waugh-Lovell slope with intercept and one control."""
    delta=np.asarray(delta,float); lam=np.asarray(lam,float); control=np.asarray(control,float)
    Q=np.column_stack([np.ones(len(control)),control])
    r_delta=delta-Q@np.linalg.lstsq(Q,delta,rcond=None)[0]
    r_lam=lam-Q@np.linalg.lstsq(Q,lam,rcond=None)[0]
    den=float(r_lam@r_lam)
    if den <= 0: return float('nan')
    return float((r_lam@r_delta)/den)


def fwl_details(delta, lam, control, names):
    delta=np.asarray(delta,float); lam=np.asarray(lam,float); control=np.asarray(control,float)
    Q=np.column_stack([np.ones(len(control)),control])
    r_delta=delta-Q@np.linalg.lstsq(Q,delta,rcond=None)[0]
    r_lam=lam-Q@np.linalg.lstsq(Q,lam,rcond=None)[0]
    num_terms=r_lam*r_delta; den_terms=r_lam*r_lam
    den=float(np.sum(den_terms)); slope=float(np.sum(num_terms)/den)
    rows=[]
    for n,nt,dt in zip(names,num_terms,den_terms):
        rows.append({'name':str(n),'numerator_term':float(nt),'denominator_term':float(dt),
                     'influence':float((nt-slope*dt)/den)})
    return {'slope':slope,'identity_check_vs_lstsq':float(slope-fwl_slope(delta,lam,control)),
            'rows':rows}


def make_measurement_draws(d, rng, sigma_alt=None, include_calibration=True):
    """Draw one measurement vector per original identity, then index it.

    This is the pairing invariant: repeated identities in a source bootstrap
    reuse exactly the same drawn Lalpha, L5100, lags, sigma and calibration.
    """
    n=len(d)
    lha=log_lum(d,'logF_Ha')
    l5100=log_lum(d,'logF_5100')
    ya=np.log10(d.tau_Ha.to_numpy(float)); yb=np.log10(d.tau_Hb.to_numpy(float))
    sya_up,sya_dn=lag_log_errors(d,'tau_Ha','tau_Ha_up','tau_Ha_dn')
    syb_up,syb_dn=lag_log_errors(d,'tau_Hb','tau_Hb_up','tau_Hb_dn')
    branch_a=rng.random(n)<0.5; branch_b=rng.random(n)<0.5
    yha=ya+rng.normal(0,np.where(branch_a,sya_up,sya_dn))
    yhb=yb+rng.normal(0,np.where(branch_b,syb_up,syb_dn))
    lha=lha+rng.normal(0,d.elogF_Ha.to_numpy(float))
    l5100=l5100+rng.normal(0,d.elogF_5100.to_numpy(float))
    sigma=(d.sigma_km_s.to_numpy(float) if sigma_alt is None else np.asarray(sigma_alt,float))
    sigma=sigma+rng.normal(0,d.sigma_err_km_s.to_numpy(float))
    sigma=np.maximum(sigma,1.0)
    cal=rng.normal(0,MASS_SCATTER,n) if include_calibration else np.zeros(n)
    return {'lha':lha,'l5100':l5100,'yha':yha,'yhb':yhb,'sigma':sigma,'cal':cal,
            'branch_upper':{'Ha':int(branch_a.sum()),'Hb':int(branch_b.sum())}}

def central_measurements(d, sigma_alt=None):
    """Central observed vector used by the pure identity bootstrap and LOO."""
    sigma=d.sigma_km_s.to_numpy(float) if sigma_alt is None else np.asarray(sigma_alt,float)
    return {'lha':log_lum(d,'logF_Ha'),'l5100':log_lum(d,'logF_5100'),
            'yha':np.log10(d.tau_Ha.to_numpy(float)),'yhb':np.log10(d.tau_Hb.to_numpy(float)),
            'sigma':sigma,'cal':np.zeros(len(d)),
            'branch_upper':{'Ha':0,'Hb':0}}


def lambda_from_draw(draw, alpha=MASS_ALPHA, beta=MASS_BETA):
    logm=alpha+beta*np.log10(draw['sigma']/200.0)+draw['cal']
    return LOG_BOL_CORR+draw['l5100']-LOG_EDD-logm


def relation_delta(draw, fit, line, lum):
    y=draw['yha'] if line=='Ha' else draw['yhb']
    x=draw['lha'] if lum=='Ha' else draw['l5100']
    return y-fit['beta']-fit['gamma']*(x-44.0), x-44.0


def summarize_boot(values, extra=None):
    arr=np.asarray(values,float); arr=arr[np.isfinite(arr)]
    out={'n_success':int(len(arr)),'n_failed':int(len(values)-len(arr))}
    if len(arr):
        q=np.percentile(arr,[16,50,84]); out.update({'lo':float(q[0]),'median':float(q[1]),'hi':float(q[2])})
    if extra: out.update(extra)
    return out


def slope_bootstraps(d, fit, line, lum, nboot=N_SLOPE_BOOT, seed=5816, sigma_alt=None):
    """Return source-only, paired, and fixed-source pressure distributions."""
    n=len(d); names=d.name.to_numpy()
    base_draw=central_measurements(d,sigma_alt=sigma_alt)
    base_lam=lambda_from_draw(base_draw)
    base_delta,base_control=relation_delta(base_draw,fit,line,lum)
    source_vals=[]; paired_vals=[]; fixed_vals=[]
    # Source-only identity bootstrap: no measurement perturbation at all.
    rng_source=np.random.default_rng(seed+1)
    for _ in range(nboot):
        ii=rng_source.integers(0,n,n)
        source_vals.append(fwl_slope(base_delta[ii],base_lam[ii],base_control[ii]))
    # Paired source+measurement bootstrap: draw each original identity once.
    rng_pair=np.random.default_rng(seed+2)
    for _ in range(nboot):
        draw=make_measurement_draws(d,rng_pair,sigma_alt=sigma_alt)
        lam=lambda_from_draw(draw)
        delta,control=relation_delta(draw,fit,line,lum)
        ii=rng_pair.integers(0,n,n)
        paired_vals.append(fwl_slope(delta[ii],lam[ii],control[ii]))
    # Fixed-source pressure test: no identity resampling, shared perturbations.
    rng_pressure=np.random.default_rng(seed+3)
    for _ in range(nboot):
        draw=make_measurement_draws(d,rng_pressure,sigma_alt=sigma_alt)
        lam=lambda_from_draw(draw); delta,control=relation_delta(draw,fit,line,lum)
        fixed_vals.append(fwl_slope(delta,lam,control))
    return {
      'source_only_identity_bootstrap':summarize_boot(source_vals,{'n_requested':nboot,'seed':seed+1}),
      'paired_source_measurement_bootstrap':summarize_boot(paired_vals,{'n_requested':nboot,'seed':seed+2,
          'pairing':'one measurement vector per original object, then identity resampling'}),
      'fixed_source_measurement_pressure':summarize_boot(fixed_vals,{'n_requested':nboot,'seed':seed+3,
          'pairing':'all matched identities retained; one shared draw per object per repetition'}),
      'historical_fixed_independent_noise':'see results/history_analysis_0a665ca.json (revision 0a665ca)',
    }


def leave_one_out(d, fit, line, lum):
    draw=central_measurements(d)
    lam=lambda_from_draw(draw); delta,control=relation_delta(draw,fit,line,lum)
    full=fwl_slope(delta,lam,control); rows=[]
    for i,name in enumerate(d.name):
        keep=np.arange(len(d))!=i
        rows.append({'name':str(name),'slope':fwl_slope(delta[keep],lam[keep],control[keep]),
                     'delta_from_full':float(fwl_slope(delta[keep],lam[keep],control[keep])-full)})
    rows.sort(key=lambda x:abs(x['delta_from_full']),reverse=True)
    return {'full_slope':float(full),'min':float(min(r['slope'] for r in rows)),
            'max':float(max(r['slope'] for r in rows)),'median':float(np.median([r['slope'] for r in rows])),
            'rows':rows,'dominant_sources':rows[:3]}


def main():
    df=pd.read_csv(ROOT/'data/agn_table.csv',lineterminator='\n')
    sigma=pd.read_csv(ROOT/'data/sigma_proxy.csv', skipinitialspace=True,lineterminator='\n')
    m=df.merge(sigma,on='name',how='inner',validate='one_to_one')
    audit=df[['name','z']].copy(); audit['sigma_available']=audit.name.isin(set(sigma.name))
    audit.to_csv(ROOT/'results/match_audit.csv',index=False,lineterminator='\n')
    fits={}; boots={}; slopes={}; loo={}; fwl={}
    x_lha=log_lum(df,'logF_Ha')-44.0; x_l5100=log_lum(df,'logF_5100')-44.0
    combinations=[('Ha','Ha',x_lha,'logF_Ha','elogF_Ha'),('Ha','5100',x_l5100,'logF_5100','elogF_5100'),
                  ('Hb','Ha',x_lha,'logF_Ha','elogF_Ha'),('Hb','5100',x_l5100,'logF_5100','elogF_5100')]
    for line,lum,x,fc,efc in combinations:
        y=np.log10(df['tau_'+line].to_numpy(float)); su,sd=lag_log_errors(df,'tau_'+line,'tau_'+line+'_up','tau_'+line+'_dn')
        res=fit_rl(x,y,df[efc].to_numpy(float),su,sd); key=f'{line}_{lum}'
        fits[key]=res; boots[key]=baseline_bootstrap(x,y,df[efc].to_numpy(float),su,sd,seed=SEED+100+len(fits))
    # Independent sigma proxy: all slopes use the same identity intersection.
    for line,lum,x,fc,efc in combinations:
        key=f'{line}_{lum}'; x_lum=log_lum(m,fc); y=np.log10(m['tau_'+line].to_numpy(float))
        delta=y-fits[key]['beta']-fits[key]['gamma']*(x_lum-44.0)
        lam=LOG_BOL_CORR+log_lum(m,'logF_5100')-LOG_EDD-MASS_ALPHA-MASS_BETA*np.log10(m.sigma_km_s.to_numpy(float)/200.)
        fwl[key]=fwl_details(delta,lam,x_lum-44.0,m.name.to_numpy())
        rho,p=spearmanr(delta,lam)
        slopes[key]={'point_estimate':float(fwl[key]['slope']),
          'spearman_no_control':{'rho':float(rho),'p_two_sided':float(p)},
          'n':len(m),'mass_calibration':{'alpha':MASS_ALPHA,'beta':MASS_BETA,'intrinsic_scatter':MASS_SCATTER},
          'bootstrap':slope_bootstraps(m,fits[key],line,lum,seed=SEED+200+len(slopes)),
          'leave_one_out':leave_one_out(m,fits[key],line,lum),
          'fwl_exact_identity':'slope = Cov(resid(lambda|1,x), resid(delta|1,x))/Var(resid(lambda|1,x))',
          'lambda_sigma_range':[float(np.min(lam)),float(np.max(lam))]}
    spat={'SBS1116+583A':74,'Arp151':113,'Mrk1310':74,'NGC5548':154,'PG1426+015':171,'Zw229-015':70,'PG2130+099':111,'NGC6814':92}
    sens={}
    for a,b in [(8.53,4.53),(8.32,5.64)]:
        mm=m.copy(); mm['sigma_alt']=mm.apply(lambda r:spat.get(r['name'],r['sigma_km_s']),axis=1)
        vals=[]
        for line,lum,x,fc,efc in combinations:
            xl=log_lum(mm,fc); yy=np.log10(mm['tau_'+line]); dd=yy-fits[f'{line}_{lum}']['beta']-fits[f'{line}_{lum}']['gamma']*(xl-44)
            ll=LOG_BOL_CORR+log_lum(mm,'logF_5100')-LOG_EDD-a-b*np.log10(mm.sigma_alt.to_numpy(float)/200.)
            vals.append(fwl_slope(dd,ll,xl-44))
        sens[f'cal_{a}_{b}']=vals
    result={'seed':SEED,'n_all':len(df),'n_sigma_intersection':len(m),'bootstrap_repetitions':N_SLOPE_BOOT,
      'cosmology_baseline':{'H0':70.0,'Om':0.30},'fits':fits,'baseline_fit_bootstrap':boots,
      'independent_sigma_slopes':slopes,'fwl_details':fwl,'sensitivity_point_slopes':sens,
      'published_original_correlations':{'Ha_Ha':{'rho':-0.10,'p':.55},'Ha_5100':{'rho':-.18,'p':.26},'Hb_Ha':{'rho':-.28,'p':.073},'Hb_5100':{'rho':-.39,'p':.011}},
      'notes':['Current slopes distinguish source-only identity bootstrap, paired source+measurement bootstrap, and fixed-source pressure test. The old fixed-source independent-noise experiment is preserved in history_analysis_0a665ca.json.',
       'FWL is used for every controlled slope. No-control Spearman is reported separately and is not used as a p-value for the controlled slope.',
       'Lag errors use the upper/lower sign branch in the radius-luminosity likelihood; paired draws use one branch draw per object and line per repetition.',
       'The sigma calibration and audited name match are fixed before resampling; no missing sigma is imputed.']}
    (ROOT/'results/analysis.json').write_text(json.dumps(result,indent=2,sort_keys=True))
    rows=[]
    for k,v in fits.items(): rows.append({'relation':k,**v,**{f'{q}_{z}':vv for q,d0 in boots[k].items() for z,vv in d0.items()}})
    pd.DataFrame(rows).to_csv(ROOT/'results/baseline_fits.csv',index=False,lineterminator='\n')
    rows2=[]
    for k,v in slopes.items():
        p=v['bootstrap']['paired_source_measurement_bootstrap']; s=v['bootstrap']['source_only_identity_bootstrap']; q=v['bootstrap']['fixed_source_measurement_pressure']
        rows2.append({'relation':k,'point':v['point_estimate'],'spearman_rho':v['spearman_no_control']['rho'],'spearman_p':v['spearman_no_control']['p_two_sided'],
          'source_lo':s.get('lo'),'source_med':s.get('median'),'source_hi':s.get('hi'),'paired_lo':p.get('lo'),'paired_med':p.get('median'),'paired_hi':p.get('hi'),
          'pressure_lo':q.get('lo'),'pressure_med':q.get('median'),'pressure_hi':q.get('hi')})
    pd.DataFrame(rows2).to_csv(ROOT/'results/summary_table.csv',index=False,lineterminator='\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
