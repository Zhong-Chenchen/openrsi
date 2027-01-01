#!/usr/bin/env python3
"""Host-level conditional velocity propagation and separate selection stress.

This is a cut/pressure analysis, not a replacement for the unavailable joint
field-level likelihood.  Run without a project checkout; --data, --cov and
--velocity-table name public inputs.  See submission/derivation.md.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, platform
from pathlib import Path
import numpy as np
from intercept_replay import C_KMS, MANTICORE_HOST, read_cov, read_table

OM = 0.3153
NODES, WEIGHTS = np.polynomial.legendre.leggauss(8)

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def dl(z, zhel):
    z = np.asarray(z, dtype=float)
    zz = 0.5*z[...,None]*(NODES+1)
    E = np.sqrt(OM*(1+zz)**3 + 1-OM)
    return (1+np.asarray(zhel))*0.5*z*np.sum(WEIGHTS/E, axis=-1)

def read_v(path):
    rows = {}
    with Path(path).open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["host"]] = {"v":float(r["manticore_vpec_kms"]),
                               "lo":float(r["manticore_err_low_kms"]),
                               "hi":float(r["manticore_err_high_kms"]),
                               "cz":float(r["cz_cmb_kms"])}
    if len(rows) != 35 or set(rows) != set(MANTICORE_HOST.values()):
        raise ValueError("velocity table must match all 35 explicit hosts")
    return rows

def get_sample(t):
    cal=t["IS_CALIBRATOR"]==1; hf=t["USED_IN_SH0ES_HF"]==1; cid=t["CID"]
    keep = hf | (cal & np.array([str(c) in MANTICORE_HOST for c in cid]))
    return np.flatnonzero(keep)

def weights(C, cal):
    X=np.column_stack((np.ones(len(cal)),cal.astype(float)))
    ciX=np.linalg.solve(C,X); cov=np.linalg.inv(X.T @ ciX)
    return cov @ ciX.T, cov

def summary(x):
    a=np.asarray(x)
    return {"mean":float(a.mean()),"median":float(np.median(a)),"sd":float(a.std(ddof=1)),
            "q025":float(np.quantile(a,.025)),"q16":float(np.quantile(a,.16)),
            "q84":float(np.quantile(a,.84)),"q975":float(np.quantile(a,.975)),
            "p_le_zero":float(np.mean(a<=0)),"n":len(a)}

def cdf(x):
    return 0.5*(1+np.vectorize(math.erf)(x/math.sqrt(2)))

def z_prior_bias(zobs, mlim, smag, q_ext, sigma_v=172.5):
    """E[5 log10(chi(z)/chi(zobs))] under a normalized selection prior.

    Low-z Gaussian redshift likelihood and flat-density z^2 prior; the smooth
    magnitude-selection factor is a sensitivity class, not a measured survey
    selection function. This calculation does not use the D1 velocity posterior.
    """
    sigz=sigma_v/C_KMS
    z=np.linspace(max(1e-9,zobs-8*sigz),zobs+8*sigz,2001)
    like=np.exp(-.5*((z-zobs)/sigz)**2); prior=z*z
    sel=np.ones_like(z) if mlim is None else cdf((mlim-(5*np.log10(dl(z,z))+q_ext))/smag)
    w=like*prior*sel; norm=np.trapezoid(w,z)
    mu_shift=5*np.log10(dl(z,0.0)/dl(zobs,0.0))
    return float(np.trapezoid(w*mu_shift,z)/norm)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data",type=Path,required=True); ap.add_argument("--cov",type=Path,required=True)
    ap.add_argument("--velocity-table",type=Path,required=True); ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--draws",type=int,default=20000); ap.add_argument("--seed",type=int,default=7588)
    a=ap.parse_args()
    if a.draws<1000: raise ValueError("at least 1000 accepted draws required")
    t,_=read_table(a.data); n,C=read_cov(a.cov); vt=read_v(a.velocity_table)
    if n!=len(t["CID"]): raise ValueError("table/covariance size mismatch")
    idx=get_sample(t); cal=t["IS_CALIBRATOR"][idx]==1; cid=t["CID"][idx]
    W,coefcov=weights(C[np.ix_(idx,idx)],cal); wc=W[1,cal]; wf=W[1,~cal]
    hf_y=t["m_b_corr"][idx[~cal]]-5*np.log10(dl(t["zHD"][idx[~cal]],t["zHEL"][idx[~cal]]))
    yhf=float(wf@hf_y); sigma_gls=math.sqrt(coefcov[1,1])
    hosts=sorted(vt); hidx=np.array([hosts.index(MANTICORE_HOST[str(c)]) for c in cid[cal]])
    zcmb=t["zCMB"][idx[cal]]; zhel=t["zHEL"][idx[cal]]; mcal=t["m_b_corr"][idx[cal]]
    med=np.array([vt[h]["v"] for h in hosts]); lo=np.array([vt[h]["lo"] for h in hosts]); hi=np.array([vt[h]["hi"] for h in hosts]); zhost=np.array([vt[h]["cz"]/C_KMS for h in hosts])
    # Source observables: host cz_D1 or each SN row's own release zCMB.
    zcases={"sn_row_zcmb":zcmb,"shared_D1_host_zcmb":zhost[hidx]}
    central={}
    for key,zo in zcases.items():
        zz=(1+zo)/(1+med[hidx]/C_KMS)-1
        yy=mcal-5*np.log10(dl(zz,zhel))
        central[key]=float(wc@yy+yhf)
    rng=np.random.default_rng(a.seed); pressures=[]
    # D1 quantiles are posterior summaries after SN-magnitude host selection.
    # Use split-normal quantile interpolation as an explicit approximation;
    # never multiply this distribution by a second volume/selection prior.
    for key,zo in zcases.items():
      for residual in ("none","stiskalek_gaussian"):
       for rho in (0.0,.25,.5):
        chunks=[]; generated=0; invalid=0
        while sum(len(x) for x in chunks)<a.draws:
            size=min(4000,2*(a.draws-sum(len(x) for x in chunks))+100)
            common=rng.standard_normal((size,1)); independent=rng.standard_normal((size,35))
            g=math.sqrt(rho)*common+math.sqrt(1-rho)*independent
            v=med+np.where(g<0,lo,hi)*g
            if residual!="none":
                sig=np.maximum(0,rng.normal(172.5,27.3,size=(size,1)))
                v=v+sig*rng.standard_normal((size,35))
            z=(1+zo[None,:])/(1+v[:,hidx]/C_KMS)-1
            valid=np.all(z>0,axis=1); generated+=size; invalid+=int((~valid).sum())
            z=z[valid]
            if len(z):
                yy=mcal[None,:]-5*np.log10(dl(z,zhel[None,:]))
                d=yy@wc+yhf
                # Marginalize the released covariance in the GLS statistic.
                d+=rng.normal(0,sigma_gls,size=len(d)); chunks.append(d)
        draws=np.concatenate(chunks)[:a.draws]
        pressures.append({"redshift_input":key,"residual":residual,"rho":rho,
                          "accepted":a.draws,"proposals":generated,"invalid_proposals":invalid,
                          "invalid_fraction":invalid/generated,"summary":summary(draws)})
    # Independent selection stress: a single redshift per host, volume prior,
    # Gaussian velocity likelihood, and a normalized smooth selection factor.
    # It does NOT multiply or correct the Table-D1 posterior above.
    qext=-19.253+5*math.log10(C_KMS/73.0)+25
    hostweights=np.array([sum(wc[hidx==j]) for j in range(35)])
    selections=[]
    for mlim in (None,13.8,14.0,14.2):
      for smag in ((.15,) if mlim is None else (.10,.15,.20)):
        biases=np.array([z_prior_bias(z,mlim,smag,qext) for z in zhost])
        selections.append({"mlim":mlim,"sigma_selection_mag":smag,
                           "weighted_prior_mean_mu_shift_mag":float(hostweights@biases),
                           "host_bias_range_mag":[float(biases.min()),float(biases.max())]})
    # Naively subtracting the published plotting velocity error from every
    # diagonal is invalid in this release; report a direct numerical test.
    rows=idx[cal]; naive=np.diag(C)[rows]-t["m_b_corr_err_VPEC"][rows]**2
    out={"schema":"pc7588-host-velocity-pressure/1","seed":a.seed,"draws_per_case":a.draws,
         "python":platform.python_version(),"numpy":np.__version__,"omega_m":OM,
         "input_sha256":{"table":sha256(a.data),"covariance":sha256(a.cov),"velocity_table":sha256(a.velocity_table)},
         "sample":{"calibrator_lightcurve_rows":int(cal.sum()),"hf_rows":int((~cal).sum()),"hosts":len(hosts),
                   "excluded_unmatched_cids":["1999dq","2007A"],"hf_redshift":"release zHD"},
         "central_gls":central,"gls_sigma_from_full_release_covariance":sigma_gls,"velocity_pressure":pressures,
         "independent_selection_prior_stress":{"volume_prior":"z^2", "redshift_likelihood_sigma_kms":172.5,
             "external_H0_kms_Mpc":73.0,"external_MB_mag":-19.253,"normalized":True,
             "not_combined_with_D1_posterior":True,"cases":selections},
         "naive_velocity_variance_subtraction":{"negative_calibrator_diagonals":int((naive<0).sum()),
              "calibrator_rows":len(rows),"minimum_mag2":float(naive.min())},
         "limitations":["D1 host velocities are selection-aware posterior summaries, not independent field likelihoods.",
             "The split-normal joint law, equicorrelation, and independence from release magnitudes are assumptions; field-level covariance is unavailable.",
             "The release covariance may contain velocity-related terms; no decomposition was supplied and none was subtracted.",
             "Selection stress is a separate conditional redshift-prior calculation, not a combined SN selection likelihood or a confidence interval.",
             "Positive-redshift rejection conditions the distribution and is reported for every case."]}
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"out":str(a.out),"central":central,"sigma_gls":sigma_gls,"cases":len(pressures)}))
if __name__=="__main__": main()
