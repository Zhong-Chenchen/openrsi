#!/usr/bin/env python3
"""Separate-rung GLS baseline for comparison with arXiv:2610.31181v2."""
import argparse, json
from pathlib import Path
import numpy as np
from intercept_replay import (C_KMS, MANTICORE_HOST, MANTICORE_VPEC,
                              dl_flat_lcdm, read_cov, read_table)
p=argparse.ArgumentParser(); p.add_argument('--data',type=Path,required=True); p.add_argument('--cov',type=Path,required=True); p.add_argument('--out',type=Path,required=True); a=p.parse_args()
t,_=read_table(a.data); n,C=read_cov(a.cov)
if n!=len(t['CID']): raise ValueError('dimension mismatch')
def fit(idx,z):
    y=t['m_b_corr'][idx]-5*np.log10(dl_flat_lcdm(z,t['zHEL'][idx])); o=np.ones(len(idx)); q=np.linalg.solve(C[np.ix_(idx,idx)],o)
    est=float(q@y/(q@o)); se=float(np.sqrt(1/(q@o))); const=5*np.log10(C_KMS/67.36)+25
    return {'n_rows':len(idx),'intercept':est,'sigma':se,'MB_at_H0_67_36':float(est-const)}
cal=np.flatnonzero(t['IS_CALIBRATOR']==1); flow=np.flatnonzero(t['USED_IN_SH0ES_HF']==1)
matched=np.array([i for i in cal if str(t['CID'][i]) in MANTICORE_HOST]); seen=set(); first=[]
for i in matched:
    host=MANTICORE_HOST[str(t['CID'][i])]
    if host not in seen: first.append(i); seen.add(host)
first=np.array(first)
def manticore(idx):
    vel=np.array([MANTICORE_VPEC[str(t['CID'][i])] for i in idx]); return (1+t['zCMB'][idx])/(1+vel/C_KMS)-1
no_duplicate=np.array([i for i in cal if str(t['CID'][i])!='2005df_ANU'])
out={'omega_m':0.3153,'H0_for_MB':67.36,'calibrator_all_release_zHD':fit(cal,t['zHD'][cal]),
     'calibrator_exclude_2005df_ANU_release_zHD':fit(no_duplicate,t['zHD'][no_duplicate]),
     'calibrator_matched_all_Manticore':fit(matched,manticore(matched)),
     'calibrator_first_row_per_host_Manticore':fit(first,manticore(first)),
     'flow_release_zHD':fit(flow,t['zHD'][flow]),
     'limitation':'Separate-rung fixed-parameter GLS; not the paper posterior or the joint covariance contrast.'}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
