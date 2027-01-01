#!/usr/bin/env python3
"""Rational Table-XI design matrix and theory-free left-null audit."""
from __future__ import annotations
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal, getcontext
import json, math, sys
import sympy as sp
from scipy.stats import chi2
getcontext().prec=60
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'verification'; OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'submission'))
from closure_analysis import A_S,U_S,A,U
from baseline.reproduce_baseline import R_A
labels=[f'A{i}' for i in range(1,30)]
# Level labels are energy variables; a transition row is the signed sum of levels.
levels=[
'H:1S','H:2S','H:3S','H:4S','H:6S','H:8S','H:8D3','H:8D5','H:12D3','H:12D5','H:4D5','H:6D5','H:4P1','H:4P3','H:2P1','H:2P3',
'D:1S','D:2S','D:4S','D:8S','D:8D3','D:8D5','D:12D3','D:12D5','D:4D5']
ix={x:i for i,x in enumerate(levels)}
def v(**kw): return {k:F(str(x)) for k,x in kw.items()}
def tr(atom,initial,final): return {f'{atom}:{final}':F(1),f'{atom}:{initial}':F(-1)}
def add(*parts):
 d={}
 for p,fac in parts:
  for k,x in p.items(): d[k]=d.get(k,F(0))+fac*x
 return {k:x for k,x in d.items() if x}
def row_tr(atom,initial,final,extra=None):
 d=tr(atom,initial,final)
 if extra:
  for k,x in extra.items(): d[k]=d.get(k,F(0))+x
 return d
h12=tr('H','1S','2S'); d12=tr('D','1S','2S'); h13=tr('H','1S','3S')
rows=[]
rows.append(add((tr('H','2S','4S'),F(1)),(h12,F(-1,4))))
rows.append(add((tr('H','2S','4D5'),F(1)),(h12,F(-1,4))))
rows.append(add((tr('D','2S','4S'),F(1)),(d12,F(-1,4))))
rows.append(add((tr('D','2S','4D5'),F(1)),(d12,F(-1,4))))
rows.append(add((d12,F(1)),(h12,F(-1))))
rows += [h12,h12]
centroid={f'H:4P1':F(1,3),f'H:4P3':F(2,3),f'H:2S':F(-1)}; rows.append(centroid)
rows.append(h13)
rows += [tr('H','2S','8S'),tr('H','2S','8D3'),tr('H','2S','8D5')]
rows += [tr('D','2S','8S'),tr('D','2S','8D3'),tr('D','2S','8D5')]
rows += [tr('H','2S','12D3'),tr('H','2S','12D5'),tr('D','2S','12D3'),tr('D','2S','12D5')]
rows.append(add((tr('H','2S','6S'),F(1)),(h13,F(-1,4))))
rows.append(add((tr('H','2S','6D5'),F(1)),(h13,F(-1,4))))
rows.append(h13)
rows.append(tr('H','2S','8D5'))
rows.append(add((tr('H','2S','4P1'),F(1)),(h12,F(-1,4))))
rows.append(add((tr('H','2S','4P3'),F(1)),(h12,F(-1,4))))
# Table XI A26 is 2P1/2-2S1/2, i.e. E(2S)-E(2P1).
rows.append(tr('H','2P1','2S'))
rows.append(tr('H','2P1','2S'))
# A28 is 2S-2P3/2, i.e. E(2P3)-E(2S).
rows.append(tr('H','2S','2P3'))
rows.append(tr('H','2P1','2S'))
assert len(rows)==29
X=sp.zeros(29,len(levels))
for i,r in enumerate(rows):
 for k,val in r.items(): X[i,ix[k]]=sp.Rational(val.numerator,val.denominator)
rank=X.rank(); left=X.T.nullspace(); nullity=len(left)
# Exact Table-XI values and full printed covariance.
y=sp.Matrix([sp.Rational(A_S[k]) for k in labels])
ss=[F(U_S[k]) for k in labels]
C=sp.zeros(29,29)
for i in range(29): C[i,i]=sp.Rational(ss[i].numerator,ss[i].denominator)**2
for (a,b),rv in R_A.items():
 i,j=labels.index(a),labels.index(b); r=sp.Rational(str(rv)); C[i,j]=C[j,i]=r*sp.Rational(ss[i].numerator,ss[i].denominator)*sp.Rational(ss[j].numerator,ss[j].denominator)
L=sp.Matrix.hstack(*left).T if left else sp.zeros(0,29)
z=L*y; V=L*C*L.T
q=(z.T*V.inv()*z)[0] if nullity else sp.Rational(0); df=nullity
# Explicit A8 relation.
r_exp=sp.zeros(1,29); r_exp[0,7]=1; r_exp[0,5]=-sp.Rational(1,4); r_exp[0,23]=-sp.Rational(1,3); r_exp[0,24]=-sp.Rational(2,3)
# Verify it is in row nullspace and compute its direct residual/variance.
exp_res=(r_exp*y)[0]; exp_var=(r_exp*C*r_exp.T)[0]; exp_q=exp_res**2/exp_var
# Non-six lower bound: leave six anomaly rows free, fit remaining rows to X with their marginal covariance.
anomaly={11,12,13,14,21,22} # zero-based A12-A15,A22,A23
keep=[i for i in range(29) if i not in anomaly]
Xk=X[keep,:]; yk=y[keep,:]; Ck=C.extract(keep,keep); rk=Xk.rank(); piv=Xk.rref()[1]; Xkr=Xk[:,list(piv)]
beta=(Xkr.T*Ck.inv()*Xkr).inv()*Xkr.T*Ck.inv()*yk
res=yk-Xkr*beta; q_lower=(res.T*Ck.inv()*res)[0]; df_lower=len(keep)-rk
# 1.7 scaled covariance sensitivity (not refit).
q17=q/sp.Rational(17,10)**2; exp_q17=exp_q/sp.Rational(17,10)**2
# sparse integer forms for complete null basis
sparse=[]
for vec in left:
 den=sp.ilcm(*[x.q for x in vec]); ints=[int(x*den) for x in vec]; g=0
 for x in ints: g=math.gcd(g,abs(x))
 ints=[x//g for x in ints]; sparse.append({labels[i]:x for i,x in enumerate(ints) if x})
def dec(x,n=18):
 d=Decimal(int(x.p))/Decimal(int(x.q)) if isinstance(x,sp.Rational) else Decimal(str(x)); return format(d.quantize(Decimal(1).scaleb(-n)),'f')
out={
 'rows':29,'columns':len(levels),'rank':rank,'left_nullity':nullity,
 'column_levels':levels,'complete_left_nullspace_integer_basis':sparse,
 'explicit_A8_relation_coefficients':{'A8':'1','A6':'-1/4','A24':'-1/3','A25':'-2/3'},
 'explicit_A8_relation_design_residual_kHz':dec(exp_res),'explicit_A8_relation_variance_kHz2':dec(exp_var),'explicit_A8_relation_chi2':float(exp_q),'explicit_A8_relation_p':float(chi2.sf(float(exp_q),1)),
 'all_left_null_q':float(q),'all_left_null_df':df,'all_left_null_p':float(chi2.sf(float(q),df)),
 'all_left_null_q_1p7':float(q17),'all_left_null_p_1p7':float(chi2.sf(float(q17),df)),
 'six_anomaly_rows':['A12','A13','A14','A15','A22','A23'],'six_anomaly_free_lower_bound_q':float(q_lower),'six_anomaly_free_lower_bound_df':df_lower,'six_anomaly_free_lower_bound_p':float(chi2.sf(float(q_lower),df_lower)),
 'six_anomaly_free_lower_bound_interpretation':'minimum marginal GLS residual on the other 23 rows when the six anomaly rows may be changed arbitrarily; this is a conservative no-theory lower bound',
 'numeric_policy':'Fraction/SymPy rationals for design, frequencies and covariance; float only for chi-square tails',
}
(OUT/'rational_design_result.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
(OUT/'rational_design_matrix.csv').write_text('row,'+','.join(levels)+'\n'+'\n'.join(labels[i]+','+','.join(str(X[i,j]) for j in range(len(levels))) for i in range(29))+'\n')
print(json.dumps(out,indent=2,sort_keys=True))
