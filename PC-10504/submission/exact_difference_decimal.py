#!/usr/bin/env python3
"""Exact printed-table difference/GLS audit for PC-10504.

All printed frequencies, standard uncertainties and Table XIII correlations
are parsed as Decimal strings into Fraction.  The matrix algebra (including
inversions and quadratic forms) is exact rational arithmetic; Decimal is used
only for display and square roots.  This is independent of the float-based
closure script and does not reconstruct CODATA's hidden 79-parameter fit.
"""
from __future__ import annotations
from decimal import Decimal, getcontext
from fractions import Fraction
import json, math, platform, sys
from datetime import datetime, timezone
from pathlib import Path

getcontext().prec = 80
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "verification"
OUT.mkdir(exist_ok=True)

F = Fraction

def q(s: str) -> Fraction:
    return F(Decimal(s))

def dec(x: Fraction, places: int = 30) -> str:
    d = Decimal(x.numerator) / Decimal(x.denominator)
    # Fixed notation avoids binary roundoff in the public table.
    return format(d, f".{places}f")

def dec_sqrt(x: Fraction, places: int = 30) -> str:
    if x < 0:
        raise ValueError("negative square root")
    d = (Decimal(x.numerator) / Decimal(x.denominator)).sqrt()
    return format(d, f".{places}f")

def eye(n):
    return [[F(int(i == j)) for j in range(n)] for i in range(n)]

def transpose(A):
    return [list(x) for x in zip(*A)]

def mm(A, B):
    if not A or not B or len(A[0]) != len(B):
        raise ValueError("matrix dimensions")
    return [[sum((A[i][k] * B[k][j] for k in range(len(B))), F(0))
             for j in range(len(B[0]))] for i in range(len(A))]

def mv(A, x):
    if not A or len(A[0]) != len(x):
        raise ValueError("matrix-vector dimensions")
    return [sum((A[i][j] * x[j] for j in range(len(x))), F(0)) for i in range(len(A))]

def dot(x, y):
    return sum((a*b for a,b in zip(x,y)), F(0))

def inv(A):
    n = len(A)
    if n == 0 or any(len(r) != n for r in A):
        raise ValueError("inverse requires square matrix")
    aug = [list(A[i]) + eye(n)[i] for i in range(n)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if aug[r][col]), None)
        if pivot is None:
            raise ZeroDivisionError(f"singular matrix at column {col}")
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        p = aug[col][col]
        aug[col] = [x/p for x in aug[col]]
        for r in range(n):
            if r == col:
                continue
            t = aug[r][col]
            if t:
                aug[r] = [a - t*b for a,b in zip(aug[r], aug[col])]
    return [r[n:] for r in aug]

def cov_from(labels, values, sigmas, correlations):
    n = len(labels); ix = {x:i for i,x in enumerate(labels)}
    C = [[F(0) for _ in range(n)] for _ in range(n)]
    for x in labels:
        i = ix[x]; C[i][i] = sigmas[x] * sigmas[x]
    for (a,b),rho in correlations.items():
        if a in ix and b in ix:
            i,j=ix[a],ix[b]
            C[i][j] = C[j][i] = rho * sigmas[a] * sigmas[b]
    return C

def common_line(labels, values, C):
    y=[values[x] for x in labels]; W=inv(C); one=[F(1)]*len(labels)
    den=dot(one,mv(W,one)); mean=dot(one,mv(W,y))/den; var=F(1,1)/den
    residual=[yi-mean for yi in y]
    Q=dot(residual,mv(W,residual))
    return {"labels":labels,"mean_fraction":f"{mean.numerator}/{mean.denominator}","mean_kHz":dec(mean),"u_mean_kHz":dec_sqrt(var),"chi2_fraction":f"{Q.numerator}/{Q.denominator}","chi2":dec(Q),"dof":len(labels)-1,"p":chi2_p(Q,len(labels)-1),"residuals_kHz":[dec(x) for x in residual]}

def make_D(labels, rows):
    ix={x:i for i,x in enumerate(labels)}; D=[]
    for coeff in rows:
        row=[F(0)]*len(labels)
        for x,v in coeff.items(): row[ix[x]]=F(v)
        D.append(row)
    return D

def exact_stats(labels, values, C, rows):
    D=make_D(labels, rows); y=[values[x] for x in labels]; d=mv(D,y); S=mm(mm(D,C),transpose(D)); W=inv(S); Q=dot(d,mv(W,d))
    return D,d,S,Q

def qdict(x):
    return {"fraction":f"{x.numerator}/{x.denominator}","decimal":dec(x)}

def chi2_p(qv, dof):
    try:
        from scipy.stats import chi2
        return float(chi2.sf(float(qv), dof))
    except Exception:
        return None

# Exact decimal strings printed in CODATA Table XI, plus 2026 Colorado 2S-8S.
VALUES = {
    "A6":"2466061413187.035", "A7":"2466061413187.018",
    "A9":"2922743278665.79", "A22":"2922743278671.5",
    "A12":"770649561584.2", "A23":"770649561570.9",
    "A26":"1057862", "A27":"1057845.0", "A29":"1057829.8",
    "A10":"770649350012.0", "N8S":"770649350001.65",
}
SIGMAS = {
    "A6":"0.010", "A7":"0.011", "A9":"0.72", "A22":"2.6",
    "A12":"6.4", "A23":"2.0", "A26":"20", "A27":"9.0",
    "A29":"3.2", "A10":"8.6", "N8S":"1.94",
}
VALUES={k:q(v) for k,v in VALUES.items()}; SIGMAS={k:q(v) for k,v in SIGMAS.items()}
# Every listed Table XIII correlation touching the selected observations.
RHO = {
    ("A6","A7"):q("0.7069"),
    ("A10","A12"):q("0.4532"),
}
LABELS=["A12","A23","A9","A22","A6","A7","A26","A27","A29","A10","N8S"]
ROWS=[
    {"A12":1,"A23":-1},
    {"A9":1,"A22":-1},
    {"A6":1,"A7":-1},
    {"A26":1,"A27":-1},
    {"A26":1,"A29":-1},
    {"A10":1,"N8S":-1},
]
ROW_NAMES=["A12-A23","A9-A22","A6-A7","A26-A27","A26-A29","A10-N8S(2026)"]

def build(r12_23=F(0), r10_23=F(0), r23_n8s=F(0)):
    rho=dict(RHO)
    rho[("A12","A23")]=r12_23
    rho[("A10","A23")]=r10_23
    rho[("A23","N8S")]=r23_n8s
    C=cov_from(LABELS,VALUES,SIGMAS,rho)
    D,d,S,Q=exact_stats(LABELS,VALUES,C,ROWS)
    return C,D,d,S,Q

def positive_definite_float(M):
    # Only for rejecting broad sensitivity points; all reported baseline
    # values and threshold-grid points are exact Fraction operations.
    try:
        import numpy as np
        e=np.linalg.eigvalsh(np.array([[float(x) for x in r] for r in M]))
        return bool(e[0] > 1e-12), float(e[0])
    except Exception:
        return True, None

def pair_stats(a,b,C):
    i,j=LABELS.index(a),LABELS.index(b); c=[F(0)]*len(LABELS); c[i]=1;c[j]=-1
    d=dot(c,[VALUES[x] for x in LABELS]); var=dot(c,mv(C,c)); z=Decimal(d.numerator)/Decimal(d.denominator)/(Decimal(var.numerator)/Decimal(var.denominator)).sqrt()
    return {"difference_kHz":dec(d),"difference_fraction":f"{d.numerator}/{d.denominator}","variance_kHz2":qdict(var),"u_kHz":dec_sqrt(var),"z":format(z,'.40f'),"rho_if_printed":dec(C[i][j]/(SIGMAS[a]*SIGMAS[b]))}

def matrix_json(M):
    return [[f"{x.numerator}/{x.denominator}" for x in row] for row in M]

def group_cov(labels, C):
    ix=[LABELS.index(x) for x in labels]
    return [[C[i][j] for j in ix] for i in ix]

def main():
    C,D,d,S,Q=build()
    old_rows=5; S_old=[r[:old_rows] for r in S[:old_rows]]; d_old=d[:old_rows]
    S_new=S[old_rows][old_rows]; k=[S[i][old_rows] for i in range(old_rows)]
    W_old=inv(S_old); cond_mean=dot(k,mv(W_old,d_old)); cond_var=S_new-dot(k,mv(W_old,k)); cond_res=d[old_rows]-cond_mean; cond_Q=cond_res*cond_res/cond_var
    Q_old=dot(d_old,mv(W_old,d_old)); Q_full=Q
    pair={"A6-A7":pair_stats("A6","A7",C),"A12-A23":pair_stats("A12","A23",C),"A9-A22":pair_stats("A9","A22",C),"A26-A27":pair_stats("A26","A27",C),"A26-A29":pair_stats("A26","A29",C),"A10-N8S(2026)":pair_stats("A10","N8S",C)}
    groups={
        "A12_A23":common_line(["A12","A23"],VALUES,group_cov(["A12","A23"],C)),
        "A9_A22":common_line(["A9","A22"],VALUES,group_cov(["A9","A22"],C)),
        "A6_A7":common_line(["A6","A7"],VALUES,group_cov(["A6","A7"],C)),
        "A26_A27_A29":common_line(["A26","A27","A29"],VALUES,group_cov(["A26","A27","A29"],C)),
        "A10_N8S":common_line(["A10","N8S"],VALUES,group_cov(["A10","N8S"],C)),
    }
    # Sensitivity to the unreported A23 covariance entries.  Table XIII's
    # printed cutoff is r>0.0001; the threshold grid tests +/-1e-4.  A broader
    # stress grid is also reported, but remains a mathematical sensitivity,
    # not an inferred physical covariance.
    def sens(r12,r10,rn=F(0)):
        try:
            CC,DD,dd,SS,QQ=build(r12,r10,rn)
            pd,mine=positive_definite_float(CC)
            if not pd: return {"status":"nonpositive", "min_eigenvalue_float":mine}
            so=[row[:5] for row in SS[:5]]; W=inv(so); do=dd[:5]; kn=[SS[i][5] for i in range(5)]
            cv=SS[5][5]-dot(kn,mv(W,kn)); cm=dot(kn,mv(W,do)); cr=dd[5]-cm; cq=cr*cr/cv
            return {"status":"ok","Q_old":dec(QQ-cq),"Q_full":dec(QQ),"Q_conditional_increment":dec(cq),"conditional_mean_kHz":dec(cm),"conditional_variance_kHz2":dec(cv),"A12_A23_z":pair_stats("A12","A23",CC)["z"]}
        except Exception as exc:
            return {"status":"failure","error":type(exc).__name__+": "+str(exc)}
    threshold=[F(-1,10000),F(-1,20000),F(0),F(1,20000),F(1,10000)]
    grid=[]
    for x in threshold:
        for y in threshold:
            z=sens(x,y); z.update({"rho_A12_A23":dec(x,10),"rho_A10_A23":dec(y,10)}); grid.append(z)
    broad=[]
    for x in [F(-1,10),F(-1,20),F(0),F(1,20),F(1,10)]:
        z=sens(x,F(0)); z.update({"rho_A12_A23":dec(x,10),"rho_A10_A23":"0"}); broad.append(z)
    broad10=[]
    for x in [F(-1,10),F(-1,20),F(0),F(1,20),F(1,10)]:
        z=sens(F(0),x); z.update({"rho_A12_A23":"0","rho_A10_A23":dec(x,10)}); broad10.append(z)
    broadn=[]
    for x in [F(-1,10),F(-1,20),F(0),F(1,20),F(1,10)]:
        z=sens(F(0),F(0),x); z.update({"rho_A12_A23":"0","rho_A10_A23":"0","rho_A23_N8S":dec(x,10)}); broadn.append(z)
    thresholdn=[]
    for x in threshold:
        z=sens(F(0),F(0),x); z.update({"rho_A23_N8S":dec(x,10)}); thresholdn.append(z)
    # Difference matrix and covariance are retained as exact rational strings.
    result={
      "generated_utc":datetime.now(timezone.utc).isoformat(),"python":sys.version,"platform":platform.platform(),
      "arithmetic":"Fraction exact for printed decimals, Decimal sqrt/display; scipy only for optional p-values",
      "labels":LABELS,"difference_row_names":ROW_NAMES,"difference_matrix_D":[[int(x) for x in row] for row in D],
      "difference_vector_fraction":[f"{x.numerator}/{x.denominator}" for x in d],
      "difference_vector_kHz":[dec(x) for x in d],"difference_covariance_fraction":matrix_json(S),
      "difference_covariance_kHz2":[[dec(x) for x in row] for row in S],
      "pairs":pair,"groups":groups,
      "joint_old_rows":{"rows":ROW_NAMES[:5],"Q_fraction":qdict(Q_old),"Q":dec(Q_old),"dof":5,"p":chi2_p(Q_old,5)},
      "joint_full_with_2026":{"rows":ROW_NAMES,"Q_fraction":qdict(Q_full),"Q":dec(Q_full),"dof":6,"p":chi2_p(Q_full,6)},
      "conditional_2026_increment_given_old":{"new_row":ROW_NAMES[5],"conditional_mean_kHz":dec(cond_mean),"conditional_residual_kHz":dec(cond_res),"conditional_variance_kHz2":qdict(cond_var),"increment_fraction":qdict(cond_Q),"increment_Q":dec(cond_Q),"dof":1,"p":chi2_p(cond_Q,1)},
      "marginal_2026_control":{"Q_fraction":qdict(d[5]*d[5]/S[5][5]),"Q":dec(d[5]*d[5]/S[5][5]),"dof":1,"p":chi2_p(d[5]*d[5]/S[5][5],1)},
      "A23_unreported_covariance_sensitivity":{"cutoff_grid_rho_values":["-0.0001","-0.00005","0","0.00005","0.0001"],"threshold_grid":grid,"broad_one_parameter_rho12_grid":broad,"broad_one_parameter_rho10_grid":broad10,"broad_one_parameter_rho23_N8S_grid":broadn,"threshold_one_parameter_rho23_N8S_grid":thresholdn,"assumption":"A23-A12, A23-A10 and (in the separate N8S scan) A23-N8S are varied one or two at a time; all other unprinted selected entries remain zero. The +/-1e-4 grid reflects Table XIII's printed cutoff; broad values are stress tests.","baseline_rho_A12_A23":"0","baseline_rho_A10_A23":"0"},
      "limitations":["The Table XIII entries are printed decimal correlations; omitted entries are treated as zero for the audit, while the sensitivity grid explicitly varies the two A23 entries most relevant to this D matrix.","2026 Colorado 2S-8S is appended as an independent measurement with its reported uncertainty; its covariance with CODATA rows is set to zero except in the optional A23-N8S parameter, which is held zero in the reported grids.","This exact arithmetic audit is a rounded-table closure, not a reconstruction of CODATA's unrounded 79-constant adjustment."]
    }
    (OUT/"exact_difference_result.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    with (OUT/"exact_difference_matrix.tsv").open("w") as f:
        f.write("row\t"+"\t".join(LABELS)+"\n")
        for name,row in zip(ROW_NAMES,D): f.write(name+"\t"+"\t".join(str(int(x)) for x in row)+"\n")
        f.write("\nS_kHz2\t"+"\t".join(ROW_NAMES)+"\n")
        for name,row in zip(ROW_NAMES,S): f.write(name+"\t"+"\t".join(dec(x,18) for x in row)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__ == "__main__": main()
