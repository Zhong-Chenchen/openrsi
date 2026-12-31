"""Audit saved data using identities not dependent on any fitted exponent."""
import json
from pathlib import Path
import numpy as np
from scipy import fft


def audit(path):
    z=np.load(path)
    p=json.loads(str(z['args']))
    t=z['time']; e=z['energy']; a=z['adv']; c=z['cubic']; glob=z['global_']; h=z['last_h']
    assert np.all(np.diff(t)>0) and all(np.isfinite(x).all() for x in (e,a,c,glob,h))
    assert np.min(e)>=-1e-14
    n=p['n']; kx=fft.fftfreq(n)[:,None]*n*2*np.pi/p['length']; ky=fft.rfftfreq(n)[None,:]*n*2*np.pi/p['length']
    divergence=float(np.max(np.abs(kx*h[0]+ky*h[1])))
    reality=float(np.max(np.abs(h[:,-1:-n//2:-1,0]-np.conj(h[:,1:n//2,0]))))
    conservation=float(np.max(np.abs(np.sum(a,axis=1))))
    cuberr=float(np.max(np.abs(c.sum(axis=1)-glob[:,1])))
    parseval=float(np.max(np.abs(e.sum(axis=1)-glob[:,0])))
    assert max(divergence,reality,conservation,cuberr,parseval)<1e-10
    return {'file':str(path),'samples':len(t),'divergence':divergence,
            'reality_error':reality,'advective_energy_error':conservation,
            'cubic_physical_space_error':cuberr,'parseval_error':parseval}


def main():
    files=['strong256-fixed','weak256-fixed','strong384-fixed','default2026',
           'strong256-timefine','reference8-strong','reference8-weak',
           'reference8-strong-extended','strong384-extended']
    for file in files:
        print(json.dumps(audit(Path('results')/(file+'.npz'))))
    print('PASS saved-data physical-space and Fourier-space identities')

if __name__=='__main__': main()
