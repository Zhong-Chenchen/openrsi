#!/usr/bin/env python3
"""Cross-check independent deletion, GLS and host-pressure replays."""
import argparse
import json
import math
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--deletion',type=Path,required=True)
p.add_argument('--intercept',type=Path,required=True)
p.add_argument('--pressure',type=Path,required=True)
p.add_argument('--published',type=Path)
a=p.parse_args()
d=json.loads(a.deletion.read_text()); g=json.loads(a.intercept.read_text())['diagnostics']; h=json.loads(a.pressure.read_text())
def near(x,y,tol=1e-10):
    if not math.isclose(x,y,rel_tol=0,abs_tol=tol):
        raise AssertionError(f'{x} != {y} (tolerance {tol})')
for j,key in [('zHD','matched35_zHD_same_HF'),('Manticore_HF_zHD','matched35_Manticore_HF_zHD')]:
    a1=d['summary']['0']['scenarios'][j]['min']; a2=g[key]['delta_cal_minus_hf']; near(a1,a2)
near(d['summary']['3']['scenarios']['Manticore_HF_zHD']['fixed'],g['manticore_leaveout_three_hosts_HF_zHD']['delta_cal_minus_hf'])
near(d['summary']['0']['scenarios']['Manticore_HF_zHD']['min'],h['central_gls']['sn_row_zcmb'])
near(d['summary']['0']['scenarios']['Manticore_D1_cz_HF_zHD']['min'],h['central_gls']['shared_D1_host_zcmb'])
near(d['se_full'],h['gls_sigma_from_full_release_covariance'])
assert [d['summary'][str(i)]['n'] for i in range(4)]==[1,35,595,6545]
m=d['summary']['3']['scenarios']['Manticore_HF_zHD']; c=d['summary']['3']['scenarios']['C15_HF_zHD']
assert m['below_2sd']==46 and m['in_every_below_2sd_set']==['N4536'] and m['nonpositive']==0 and m['delta_rank']==10
assert c['below_2sd']==6 and c['in_every_below_2sd_set']==['N4424','N4536']
assert d['n_direct']==17 and d['max_abs_error']<1e-10
assert h['sample']['calibrator_lightcurve_rows']==73 and h['sample']['hf_rows']==277 and h['sample']['hosts']==35
assert h['sample']['hf_redshift']=='release zHD' and len(h['velocity_pressure'])==12
assert all(x['accepted']==20000 and math.isfinite(x['summary']['q025']) for x in h['velocity_pressure'])
assert h['naive_velocity_variance_subtraction']['negative_calibrator_diagonals']==61
if a.published:
    b=json.loads(a.published.read_text())
    near(b['calibrator_all_release_zHD']['intercept'],24.0173945493102)
    near(b['calibrator_matched_all_Manticore']['intercept'],23.935442552050745)
    near(b['flow_release_zHD']['intercept'],23.805770836578294)
    assert b['calibrator_first_row_per_host_Manticore']['n_rows']==35
    print('PASS: separate-rung published-scale baseline and first-row host count')
print('PASS: same-flow baseline and named deletion agree between independent GLS implementations')
print('PASS: host-shared velocity central values agree with both redshift inputs')
print('PASS: 1, 35, 595 and 6545 subsets; Manticore and C15 counts; 17 direct checks')
print('PASS: 12 host-shared velocity pressure cases; 61 negative naive variance subtractions')
print('NOTE: velocity and selection pressure outputs are not calibrated posteriors')
