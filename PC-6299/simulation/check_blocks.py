#!/usr/bin/env python3
"""Check exact finite-cell observable identities on paired block outputs."""
import sys
import numpy as np
from scipy.special import j1

p=sys.argv[1]
energy=np.genfromtxt(p+'_energy.csv',delimiter=',',names=True)
g=np.genfromtxt(p+'_g.csv',delimiter=',',names=True)
sk=np.genfromtxt(p+'_sk.csv',delimiter=',',names=True)
joint=np.genfromtxt(p+'_joint.csv',delimiter=',',names=True)
for a in (energy,g,sk,joint):
    for k in a.dtype.names:
        assert np.all(np.isfinite(a[k])), (p,k)
assert np.all(g['g']>=0) and np.all(sk['S']>=0)
identity=np.max(abs(joint['S_density']-joint['S_pairs']))
drift=np.max(abs(energy['energy_drift']))
errors=[]
for row in np.atleast_1d(joint):
    h=g[g['block']==row['block']]
    r0,r1=h['r_low'],h['r_high']; k=row['k']
    binned=2/k*np.sum(h['g']*(r1*j1(k*r1)-r0*j1(k*r0))) # n=1/pi
    errors.append(abs(binned-row['disk_J0_pairs']))
print(f'paired blocks: S identity max error={identity:.3g}, '
      f'disk-bin J0 error={max(errors):.3g}, energy drift={drift:.3g}')
assert identity<1e-10
assert drift<1e-7
assert max(errors)<0.02  # tolerance allows 0.05-a-wide pair bins to k=5
print('PASS: paired finite-cell observable checks')
