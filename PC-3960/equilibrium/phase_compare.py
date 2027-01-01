#!/usr/bin/env python3
"""Audit matched CBA and mixed-phase six-mode forcing and initial field."""
import importlib.util
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
spec=importlib.util.spec_from_file_location('pc3960_dns',Path('dns/solver.py'))
solver=importlib.util.module_from_spec(spec); spec.loader.exec_module(solver)

a=solver.NSE(24,4,0.025,0.32,'CBA')
b=solver.NSE(24,4,0.025,0.32,'CBA',phase_axis=[np.pi/2,np.pi/2,-np.pi/2])
modal=[]
for j in range(3):
    for sign in (-1,1):
        k=np.eye(3,dtype=int)[j]*4*sign
        ix=tuple(k % 24)
        f=a.f[(slice(None),)+ix]; g=b.f[(slice(None),)+ix]
        helicity=lambda v: float(np.real(np.vdot(v,1j*np.cross(k,v)))/2)
        # Translation can only multiply this complete vector by a scalar phase.
        best=np.vdot(f,g)/np.vdot(f,f)
        residual=np.linalg.norm(g-best*f)/np.linalg.norm(g)
        modal.append({'k':k.tolist(),'energy_standard':float(np.vdot(f,f).real/2),
                      'energy_mixed':float(np.vdot(g,g).real/2),
                      'helicity_standard':helicity(f),'helicity_mixed':helicity(g),
                      'best_scalar_translation_residual':float(residual)})
ua=a.initial(3960,0.6); ub=b.initial(3960,0.6)
out={'forcing_energy_standard':float(np.sum(abs(a.f)**2)/2),
     'forcing_energy_mixed':float(np.sum(abs(b.f)**2)/2),
     'forcing_helicity_standard':float(np.real(np.vdot(a.f,a.curl(a.f)))/2),
     'forcing_helicity_mixed':float(np.real(np.vdot(b.f,b.curl(b.f)))/2),
     'initial_field_max_difference':float(np.max(abs(ua-ub))),'modes':modal}
print(json.dumps(out,indent=2,sort_keys=True))
assert abs(out['forcing_energy_standard']-out['forcing_energy_mixed']) < 1e-12
assert abs(out['forcing_helicity_standard']) < 1e-12
assert abs(out['forcing_helicity_mixed']) < 1e-12
assert out['initial_field_max_difference'] == 0
assert max(abs(x['energy_standard']-x['energy_mixed']) for x in modal) < 1e-12
assert max(abs(x['helicity_standard']-x['helicity_mixed']) for x in modal) < 1e-12
assert max(x['best_scalar_translation_residual'] for x in modal) > .99
