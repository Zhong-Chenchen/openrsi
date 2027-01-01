#!/usr/bin/env python3
"""Matched initial condition N24/N32 comparison of saved target modes."""
import json
import numpy as np

all_results=json.load(open('equilibrium/analysis-v3/results.json'))
index={x['file']:x for x in all_results}
for force in ('abc','cba'):
    names=[f'{force}-k4-n24-t80.npz',f'{force}-k4-n32-t80.npz']
    a,b=[np.load('dns/runs/'+f,allow_pickle=False) for f in names]
    if not np.array_equal(a['time'],b['time']):
        raise ValueError('diagnostic times differ')
    summary=[]
    for name in names:
        result=index[name]['full']
        summary.append({k:result[k] for k in (
            'E_low','Kr_fixed','total_tau','total_tau_eq_fixed','total_tau_ratio_fixed',
            'total_normalized_tau','total_coherent_fraction','total_centered_tau',
            'kmax_eta_inscribed','edge_energy_fraction','energy_half_drift_relative',
            'low_energy_half_drift_relative','target_U_half_drift_relative')})
    ratios=[]
    for t in [0,10,20,40,60,80]:
        i=int(np.argmin(abs(a['time']-t)))
        ratios.append([float(a['time'][i]),float(np.linalg.norm(a['uk'][i]-b['uk'][i])
                                                /np.linalg.norm(a['uk'][i]))])
    window=(a['time']>=40)&(a['time']<80)
    relative=np.linalg.norm(a['uk'][window]-b['uk'][window])/np.linalg.norm(a['uk'][window])
    result={'force':force,'files':names,'summary':summary,
            'initial_target_max_abs_difference':float(np.max(abs(a['uk'][0]-b['uk'][0]))),
            'initial_E_H_injection_diss_difference':float(
                 np.max(abs(a['measures'][0,:7]-b['measures'][0,:7]))),
            'relative_target_L2_at_sampled_times':ratios,
            'relative_target_L2_over_window':float(relative)}
    print(json.dumps(result,sort_keys=True))
