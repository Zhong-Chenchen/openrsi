#!/usr/bin/env python3
"""Compare independently saved matched ABC trajectories at two step sizes."""
import json
import numpy as np

coarse=np.load('dns/runs/abc-k4-n24-t80.npz',allow_pickle=False)
fine=np.load('dns/runs/abc-k4-n24-dt002-t20.npz',allow_pickle=False)
ct,ft=coarse['time'],fine['time']
idx=np.searchsorted(ct,ft)
assert np.allclose(ct[idx],ft,atol=1e-12,rtol=0)
def relative(a,b):
    return float(np.linalg.norm(a-b)/np.linalg.norm(b))
out={'times':[float(ft[0]),float(ft[-1])], 'samples':len(ft), 'coarse_dt':0.04,
     'fine_dt':0.02,
     'target_mode_window_relative_L2':relative(coarse['uk'][idx],fine['uk']),
     'target_rhs_window_relative_L2':relative(coarse['duk'][idx],fine['duk']),
     'energy_window_relative_L2':relative(coarse['measures'][idx,0],fine['measures'][:,0]),
     'low_energy_window_relative_L2':relative(coarse['measures'][idx,5],fine['measures'][:,5]),
     'target_mode_endpoint_relative_L2':relative(coarse['uk'][idx[-1]],fine['uk'][-1]),
     'energy_endpoint_absolute_difference':float(abs(coarse['measures'][idx[-1],0]-fine['measures'][-1,0]))}
print(json.dumps(out,indent=2,sort_keys=True))
