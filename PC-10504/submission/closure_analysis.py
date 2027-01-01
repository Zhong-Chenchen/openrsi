#!/usr/bin/env python3
"""Exact-decimal covariance audit for PC-10504.

All printed frequencies and uncertainties are parsed as Fraction from decimal
strings. Large frequency differences are therefore formed exactly before any
floating conversion for chi-square tail probabilities.
"""
from __future__ import annotations
from fractions import Fraction as F
from decimal import Decimal, getcontext
from pathlib import Path
from datetime import datetime, timezone
import json, math, platform, sys
from scipy.stats import chi2

getcontext().prec = 60
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "verification"
OUT.mkdir(exist_ok=True)

A_S = {
 "A1":"4797338.0", "A2":"6490144.0", "A3":"4801693.0", "A4":"6494841.0",
 "A5":"670994334.606", "A6":"2466061413187.035", "A7":"2466061413187.018",
 "A8":"616520931626.8", "A9":"2922743278665.79", "A10":"770649350012.0",
 "A11":"770649504450.0", "A12":"770649561584.2", "A13":"770859041245.7",
 "A14":"770859195701.8", "A15":"770859252849.5", "A16":"799191710472.7",
 "A17":"799191727403.7", "A18":"799409168038.0", "A19":"799409184966.8",
 "A20":"4197604.0", "A21":"4699099.0", "A22":"2922743278671.5",
 "A23":"770649561570.9", "A24":"4664269.0", "A25":"6035373.0",
 "A26":"1057862.0", "A27":"1057845.0", "A28":"9911200.0", "A29":"1057829.8",
}
U_S = {
 "A1":"10.0", "A2":"24.0", "A3":"20.0", "A4":"41.0", "A5":"0.015",
 "A6":"0.010", "A7":"0.011", "A8":"2.3", "A9":"0.72", "A10":"8.6",
 "A11":"8.3", "A12":"6.4", "A13":"6.9", "A14":"6.3", "A15":"5.9",
 "A16":"9.4", "A17":"7.0", "A18":"8.6", "A19":"6.8", "A20":"21.0",
 "A21":"10.0", "A22":"2.6", "A23":"2.0", "A24":"15.0", "A25":"10.0",
 "A26":"20.0", "A27":"9.0", "A28":"12.0", "A29":"3.2",
}
A = {k:F(v) for k,v in A_S.items()}
U = {k:F(v) for k,v in U_S.items()}

# Import the complete printed Table XIII pair list. Its literals have four
# decimal places, so str(value) preserves the printed rational exactly.
sys.path.insert(0, str(ROOT))
from baseline.reproduce_baseline import R_A as _R_A
R = {(a,b):F(str(v)) for (a,b),v in _R_A.items()}

def fmt(x, places=18):
    if isinstance(x, F):
        d = Decimal(x.numerator) / Decimal(x.denominator)
    else:
        d = Decimal(str(x))
    q = Decimal(1).scaleb(-places)
    return format(d.quantize(q), 'f')

def inv_mat(M):
    n=len(M); Aaug=[list(row)+[F(int(i==j)) for j in range(n)] for i,row in enumerate(M)]
    for col in range(n):
        pivot=next((r for r in range(col,n) if Aaug[r][col]),None)
        if pivot is None: raise ValueError('singular matrix')
        Aaug[col],Aaug[pivot]=Aaug[pivot],Aaug[col]
        z=Aaug[col][col]; Aaug[col]=[v/z for v in Aaug[col]]
        for r in range(n):
            if r==col: continue
            z=Aaug[r][col]
            if z: Aaug[r]=[a-z*b for a,b in zip(Aaug[r],Aaug[col])]
    return [row[n:] for row in Aaug]

def matvec(M,v): return [sum(a*b for a,b in zip(row,v)) for row in M]
def dot(a,b): return sum(x*y for x,y in zip(a,b))

def cov(labels, scale=F(1)):
    n=len(labels); C=[[F(0) for _ in range(n)] for _ in range(n)]
    for i,a in enumerate(labels): C[i][i]=U[a]*U[a]*scale*scale
    for (a,b),r in R.items():
        if a in labels and b in labels:
            i,j=labels.index(a),labels.index(b)
            C[i][j]=C[j][i]=U[a]*U[b]*r*scale*scale
    return C

def contrast_value(row): return sum(c*A[k] for k,c in row.items())
def contrast_cov(r1,r2, C_labels=None, C=None):
    if C_labels is None: C_labels=list(A)
    if C is None: C=cov(C_labels)
    total=F(0)
    for i,a in enumerate(C_labels):
        ca=r1.get(a,F(0))
        if not ca: continue
        for j,b in enumerate(C_labels):
            cb=r2.get(b,F(0))
            if cb: total += ca*C[i][j]*cb
    return total

def stats_from_rows(rows, cov_matrix):
    y=[contrast_value(r) for r in rows]
    V=[[sum(ri.get(a,F(0))*cov_matrix[i][j]*rj.get(b,F(0))
          for i,a in enumerate(A) for j,b in enumerate(A)) for rj in rows] for ri in rows]
    W=inv_mat(V); one=[F(1)]*len(rows); Win=matvec(W,one)
    mu=dot(one,matvec(W,y))/dot(one,Win)
    d=[yi-mu for yi in y]; q=dot(d,matvec(W,d))
    return y,V,mu,q

def q_for_d(y,V):
    W=inv_mat(V); return dot(y,matvec(W,y))

def pval(q,df): return float(chi2.sf(float(q),df))
def row(**kwargs): return {k:F(v) for k,v in kwargs.items()}

def main():
    labels=list(A); C=cov(labels)
    groups={
      'A12_A23':[row(A12=1,A23=-1)],
      'A9_A22':[row(A9=1,A22=-1)],
      'A6_A7':[row(A6=1,A7=-1)],
      'A26_A27_A29':[row(A27=1,A26=-1),row(A29=1,A26=-1)],
    }
    group_out={}; all_old=[]
    for name,rows in groups.items():
        y=[contrast_value(r) for r in rows]
        V=[[contrast_cov(ri,rj,labels,C) for rj in rows] for ri in rows]
        q=q_for_d(y,V); df=len(rows)
        us=[]
        for i in range(len(rows)):
            vv=Decimal(V[i][i].numerator)/Decimal(V[i][i].denominator)
            us.append(format(vv.sqrt().quantize(Decimal('0.000000000000000001')),'f'))
        group_out[name]={
          'contrast_kHz':[fmt(v) for v in y], 'contrast_u_kHz':us,
          'chi2':float(q),'dof':df,'p':pval(q,df),
        }
        all_old += rows
    # Exact common-line pair values and contrasts (no binary subtraction).
    exact_diffs={
      'A12_minus_A23_kHz':fmt(A['A12']-A['A23']),
      'A9_minus_A22_kHz':fmt(A['A9']-A['A22']),
      'A6_minus_A7_kHz':fmt(A['A6']-A['A7']),
      'A26_minus_A27_kHz':fmt(A['A26']-A['A27']),
      'A26_minus_A29_kHz':fmt(A['A26']-A['A29']),
      'A27_minus_A29_kHz':fmt(A['A27']-A['A29']),
    }
    # Full old D matrix; this is the joint statistic with complete printed covariance.
    D_old=[row(A12=1,A23=-1),row(A9=1,A22=-1),row(A6=1,A7=-1),row(A27=1,A26=-1),row(A29=1,A26=-1)]
    y_old=[contrast_value(r) for r in D_old]
    V_old=[[contrast_cov(ri,rj,labels,C) for rj in D_old] for ri in D_old]
    q_old=q_for_d(y_old,V_old); df_old=len(D_old)
    # New 2S-8S: d8=A10-new, with the new measurement independent of old data.
    new8=F('770649350001.65'); u8=F('1.94')
    d8=A['A10']-new8
    r8=row(A10=1)
    cross=[contrast_cov(r,r8,labels,C) for r in D_old]
    v88=contrast_cov(r8,r8,labels,C)+u8*u8
    y_new=y_old+[d8]
    V_new=[r+[cross[i]] for i,r in enumerate(V_old)] + [cross+[v88]]
    q_new=q_for_d(y_new,V_new); q_inc=q_new-q_old
    q_marg=d8*d8/v88
    # Unknown covariance between A23 and the new 8S result. It enters d1,d8
    # with a plus sign. Scan rho=-1,0,+1 as a sensitivity only.
    sens=[]
    cov_a23_new=U['A23']*u8
    for rho in [F(-1),F(0),F(1)]:
        V= [r[:] for r in V_new]; V[0][-1] += rho*cov_a23_new; V[-1][0] += rho*cov_a23_new
        q=q_for_d(y_new,V); sens.append({'rho_A23_new':str(rho),'chi2':float(q),'increment':float(q-q_old),'p_df6':pval(q,6)})
    # Old 1.7 expansion only: scale old covariance and old-new cross terms,
    # leave the new measurement uncertainty unexpanded.
    scale=F(17,10)
    C17=cov(labels,scale)
    V17=[[contrast_cov(ri,rj,labels,C17) for rj in D_old] for ri in D_old]
    cross17=[contrast_cov(r,r8,labels,C17) for r in D_old]
    v8817=contrast_cov(r8,r8,labels,C17)+u8*u8
    Vnew17=[r+[cross17[i]] for i,r in enumerate(V17)]+[cross17+[v8817]]
    q_old17=q_for_d(y_old,V17); q_new17=q_for_d(y_new,Vnew17)
    # Exact A8 relation and full design calculation are in rational_design.py.
    v88_dec=Decimal(v88.numerator)/Decimal(v88.denominator)
    u88_fmt=format(v88_dec.sqrt().quantize(Decimal('0.000000000000000001')),'f')
    out={
      'generated_utc':datetime.now(timezone.utc).isoformat(),
      'numeric_policy':'all A frequencies, uncertainties, covariances and contrasts parsed as Fraction decimal strings; only chi-square tail calls use float',
      'exact_frequency_differences_kHz':exact_diffs,
      'groups':group_out,
      'joint_old':{'chi2':float(q_old),'dof':df_old,'p':pval(q_old,df_old),'contrast_kHz':[fmt(v) for v in y_old]},
      'new_2026_8S':{'difference_A10_minus_new_kHz':fmt(d8),'variance_kHz2':fmt(v88),'u_kHz':u88_fmt,'marginal_chi2':float(q_marg),'marginal_dof':1,'marginal_p':pval(q_marg,1),'conditional_joint_chi2':float(q_new),'conditional_increment':float(q_inc),'conditional_dof':6,'conditional_p':pval(q_new,6),'difference_covariance_with_old_d1_kHz2':fmt(cross[0]),'sensitivity_unknown_A23_new_covariance':sens},
      'expansion_1p7_old_only':{'old_chi2':float(q_old17),'old_p':pval(q_old17,5),'mixed_chi2':float(q_new17),'mixed_p':pval(q_new17,6),'new_uncertainty_unscaled':True},
      'limitations':['The Table XIII entries omitted by the report are set to zero only for this rounded-table audit.','The 2026 new measurement is treated independent except for the explicit unknown A23-new covariance sensitivity scan.','The 1.7 calculation scales old CODATA covariance only; it is not a nonlinear refit.'],
    }
    (OUT/'closure_result.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    (OUT/'closure_table.tsv').write_text('quantity\tvalue\n'+'\n'.join(f'{k}\t{v}' for k,v in exact_diffs.items())+'\n')
    print(json.dumps(out,indent=2,sort_keys=True))

if __name__=='__main__': main()
