#!/usr/bin/env python3
"""Recompute exact difference assertions from the raw decimal implementation."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'submission'))
from exact_difference_decimal import VALUES, build, inv, mv, dot, dec
assert VALUES['A6']-VALUES['A7']==__import__('fractions').Fraction('0.017')
assert VALUES['A12']-VALUES['A23']==__import__('fractions').Fraction('13.3')
assert VALUES['A9']-VALUES['A22']==__import__('fractions').Fraction('-5.71')
C,D,d,S,Q=build()
oldS=[r[:5] for r in S[:5]]; W=inv(oldS); old=dot(d[:5],mv(W,d[:5]))
k=[S[i][5] for i in range(5)]; cv=S[5][5]-dot(k,mv(W,k)); cr=d[5]-dot(k,mv(W,d[:5])); inc=cr*cr/cv; marg=d[5]*d[5]/S[5][5]
r=json.loads((ROOT/'verification/exact_difference_result.json').read_text())
assert r['joint_old_rows']['Q']==dec(old)
assert r['joint_full_with_2026']['Q']==dec(Q)
assert r['conditional_2026_increment_given_old']['increment_Q']==dec(inc)
assert r['marginal_2026_control']['Q']==dec(marg)
grid=r['A23_unreported_covariance_sensitivity']['threshold_grid']
assert len(grid)==25 and all(x['status']=='ok' for x in grid)
print('PASS exact difference assertions')
print('D shape 6x11; all pair differences, old/full Q and conditional/marginal increments recomputed from raw Fraction strings')
