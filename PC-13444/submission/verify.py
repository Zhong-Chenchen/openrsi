#!/usr/bin/env python3
"""Check rotation invariance and the angular-momentum maximization."""
import numpy as np
import healpy as hp
from scipy.linalg import expm
from analysis import OPS, axes, sqo, vecalm

rng = np.random.default_rng(8427)
a = np.zeros(hp.Alm.getsize(3), dtype=complex)
for ell in (2, 3):
    a[hp.Alm.getidx(3, ell, 0)] = rng.normal()
    for m in range(1, ell+1):
        a[hp.Alm.getidx(3, ell, m)] = (rng.normal()+1j*rng.normal())/np.sqrt(2)

rotation_axis = np.array([1., 2., -3.]) / np.sqrt(14.)
rotated = a.copy()
for ell in (2, 3):
    op = np.einsum('i,ijk->jk', rotation_axis, OPS[ell])
    v = expm(-0.743j*op) @ vecalm(a, ell)
    for m in range(ell+1):
        rotated[hp.Alm.getidx(3, ell, m)] = v[ell+m]
print('rotation invariance differences axis, SQO:', abs(axes(a)-axes(rotated)), abs(sqo(a)-sqo(rotated)))
assert abs(axes(a)-axes(rotated)) < 1e-12
assert abs(sqo(a)-sqo(rotated)) < 1e-12

# Direct evaluation of <(n.J)^2> at random directions, compared with the exact tensor maximum.
directions = rng.normal(size=(500000, 3))
directions /= np.linalg.norm(directions, axis=1)[:,None]
for ell in (2,3):
    v = vecalm(a, ell)
    jv = np.einsum('ijk,k->ij', OPS[ell], v)
    powers = np.sum(abs(directions @ jv)**2, axis=1)
    tensor = np.real(jv.conj() @ jv.T)
    maximum = np.linalg.eigvalsh(tensor)[-1]
    relative_gap = (maximum - np.max(powers))/maximum
    print(f'ell={ell} grid/max relative gap={relative_gap:.10f}')
    assert 0 <= relative_gap < 2e-5
