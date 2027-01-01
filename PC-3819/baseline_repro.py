#!/usr/bin/env python3
"""Reproduce source-table counts and fixed-H0 flat-LCDM R-L fits.

When the optional TeX extraction is available, the parser reads literal rows
from it. A clean release checkout falls back to the tracked parsed CSV tables
under submission/data, so this baseline has no parent-cache or user-directory
dependency. It uses measured fluxes and recomputes luminosities for each
cosmology; tabulated luminosities in 2512.13345 are retained only as a
cross-check.
"""
from __future__ import annotations
import csv, json, math, re
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent
SRC2112 = ROOT / "work/source_extract/2112/main.tex"
SRC2512 = ROOT / "work/source_extract/2512/apssamp.tex"
CSV2112 = ROOT / "submission/data/table_2112_118.csv"
CSV2512 = ROOT / "submission/data/table_2512_113.csv"
OUT = ROOT / "work/baseline"
OUT.mkdir(parents=True, exist_ok=True)
C_KMS = 299792.458
MPC_CM = 3.0856775814913673e24

def nums(s: str):
    return [float(x) for x in re.findall(r"[-+]?\d+(?:\.\d+)?", s)]

def first(s: str):
    m = re.search(r"[-+]?\d+(?:\.\d+)?", s)
    return float(m.group()) if m else float("nan")

def pm(s: str):
    q = nums(s)
    return (q[0], q[1]) if len(q) >= 2 else (float("nan"), float("nan"))

def tau_2112(s: str):
    q = nums(s)
    return q[0], abs(q[1]), abs(q[2]), (abs(q[3]) if len(q) >= 4 else float("nan"))

def tau_2512(s: str):
    q = nums(s)
    return q[0], abs(q[1]), abs(q[2])

def _csv_float(value):
    if value is None or str(value).strip() == "":
        return float("nan")
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")

def _read_2112_csv():
    if not CSV2112.is_file():
        raise FileNotFoundError(f"neither TeX nor tracked CSV exists for 2112: {CSV2112}")
    rows = []
    with CSV2112.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            rows.append(dict(source=row["source"], ra=row.get("ra", ""), dec=row.get("dec", ""),
                             z=_csv_float(row.get("z")), logF=_csv_float(row.get("logF")),
                             sig_logF=_csv_float(row.get("sig_logF")), tau=_csv_float(row.get("tau")),
                             tau_lo=_csv_float(row.get("tau_lo")), tau_hi=_csv_float(row.get("tau_hi")),
                             tau_sym=_csv_float(row.get("tau_sym")),
                             tau_sym_calc=_csv_float(row.get("tau_sym_calc")), RFe=_csv_float(row.get("RFe")),
                             sig_RFe=_csv_float(row.get("sig_RFe")), ref=row.get("ref", ""),
                             line=row.get("line", "tracked-csv")))
    if len(rows) != 118:
        raise RuntimeError(f"tracked 2112 CSV has {len(rows)} rows, expected 118")
    for row in rows:
        row["subset"] = "low" if row["RFe"] <= 0.655 else "high"
        row["sig_logtau"] = row["tau_sym"] / (row["tau"] * math.log(10.0))
    return rows

def _read_2512_csv():
    if not CSV2512.is_file():
        raise FileNotFoundError(f"neither TeX nor tracked CSV exists for 2512: {CSV2512}")
    rows = []
    with CSV2512.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            rows.append(dict(source=row["source"], z=_csv_float(row.get("z")),
                             logF5100=_csv_float(row.get("logF5100")), sig_logF5100=_csv_float(row.get("sig_logF5100")),
                             logL5100_tab=_csv_float(row.get("logL5100_tab")),
                             logFHbeta=_csv_float(row.get("logFHbeta")), sig_logFHbeta=_csv_float(row.get("sig_logFHbeta")),
                             logLHbeta_tab=_csv_float(row.get("logLHbeta_tab")),
                             logFOIII=_csv_float(row.get("logFOIII")), sig_logFOIII=_csv_float(row.get("sig_logFOIII")),
                             logLOIII_tab=_csv_float(row.get("logLOIII_tab")), tau=_csv_float(row.get("tau")),
                             tau_lo=_csv_float(row.get("tau_lo")), tau_hi=_csv_float(row.get("tau_hi")),
                             line=row.get("line", "tracked-csv")))
    if len(rows) != 113:
        raise RuntimeError(f"tracked 2512 CSV has {len(rows)} rows, expected 113")
    for row in rows:
        row["sig_logtau_sym"] = 0.5 * (row["tau_lo"] + row["tau_hi"]) / (row["tau"] * math.log(10.0))
        row["has_all3"] = all(np.isfinite(row[k]) for k in ("logF5100", "logFHbeta", "logFOIII"))
    return rows

def read_2112():
    if not SRC2112.is_file():
        return _read_2112_csv()
    rows = []
    for lineno, line in enumerate(SRC2112.read_text().splitlines(), 1):
        if lineno < 690 or lineno > 825 or "&" not in line:
            continue
        p = [x.strip() for x in line.strip().split("&")]
        if len(p) != 8 or not p[0] or not p[0][0].isalnum():
            continue
        z = first(p[3]); lf, sf = pm(p[4]); tc, tl, tu, ts = tau_2112(p[5]); rf, srf = pm(p[6])
        if tl <= 0 or tu <= 0:
            raise RuntimeError(f"bad tau errors line {lineno}: {p[5]!r} parsed {tc,tl,tu,ts}")
        tcalc = 0.5 * (2 * tl * tu / (tl + tu) + math.sqrt(tl * tu))
        rows.append(dict(source=p[0].replace("~", ""), ra=p[1], dec=p[2], z=z, logF=lf, sig_logF=sf,
                         tau=tc, tau_lo=tl, tau_hi=tu, tau_sym=ts,
                         tau_sym_calc=tcalc, RFe=rf, sig_RFe=srf,
                         ref=p[7].replace("\\\\", "").strip(), line=lineno))
    if len(rows) != 118:
        raise RuntimeError(f"2112 parser found {len(rows)} rows, expected 118")
    for r in rows:
        r["subset"] = "low" if r["RFe"] <= 0.655 else "high"
        r["sig_logtau"] = r["tau_sym"] / (r["tau"] * math.log(10.0))
    return rows

def read_2512():
    if not SRC2512.is_file():
        return _read_2512_csv()
    rows = []
    for lineno, line in enumerate(SRC2512.read_text().splitlines(), 1):
        if "&" not in line:
            continue
        p = [x.strip() for x in line.strip().split("&")]
        if len(p) != 9 or not p[0] or not p[0][0].isalnum() or p[0] in ("Object", "(1)"):
            continue
        vals = []
        for j in (2, 4, 6):
            if "cdots" in p[j] or "--" in p[j]:
                vals.extend([float("nan"), float("nan")])
            else:
                vals.extend(pm(p[j]))
        tau = tau_2512(p[8])
        rows.append(dict(source=p[0], z=first(p[1]),
                         logF5100=vals[0], sig_logF5100=vals[1], logL5100_tab=first(p[3]),
                         logFHbeta=vals[2], sig_logFHbeta=vals[3], logLHbeta_tab=first(p[5]),
                         logFOIII=vals[4], sig_logFOIII=vals[5], logLOIII_tab=first(p[7]),
                         tau=tau[0], tau_lo=tau[1], tau_hi=tau[2], line=lineno))
    if len(rows) != 113:
        raise RuntimeError(f"2512 parser found {len(rows)} rows, expected 113")
    for r in rows:
        r["sig_logtau_sym"] = 0.5 * (r["tau_lo"] + r["tau_hi"]) / (r["tau"] * math.log(10.0))
        r["has_all3"] = all(np.isfinite(r[k]) for k in ("logF5100", "logFHbeta", "logFOIII"))
    return rows

def dl_mpc(z, om, ok=0.0, h0=70.0):
    ol = 1.0 - om - ok
    def inv_e(x):
        return 1.0 / math.sqrt(om*(1+x)**3 + ok*(1+x)**2 + ol)
    chi = quad(inv_e, 0.0, z, epsabs=2e-10, epsrel=2e-10, limit=100)[0]
    if abs(ok) < 1e-12: dm = chi
    elif ok > 0: dm = math.sinh(math.sqrt(ok)*chi)/math.sqrt(ok)
    else: dm = math.sin(math.sqrt(-ok)*chi)/math.sqrt(-ok)
    return (1.0 + z) * C_KMS / h0 * dm

def log_lum_from_flux(z, logf, om, ok=0.0, h0=70.0):
    dcm = dl_mpc(z, om, ok, h0) * MPC_CM
    return math.log10(4.0*math.pi) + 2.0*math.log10(dcm) + logf

def fit_rl(z, logf, sigf, tau, sigtau, om_free=True, proxy_extra=None, h0=70.0, init=None,
           pivot=44.0, tau_lo=None, tau_hi=None, rfe=None, sig_rfe=None):
    arr = [np.asarray(x, float) for x in (z,logf,sigf,tau,sigtau)]
    if tau_lo is not None and tau_hi is not None:
        tau_lo = np.asarray(tau_lo, float); tau_hi = np.asarray(tau_hi, float)
    if proxy_extra is None: proxy_extra = np.zeros_like(arr[0])
    else: proxy_extra = np.asarray(proxy_extra, float)
    if rfe is not None:
        rfe = np.asarray(rfe, float); sig_rfe = np.asarray(sig_rfe, float)
    good = np.isfinite(arr[0]+arr[1]+arr[2]+arr[3]+arr[4]+proxy_extra)
    z,logf,sigf,tau,sigtau = [x[good] for x in arr]; proxy_extra = proxy_extra[good]
    if tau_lo is not None and tau_hi is not None:
        tau_lo, tau_hi = tau_lo[good], tau_hi[good]
    if rfe is not None:
        rfe, sig_rfe = rfe[good], sig_rfe[good]
    y = np.log10(tau)
    def unpack(x):
        if rfe is not None:
            return (x[0],x[1],x[2],x[3],x[4]) if om_free else (0.3,x[0],x[1],x[2],x[3])
        return (x[0],x[1],x[2],x[3]) if om_free else (0.3,x[0],x[1],x[2])
    def objective(x):
        vals=unpack(x)
        if rfe is not None: om,beta,gamma,k,sig=vals
        else: om,beta,gamma,sig=vals; k=0.0
        if not (0.02 < om < 0.999999 and 0 < beta < 10 and 0 < gamma < 5 and sig > 0): return 1e100
        ll = np.array([log_lum_from_flux(zz,ff,om,0.0,h0) for zz,ff in zip(z,logf)])
        mu = beta + gamma*(ll-pivot) + proxy_extra + k*rfe if rfe is not None else beta + gamma*(ll-pivot) + proxy_extra
        if tau_lo is not None and tau_hi is not None:
            st_lag = np.where(mu > y, tau_hi, tau_lo) / (tau * math.log(10.0))
        else:
            st_lag = sigtau
        st = np.sqrt(st_lag**2 + (gamma*sigf)**2 + sig**2 + (k*sig_rfe)**2) if rfe is not None else np.sqrt(st_lag**2 + (gamma*sigf)**2 + sig**2)
        r = (y-mu)/st
        return 0.5*np.sum(r*r + np.log(2*math.pi*st*st))
    if init is None: init = ([0.9,1.4,0.45,-0.2,0.2] if om_free else [1.4,0.45,-0.2,0.2]) if rfe is not None else ([0.9,1.4,0.45,0.2] if om_free else [1.4,0.45,0.2])
    bounds = (([(0.0200001,0.999999),(1e-6,9.999999),(1e-6,4.999999),(-10,10),(1e-5,4.999999)] if om_free else [(1e-6,9.999999),(1e-6,4.999999),(-10,10),(1e-5,4.999999)]) if rfe is not None else ([(0.0200001,0.999999),(1e-6,9.999999),(1e-6,4.999999),(1e-5,4.999999)] if om_free else [(1e-6,9.999999),(1e-6,4.999999),(1e-5,4.999999)]))
    fit = minimize(objective,np.array(init,float),method="Nelder-Mead",options={"maxiter":10000,"xatol":1e-10,"fatol":1e-10})
    fit2 = minimize(objective,fit.x,method="L-BFGS-B",bounds=bounds,options={"maxiter":10000,"ftol":1e-14,"gtol":1e-10})
    vals=unpack(fit2.x)
    if rfe is not None: om,beta,gamma,k,sig=vals
    else: om,beta,gamma,sig=vals; k=0.0
    return dict(n=int(len(y)),om=float(om),beta=float(beta),gamma=float(gamma),k=float(k),sigma=float(sig),neg2loglike=float(2*objective(fit2.x)),success=bool(fit2.success),message=str(fit2.message))

def dump_csv(path, rows):
    if not rows: return
    with path.open("w", newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator=chr(10)); w.writeheader(); w.writerows(rows)

def main():
    d2112=read_2112(); d2512=read_2512(); dump_csv(OUT/"table_2112_118.csv",d2112); dump_csv(OUT/"table_2512_113.csv",d2512)
    z=[r["z"] for r in d2112]; lf=[r["logF"] for r in d2112]; sf=[r["sig_logF"] for r in d2112]; tau=[r["tau"] for r in d2112]; st=[r["sig_logtau"] for r in d2112]
    fits={"2112_all_flatLCDM_freeOm":fit_rl(z,lf,sf,tau,st,om_free=True),"2112_all_flatLCDM_Om03":fit_rl(z,lf,sf,tau,st,om_free=False)}
    fits["2112_all_flatLCDM_freeOm_3param"]=fit_rl(z,lf,sf,tau,st,om_free=True,rfe=[r["RFe"] for r in d2112],sig_rfe=[r["sig_RFe"] for r in d2112])
    for sub in ("low","high"):
        q=[r for r in d2112 if r["subset"]==sub]
        fits[f"2112_{sub}_flatLCDM_freeOm"]=fit_rl([r["z"] for r in q],[r["logF"] for r in q],[r["sig_logF"] for r in q],[r["tau"] for r in q],[r["sig_logtau"] for r in q],om_free=True)
        fits[f"2112_{sub}_flatLCDM_freeOm_3param"]=fit_rl([r["z"] for r in q],[r["logF"] for r in q],[r["sig_logF"] for r in q],[r["tau"] for r in q],[r["sig_logtau"] for r in q],om_free=True,rfe=[r["RFe"] for r in q],sig_rfe=[r["sig_RFe"] for r in q])
    for key,fk,sfk in (("L5100","logF5100","sig_logF5100"),("LHbeta","logFHbeta","sig_logFHbeta"),("LOIII","logFOIII","sig_logFOIII")):
        q=[r for r in d2512 if np.isfinite(r[fk])]
        pivot = 44.0 if key == "L5100" else 42.0
        fits[f"2512_{key}_flatLCDM_freeOm"]=fit_rl([r["z"] for r in q],[r[fk] for r in q],[r[sfk] for r in q],[r["tau"] for r in q],[r["sig_logtau_sym"] for r in q],om_free=True,pivot=pivot,tau_lo=[r["tau_lo"] for r in q],tau_hi=[r["tau_hi"] for r in q])
    summary={"counts":{"2112":len(d2112),"2112_low":sum(r["subset"]=="low" for r in d2112),"2112_high":sum(r["subset"]=="high" for r in d2112),"2512":len(d2512),"2512_all3":sum(r["has_all3"] for r in d2512),"2512_missing3":sum(not r["has_all3"] for r in d2512)},"fits":fits}
    (OUT/"baseline_summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+chr(10)); print(json.dumps(summary,indent=2,sort_keys=True))

if __name__ == "__main__": main()
