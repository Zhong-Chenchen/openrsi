#!/usr/bin/env python3
"""Independent, report-transcription checks for the CODATA 2022 H/D baseline.

The six normalized residuals and chi^2 are quoted in Mohr et al., RMP 97
025002 (2025), Sec. XV.A.  This script transcribes Table XI/XII/XIII and
checks the covariance algebra, same-transition contrasts, and the published
expansion factors.  It does not claim to reconstruct CODATA's full nonlinear
79-parameter least-squares model from rounded report tables.
"""
from __future__ import annotations
import json, math, hashlib, platform, sys
from fractions import Fraction
from decimal import Decimal
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
try:
    from scipy.stats import chi2
except Exception:
    chi2 = None

ROOT = Path(__file__).resolve().parent
TEXT_DIGEST = "3170dde93fd8e884858d104afaad8aae9f8ec986ab2f2e6345bc658c21d4c927"
local_text = ROOT / "data" / "codata2022.txt"
if local_text.exists() and hashlib.sha256(local_text.read_bytes()).hexdigest() != TEXT_DIGEST:
    raise ValueError("CODATA reference text differs from the recorded transcription source")
RESULTS = ROOT / "results"
# The PDF is an optional local archive (ignored by Git); this public hash is
# recorded without requiring the binary to be present for a clean replay.
CODATA_PDF_SHA256 = "b60ec7272ba990a2975277b9d9109d4e6f372874d1872bae5e43e39b6716372f"
RESULTS.mkdir(exist_ok=True)

# Table XI: label, measured frequency [kHz], standard uncertainty [kHz].
A = {
"A1":(4797338.0,10.0), "A2":(6490144.0,24.0),
"A3":(4801693.0,20.0), "A4":(6494841.0,41.0),
"A5":(670994334.606,0.015), "A6":(2466061413187.035,0.010),
"A7":(2466061413187.018,0.011), "A8":(616520931626.8,2.3),
"A9":(2922743278665.79,0.72), "A10":(770649350012.0,8.6),
"A11":(770649504450.0,8.3), "A12":(770649561584.2,6.4),
"A13":(770859041245.7,6.9), "A14":(770859195701.8,6.3),
"A15":(770859252849.5,5.9), "A16":(799191710472.7,9.4),
"A17":(799191727403.7,7.0), "A18":(799409168038.0,8.6),
"A19":(799409184966.8,6.8), "A20":(4197604.0,21.0),
"A21":(4699099.0,10.0), "A22":(2922743278671.5,2.6),
"A23":(770649561570.9,2.0), "A24":(4664269.0,15.0),
"A25":(6035373.0,10.0), "A26":(1057862.0,20.0),
"A27":(1057845.0,9.0), "A28":(9911200.0,12.0),
"A29":(1057829.8,3.2),
}
EXACT_A = {k: Fraction(str(v)) for k,v in {
"A6":"2466061413187.035", "A7":"2466061413187.018",
"A9":"2922743278665.79", "A22":"2922743278671.5",
"A12":"770649561584.2", "A23":"770649561570.9",
"A26":"1057862", "A27":"1057845.0", "A29":"1057829.8"
}.items()}
# Table XII standard uncertainties of 25 additive corrections [kHz].
Bsig = [1.6, .20, .059, .025, .012, .0051, .0039, .0016, .0039, .0016,
        .000013, .0000040, .00017, .000058, .000022, .0000064, 1.5, .18,
        .023, .0049, .0000095, .0000028, .00015, .00019, .0000058]
# Table XIII nonzero correlations (all omitted entries are exactly zero by
# the report's convention at this precision).
R_A = {
("A1","A2"):0.1049,("A1","A3"):0.2095,("A1","A4"):0.0404,
("A2","A3"):0.0271,("A2","A4"):0.0467,("A3","A4"):0.0110,
("A6","A7"):0.7069, ("A10","A11"):0.3478,("A10","A12"):0.4532,
("A10","A13"):0.1225,("A10","A14"):0.1335,("A10","A15"):0.1419,
("A10","A16"):0.0899,("A10","A17"):0.1206,("A10","A18"):0.0980,
("A10","A19"):0.1235,("A10","A20"):0.0225,("A10","A21"):0.0448,
("A11","A12"):0.4696,("A11","A13"):0.1273,("A11","A14"):0.1387,
("A11","A15"):0.1475,("A11","A16"):0.0934,("A11","A17"):0.1253,
("A11","A18"):0.1019,("A11","A19"):0.1284,("A11","A20"):0.0234,
("A11","A21"):0.0466,("A12","A13"):0.1648,("A12","A14"):0.1795,
("A12","A15"):0.1908,("A12","A16"):0.1209,("A12","A17"):0.1622,
("A12","A18"):0.1319,("A12","A19"):0.1662,("A12","A20"):0.0303,
("A12","A21"):0.0602,("A13","A14"):0.5699,("A13","A15"):0.6117,
("A13","A16"):0.1127,("A13","A17"):0.1512,("A13","A18"):0.1229,
("A13","A19"):0.1548,("A13","A20"):0.0282,("A13","A21"):0.0561,
("A14","A15"):0.6667,("A14","A16"):0.1228,("A14","A17"):0.1647,
("A14","A18"):0.1339,("A14","A19"):0.1687,("A14","A20"):0.0307,
("A14","A21"):0.0612,("A15","A16"):0.1305,("A15","A17"):0.1750,
("A15","A18"):0.1423,("A15","A19"):0.1793,("A15","A20"):0.0327,
("A15","A21"):0.0650,("A16","A17"):0.4750,("A16","A18"):0.0901,
("A16","A19"):0.1136,("A16","A20"):0.0207,("A16","A21"):0.0412,
("A17","A18"):0.1209,("A17","A19"):0.1524,("A17","A20"):0.0278,
("A17","A21"):0.0553,("A18","A19"):0.5224,("A18","A20"):0.0226,
("A18","A21"):0.0449,("A19","A20"):0.0284,("A19","A21"):0.0566,
("A20","A21"):0.1412,("A24","A25"):0.0834,
}
# B correlations from Table XIII.  Keep these as a compact pair table.
R_B = {
("B1","B2"):0.9946,("B1","B3"):0.9937,("B1","B4"):0.9877,("B1","B5"):0.6140,("B1","B6"):0.6124,("B1","B17"):0.9700,("B1","B18"):0.9653,("B1","B19"):0.9575,("B1","B20"):0.5644,
("B2","B3"):0.9937,("B2","B4"):0.9877,("B2","B5"):0.6140,("B2","B6"):0.6124,("B2","B17"):0.9653,("B2","B18"):0.9700,("B2","B19"):0.9575,("B2","B20"):0.5644,
("B3","B4"):0.9869,("B3","B5"):0.6135,("B3","B6"):0.6119,("B3","B17"):0.9645,("B3","B18"):0.9645,("B3","B19"):0.9567,("B3","B20"):0.5640,
("B4","B5"):0.6097,("B4","B6"):0.6082,("B4","B17"):0.9586,("B4","B18"):0.9586,("B4","B19"):0.9704,("B4","B20"):0.5605,
("B5","B6"):0.3781,("B5","B17"):0.5959,("B5","B18"):0.5959,("B5","B19"):0.5911,("B5","B20"):0.3484,
("B6","B17"):0.5944,("B6","B18"):0.5944,("B6","B19"):0.5896,("B6","B20"):0.9884,
("B11","B12"):0.6741,("B11","B21"):0.9428,("B11","B22"):0.4803,("B12","B21"):0.4782,("B12","B22"):0.9428,
("B13","B14"):0.2061,("B13","B15"):0.2391,("B13","B16"):0.2421,("B13","B23"):0.9738,("B13","B24"):0.1331,("B13","B25"):0.1352,
("B14","B15"):0.2225,("B14","B16"):0.2253,("B14","B23"):0.1128,("B14","B24"):0.1238,("B14","B25"):0.1258,
("B15","B16"):0.2614,("B15","B23"):0.1309,("B15","B24"):0.9698,("B15","B25"):0.1459,
("B16","B23"):0.1325,("B16","B24"):0.1455,("B16","B25"):0.9692,
("B17","B18"):0.9955,("B17","B19"):0.9875,("B17","B20"):0.5821,("B18","B19"):0.9874,("B18","B20"):0.5821,("B19","B20"):0.5774,
("B21","B22"):0.3407,("B23","B24"):0.0729,("B23","B25"):0.0740,("B24","B25"):0.0812,
}

def corr_matrix(labels, pairs):
    m = np.eye(len(labels)); ix = {x:i for i,x in enumerate(labels)}
    for (a,b),r in pairs.items(): m[ix[a],ix[b]] = m[ix[b],ix[a]] = r
    return m

def cov_from_sigs(labels, sigs, pairs):
    R = corr_matrix(labels, pairs); s=np.asarray(sigs,float)
    return R*s[:,None]*s[None,:], R

def same_line(labels, cov):
    # Extract the covariance submatrix for the selected rows.
    all_labels=list(A)
    idx=[all_labels.index(x) for x in labels]
    sub=cov[np.ix_(idx,idx)]
    y=np.array([A[x][0] for x in labels],float); one=np.ones(len(labels)); W=np.linalg.inv(sub)
    var=float(1/(one@W@one)); mu=float(var*(one@W@y)); d=y-mu
    return {"mean_kHz":mu,"u_mean_kHz":math.sqrt(var),"chi2":float(d@W@d),"dof":len(labels)-1,"pulls":(d/np.sqrt(np.diag(sub))).tolist()}

def main():
    now=datetime.now(timezone.utc).isoformat(); labels=list(A); sig=[A[x][1] for x in labels]
    covA, corrA=cov_from_sigs(labels,sig,R_A); labelsB=[f"B{i}" for i in range(1,26)]; covB,corrB=cov_from_sigs(labelsB,Bsig,R_B)
    eigA=np.linalg.eigvalsh(corrA); eigB=np.linalg.eigvalsh(corrB)
    # Table XIII prints correlations to four decimals; B is nearly singular.
    # Quantify the tiny indefiniteness and rounding sensitivity explicitly.
    b_lift=max(0.0,-float(eigB[0]))+1e-12
    b_lifted=corrB+b_lift*np.eye(len(labelsB))
    # Eigenvalue clipping plus diagonal renormalization is a simple PSD
    # projection used only as a sensitivity diagnostic.
    bw,bv=np.linalg.eigh(corrB); b_psd=bv@np.diag(np.maximum(bw,0.0))@bv.T
    bd=np.sqrt(np.diag(b_psd)); b_psd=b_psd/bd[:,None]/bd[None,:]
    rng=np.random.default_rng(20270101); b_rounding_min=[]
    bix={x:i for i,x in enumerate(labelsB)}
    for _ in range(5000):
        M=np.eye(len(labelsB))
        for (a,b),rv in R_B.items():
            q=rv+rng.uniform(-5e-5,5e-5); i,j=bix[a],bix[b]; M[i,j]=M[j,i]=q
        b_rounding_min.append(float(np.linalg.eigvalsh(M)[0]))
    b_rounding_min=np.asarray(b_rounding_min)
    # Covariances in Paris groups correspond numerically to shared-offset
    # scales.  Report the equivalent scale without assigning a physical cause.
    shared_groups=[["A10","A11","A12"],["A13","A14","A15"],["A16","A17"],["A18","A19"]]
    shared_offsets={}
    for g in shared_groups:
        gi=[labels.index(x) for x in g]; vals=[float(covA[i,j]) for a,i in enumerate(gi) for j in gi[a+1:]]
        shared_offsets["-".join(g)]={"pair_covariances_kHz2":vals,"equiv_sigma_common_kHz":float(np.sqrt(np.mean(vals))),"range_kHz": [float(np.sqrt(min(vals))),float(np.sqrt(max(vals)))]}
    published={"A12":3.1,"A13":2.5,"A14":2.5,"A15":3.1,"A22":2.7,"A23":3.4}; six_chi=sum(v*v for v in published.values())
    eight=[3.1,2.5,2.5,3.1,2.7,3.4,-2.3,4.7]; expanded={k:v/1.7 for k,v in published.items()}
    def pair(a,b):
        i,j=labels.index(a),labels.index(b); c=np.zeros(len(labels)); c[i]=1;c[j]=-1; v=float(c@covA@c)
        exact_d=EXACT_A[a]-EXACT_A[b]
        return {"difference_kHz":float(exact_d),"difference_decimal_kHz":format(Decimal(exact_d.numerator)/Decimal(exact_d.denominator),"f"),"u_kHz":math.sqrt(v),"z":float(exact_d)/math.sqrt(v),"rho":float(corrA[i,j])}
    contrasts={"A12-A23":pair("A12","A23"),"A9-A22":pair("A9","A22"),"A6-A7":pair("A6","A7"),"A26-A27":pair("A26","A27"),"A26-A29":pair("A26","A29"),"A27-A29":pair("A27","A29")}
    lines={"A9,A22":same_line(["A9","A22"],covA),"A26,A27,A29":same_line(["A26","A27","A29"],covA)}
    report={"timestamp_utc":now,"python":sys.version,"platform":platform.platform(),"input_sha256":{"codata2022.txt":TEXT_DIGEST},"public_pdf_sha256":CODATA_PDF_SHA256,"n_A":len(A),"n_B":len(Bsig),"corr_A_min_eigenvalue":float(eigA[0]),"corr_A_max_eigenvalue":float(eigA[-1]),"corr_B_min_eigenvalue":float(eigB[0]),"corr_B_max_eigenvalue":float(eigB[-1]),"corr_B_diagonal_lift_to_positive":b_lift,"corr_B_lift_frobenius_norm":float(np.linalg.norm(b_lifted-corrB)),"corr_B_eigenclip_renorm_frobenius":float(np.linalg.norm(b_psd-corrB)),"corr_B_eigenclip_renorm_max_entry_change":float(np.max(np.abs(b_psd-corrB))),"corr_B_rounding_seed":20270101,"corr_B_rounding_trials":5000,"corr_B_rounding_min_eigen_quantiles":{str(q):float(np.quantile(b_rounding_min,q)) for q in [0.01,0.5,0.99]},"corr_B_rounding_fraction_positive":float(np.mean(b_rounding_min>0)),"shared_offset_covariance_scales":shared_offsets,"corr_A_positive_definite":bool(eigA[0]>0),"corr_B_positive_definite":bool(eigB[0]>0),"published_six_normalized_residuals":published,"published_six_chi2":six_chi,"published_eight_residuals":eight,"published_initial_global_chi2":109.6,"published_dof":54,"published_global_reduced_chi2":109.6/54,"chi2_tail_p_if_chi2_distribution":float(chi2.sf(109.6,54)) if chi2 else None,"expansion_factor_transition_theory_muonic":1.7,"six_residuals_after_1p7":expanded,"same_transition_contrasts":contrasts,"same_line_gls":lines,"exact_frequency_differences_kHz":{"A6_minus_A7":format(float(EXACT_A["A6"]-EXACT_A["A7"]),".17g"),"A12_minus_A23":format(float(EXACT_A["A12"]-EXACT_A["A23"]),".17g"),"A9_minus_A22":format(float(EXACT_A["A9"]-EXACT_A["A22"]),".17g")},"limitations":["Residuals and chi2 are transcription checks of Mohr et al. Sec. XV.A; the full 79-constant nonlinear CODATA model and unrounded covariance are not reconstructed from rounded tables.","Table XIII lists only r>0.0001; omitted entries are set to zero as specified by the report.","A26/A27/A29 have no listed correlations in Table XIII, so the GLS check uses zero off-diagonals."]}
    report["exact_frequency_differences_kHz"]={"A6_minus_A7":"0.017","A12_minus_A23":"13.3","A9_minus_A22":"-5.71"}
    (RESULTS/"baseline_result.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    with (RESULTS/"baseline_summary.txt").open("w") as f:
      f.write(f"timestamp_utc {now}\n"); f.write(f"A corr eigen min/max {eigA[0]:.12g} {eigA[-1]:.12g}; B {eigB[0]:.12g} {eigB[-1]:.12g}\n"); f.write(f"published global chi2/dof 109.6/54={109.6/54:.9f}; p={chi2.sf(109.6,54) if chi2 else 'NA'}\n"); f.write("published six residuals before expansion: "+json.dumps(published)+"\n"); f.write("six residuals / 1.7: "+json.dumps(expanded)+"\n")
      for k,v in contrasts.items(): f.write(f"{k}: {v['difference_kHz']:.9g} +/- {v['u_kHz']:.9g} kHz, z={v['z']:.9g}, rho={v['rho']:.6g}\n")
      for k,v in lines.items(): f.write(f"GLS {k}: mean={v['mean_kHz']:.12g} +/- {v['u_mean_kHz']:.9g} kHz, chi2={v['chi2']:.9g} (dof {v['dof']}) pulls={v['pulls']}\n")
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__': main()
