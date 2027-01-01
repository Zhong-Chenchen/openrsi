#!/usr/bin/env python3
"""Reproduce flat-LCDM R-L fits from the two opened TeX source packages.

The script deliberately computes luminosities from the tabulated fluxes at each
cosmology; the reference log-L columns in the later paper are retained only as
an audit field.  It writes machine-readable rows and profile fits under work/.
"""
from __future__ import annotations
import json, math, re, sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize, differential_evolution

ROOT = Path(__file__).resolve().parents[1]
SRC2112 = ROOT / "source_2112" / "main.tex"
SRC2512 = ROOT / "source_2512" / "apssamp.tex"
OUT = ROOT / "work"
LN10 = math.log(10.0)
C_KMS = 299792.458
MPC_CM = 3.0856775814913673e24

def first_num(s: str):
    m = re.search(r"[-+]?\d+(?:\.\d+)?", s.replace('\\', ' '))
    return float(m.group(0)) if m else None

def parse_unc(s: str):
    """Return central, low, high, symmetric decimal errors from TeX cell."""
    # Remove math delimiters but retain signs and braces.
    t = s.replace('$','').replace('\\pm',' pm ').replace('\\,',' ')
    nums = [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?", t)]
    if not nums:
        return None, None, None, None
    c = nums[0]
    # Parenthesised symmetric error is the convention of 2112.00052.
    pm = re.search(r"pm\s*([0-9]+(?:\.[0-9]+)?)", t)
    sym = float(pm.group(1)) if pm else None
    low = high = sym
    mlo = re.search(r"_\s*\{?[-+]?([0-9]+(?:\.[0-9]+)?)", t)
    mhi = re.search(r"\^\s*\{?\+?([0-9]+(?:\.[0-9]+)?)", t)
    if mlo: low = float(mlo.group(1))
    if mhi: high = float(mhi.group(1))
    return c, low, high, sym

def parse_2112(path=SRC2112):
    rows=[]
    for lineno,line in enumerate(path.read_text().splitlines(),1):
        if '&' not in line or not line.strip().endswith(r'\\'):
            continue
        p=[x.strip() for x in line.split('&')]
        if len(p)!=8 or not re.match(r'^[A-Za-z0-9]',p[0]):
            continue
        z=first_num(p[3])
        if z is None or z<=0 or z>2: continue
        name=re.sub(r'\\[~*]', '', p[0]).replace('~','').replace(' ','')
        lf,lflo,lfhi,lfsym=parse_unc(p[4])
        tau,tlo,thi,tsym=parse_unc(p[5])
        rf,rflo,rfhi,rfsym=parse_unc(p[6])
        if lf is None or tau is None: continue
        rows.append(dict(source='2112.00052', line=lineno, name=name, raw_name=p[0], z=z,
                         logf=lf, logf_err=(lfsym or 0.0), tau=tau, tau_low=tlo,
                         tau_high=thi, tau_sym=(tsym or (tlo+thi)/2 if tlo and thi else None),
                         rfe=rf, rfe_err=(rfsym or 0.0), ref=p[7]))
    return rows

def parse_2512(path=SRC2512):
    rows=[]
    for lineno,line in enumerate(path.read_text().splitlines(),1):
        if not (330<=lineno<=485) or '&' not in line or not line.strip().endswith(r'\\'):
            continue
        p=[x.strip() for x in line.split('&')]
        if len(p)!=9 or not re.match(r'^[A-Za-z0-9]',p[0]) or p[0] in ('Object','(1)'):
            continue
        z=first_num(p[1])
        if z is None or z<=0 or z>2: continue
        def missing(s): return ('cdots' in s or 'cdot' in s or '--' in s or s.strip() in ('','-'))
        name=p[0].replace('\_','_')
        vals=[]
        for j in (2,4,6):
            if missing(p[j]): vals.append((None,None))
            else:
                c,lo,hi,sym=parse_unc(p[j]); vals.append((c, float(sym if sym is not None else (lo or 0.0))))
        tau,tlo,thi,tsym=parse_unc(p[8])
        if vals[0][0] is None or tau is None: continue
        rows.append(dict(source='2512.13345', line=lineno, name=name, z=z,
                         logf5100=vals[0][0], logf5100_err=vals[0][1],
                         logfHb=(vals[1][0] if vals[1][0] is not None else None), logfHb_err=vals[1][1],
                         logfO3=(vals[2][0] if vals[2][0] is not None else None), logfO3_err=vals[2][1],
                         tau=tau, tau_low=tlo, tau_high=thi, tau_sym=tsym,
                         logL5100_ref=first_num(p[3]) if not missing(p[3]) else None,
                         logLHb_ref=first_num(p[5]) if not missing(p[5]) else None,
                         logLO3_ref=first_num(p[7]) if not missing(p[7]) else None))
    return rows

def E_lcdm(z, om):
    return math.sqrt(max(1e-15, om*(1+z)**3 + (1-om)))

def dl_cm(z, om, h0=70.0, w=None):
    if w is None:
        val=quad(lambda zz: 1.0/E_lcdm(zz,om),0.0,z,epsabs=1e-10,epsrel=1e-10,limit=100)[0]
    else:
        val=quad(lambda zz: 1.0/math.sqrt(max(1e-15,om*(1+zz)**3+(1-om)*(1+zz)**(3*(1+w)))),0.0,z,epsabs=1e-10,epsrel=1e-10,limit=100)[0]
    return (C_KMS/h0)*(1+z)*val*1e6*3.0856775814913673e13

def logL_from_flux(logf,z,om,norm=44.0,h0=70.0,w=None):
    return logf + math.log10(4*math.pi) + 2*math.log10(dl_cm(z,om,h0,w))

def make_data(rows, tracer='5100', source='2512', om=0.3):
    out=[]
    for r in rows:
        if source=='2112':
            logf=r['logf']; sf=r['logf_err']; norm=44.0; st=(r['tau_sym'] or r['tau_low'] or r['tau_high'])
            if st is None or st<=0: continue
            out.append(dict(name=r['name'], z=r['z'], logf=logf, sf=sf, tau=r['tau'],
                            slo=st, shi=st, norm=norm, rfe=r.get('rfe'), ref=r.get('ref'), line=r['line']))
        else:
            k={'5100':'logf5100','Hb':'logfHb','O3':'logfO3'}[tracer]
            ek=k+'_err'; logf=r.get(k)
            if logf is None: continue
            out.append(dict(name=r['name'], z=r['z'], logf=logf, sf=r.get(ek,0.0), tau=r['tau'],
                            slo=r['tau_low'], shi=r['tau_high'], norm=(44.0 if tracer=='5100' else 42.0),
                            ref_logL=r.get('logL'+({'5100':'5100','Hb':'Hb','O3':'O3'}[tracer])+'_ref'), line=r['line']))
    return out

def nll_theta(theta,data,kind='lcdm',fixed_om=None):
    if fixed_om is None:
        if kind=='lcdm': om,gam,sig=theta; w=None
        else: om,w,gam,sig=theta
    else:
        om=fixed_om
        if kind=='lcdm': gam,sig=theta; w=None
        else: w,gam,sig=theta
    if not (0<=om<=1 and 0<=gam<=5 and 0<sig<=5): return 1e100
    if kind!='lcdm' and not (-5<=w<=0.33): return 1e100
    x=[]; y=[]; s_l=[]; sf=[]
    for r in data:
        try: x.append(logL_from_flux(r['logf'],r['z'],om,norm=r['norm'],w=w)); y.append(math.log10(r['tau']))
        except (ValueError,OverflowError): return 1e100
        s_l.append(r['slo']/(r['tau']*LN10)); sf.append(r['sf'])
    x=np.asarray(x); y=np.asarray(y); s_l=np.asarray(s_l); sf=np.asarray(sf)
    # 2512 follows the asymmetric branch; 2112 has slo=shi. Iterate once because beta is analytic.
    s2=sig*sig + gam*gam*sf*sf + s_l*s_l
    beta=float(np.sum((y-gam*x)/s2)/np.sum(1/s2))
    if any(r['slo'] != r['shi'] for r in data):
        pred=beta+gam*x
        s_l=np.where(pred>y,np.asarray([r['shi']/(r['tau']*LN10) for r in data]),
                     np.asarray([r['slo']/(r['tau']*LN10) for r in data]))
        s2=sig*sig+gam*gam*sf*sf+s_l*s_l
        beta=float(np.sum((y-gam*x)/s2)/np.sum(1/s2))
    resid=y-beta-gam*x
    return float(0.5*np.sum(resid*resid/s2 + np.log(2*math.pi*s2)))

def fit(data,kind='lcdm',fixed_om=None,seed=None):
    if fixed_om is None:
        bounds=[(0,1),(0,5),(1e-5,5)] if kind=='lcdm' else [(0,1),(-5,0.33),(0,5),(1e-5,5)]
        x0=[0.3,0.5,0.2] if kind=='lcdm' else [0.3,-1,0.5,0.2]
    else:
        bounds=[(0,5),(1e-5,5)] if kind=='lcdm' else [(-5,0.33),(0,5),(1e-5,5)]
        x0=[0.5,0.2] if kind=='lcdm' else [-1,0.5,0.2]
    # Multi-start local optimization is reproducible and avoids a false local minimum at small scatter.
    starts=[x0]
    if fixed_om is None:
        starts += ([[0.99,0.45,0.16]] if kind=='lcdm' else [[0.99,-1,0.45,0.16]])
    best=None
    for st in starts:
        res=minimize(lambda th:nll_theta(th,data,kind,fixed_om),st,method='Nelder-Mead',options={'maxiter':5000,'xatol':1e-8,'fatol':1e-9})
        # polish inside explicit bounds
        xx=np.clip(res.x,[b[0] for b in bounds],[b[1] for b in bounds])
        rr=minimize(lambda th:nll_theta(th,data,kind,fixed_om),xx,method='L-BFGS-B',bounds=bounds,options={'maxiter':5000,'ftol':1e-13,'gtol':1e-8})
        if best is None or rr.fun<best.fun: best=rr
    # analytic beta and diagnostics
    th=best.x; om=fixed_om if fixed_om is not None else (th[0]); gam=th[1] if kind=='lcdm' and fixed_om is None else (th[0] if fixed_om is not None else th[2]); sig=th[-1]
    w=None if kind=='lcdm' else (th[1] if fixed_om is None else th[0])
    xs=np.array([logL_from_flux(r['logf'],r['z'],om,norm=r['norm'],w=w) for r in data]); ys=np.log10([r['tau'] for r in data]); sf=np.array([r['sf'] for r in data]); sl=np.array([r['slo']/(r['tau']*LN10) for r in data]); s2=sig**2+gam**2*sf**2+sl**2; beta=float(np.sum((ys-gam*xs)/s2)/np.sum(1/s2))
    return dict(success=bool(best.success), message=str(best.message), n=len(data), nll=float(best.fun), theta=th.tolist(), om=float(om), w=(None if w is None else float(w)), gamma=float(gam), sigma=float(sig), beta=beta, q0=(None if w is None else 0.5*(om+(1+3*w)*(1-om))))

def profile_om(data,grid,kind='lcdm'):
    vals=[]
    for om in grid:
        r=fit(data,kind,fixed_om=float(om)); r['om_fixed']=float(om); vals.append(r)
    nll=np.array([r['nll'] for r in vals]); mn=nll.min()
    for r,v in zip(vals,nll): r['delta2lnL']=float(2*(v-mn))
    return vals

def main():
    r2112=parse_2112(); r2512=parse_2512()
    print('parsed',len(r2112),len(r2512))
    (OUT/'parsed_2112.json').write_text(json.dumps(r2112,indent=2))
    (OUT/'parsed_2512.json').write_text(json.dumps(r2512,indent=2))
    fits={}
    for name,data in [('2112_118',make_data(r2112,source='2112')),('2512_113_5100',make_data(r2512,'5100')),('2512_100_Hb',make_data(r2512,'Hb')),('2512_100_O3',make_data(r2512,'O3'))]:
        fits[name]=fit(data); print(name,fits[name])
        if name.startswith('2512'):
            fits[name+'_profile']=profile_om(data,np.linspace(0,1,101))
    (OUT/'fits_lcdm.json').write_text(json.dumps(fits,indent=2))

if __name__=='__main__': main()
