"""Finite-difference a uniform flock with a transverse Fourier perturbation."""
import json
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ttsh import TTSH
from independent import independent_rhs


def main():
    m=TTSH(n=32,length=2*np.pi,alpha=-2,beta=.5,lam=3.5,g0=.045,
           g2=.045**3,dt=.004,workers=1)
    uniform=np.sqrt(-m.alpha/m.beta)
    h=np.zeros((2,m.n,m.n//2+1),complex);h[0,0,0]=uniform
    wave=np.array([3.,4.]);perp=np.array([-4.,3.])/5
    eps=1e-6
    h[:,3,4]=eps*perp/2
    got=np.dot(perp,independent_rhs(h,m)[:,3,4])/(eps/2)
    exact=(-1j*m.lam*uniform*wave[0]+m.g0*np.dot(wave,wave)
           -m.g2*np.dot(wave,wave)**2-2*m.beta*(uniform*perp[0])**2)
    report={'uniform_u':[uniform,0], 'wavevector':wave.tolist(),
            'measured_eigenvalue':[float(got.real),float(got.imag)],
            'predicted_eigenvalue':[float(exact.real),float(exact.imag)],
            'abs_error':float(abs(got-exact)),
            'comoving_imaginary_part':float((got+1j*m.lam*uniform*wave[0]).imag)}
    print(json.dumps(report,indent=2))
    assert abs(got-exact)<1e-9
    print('PASS linearized uniform-flock mode and comoving frequency')


if __name__=='__main__':
    main()
