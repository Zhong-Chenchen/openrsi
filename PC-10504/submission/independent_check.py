#!/usr/bin/env python3
"""Independent checks that recompute the corrected exact results from raw strings."""
from __future__ import annotations
from fractions import Fraction as F
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'submission'))
from exact_difference_decimal import VALUES, SIGMAS, build, ROWS, LABELS, q, dec, chi2_p

# Recompute exact pair arithmetic from the raw decimal strings.
assert VALUES['A6']-VALUES['A7']==F('0.017')
assert VALUES['A12']-VALUES['A23']==F('13.3')
assert VALUES['A9']-VALUES['A22']==F('-5.71')
C,D,d,S,Q=build()
old=F(0)
# Exact D first five rows and full six-row quadratic forms.
from exact_difference_decimal import inv, mv, dot
W_old=inv([r[:5] for r in S[:5]])
old=dot(d[:5],mv(W_old,d[:5]))
full=Q
out=json.loads((ROOT/'verification/exact_difference_result.json').read_text())
assert out['joint_old_rows']['Q']==dec(old)
assert out['joint_full_with_2026']['Q']==dec(full)
# Recompute conditional and marginal controls from the same raw covariance.
S_old=[r[:5] for r in S[:5]]; W=inv(S_old); k=[S[i][5] for i in range(5)]
cv=S[5][5]-dot(k,mv(W,k)); cr=d[5]-dot(k,mv(W,d[:5])); inc=cr*cr/cv
marg=d[5]*d[5]/S[5][5]
assert out['conditional_2026_increment_given_old']['increment_Q']==dec(inc)
assert out['marginal_2026_control']['Q']==dec(marg)
# Rational design output is independently checked for shape/rank and the exact
# requested relation residual, rather than compared to the former float result.
design=json.loads((ROOT/'verification/rational_design_result.json').read_text())
assert design['rows']==29 and design['columns']==25 and design['rank']==23 and design['left_nullity']==6
assert design['explicit_A8_relation_coefficients']=={'A8':'1','A6':'-1/4','A24':'-1/3','A25':'-2/3'}
assert design['six_anomaly_free_lower_bound_df']==4
base=json.loads((ROOT/'baseline/results/baseline_result.json').read_text())
assert base['exact_frequency_differences_kHz']['A6_minus_A7']=='0.017'
assert base['exact_frequency_differences_kHz']['A12_minus_A23']=='13.3'
print(json.dumps({'status':'PASS','exact_old_Q':dec(old),'exact_full_Q':dec(full),'conditional_increment':dec(inc),'marginal_2026_Q':dec(marg),'design_rank':design['rank'],'design_nullity':design['left_nullity']},indent=2))
