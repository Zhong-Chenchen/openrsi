#!/usr/bin/env python3
"""Independent FH reconstruction and phase-envelope spot checks.

This verifier does not call forcing/triad.py or the phase scripts.  It rebuilds
the FH term from the 18 observed Fourier vectors, checks the real-field and
transversality constraints, tests the six-phase Laurent representation, and
performs an independent physical-space FFT RHS check on selected terminal
states.  It is a frozen-field kinematic check: no trajectory is reintegrated.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from scipy import fft


TARGETS = np.eye(3, dtype=int)


def vectors_for(kf):
    forced = kf * np.vstack((TARGETS, -TARGETS))
    partners = [target-p for target in TARGETS for p in forced if int(target @ p) == 0]
    return np.vstack((forced, partners))


def idx_map(vectors):
    return {tuple(map(int, p)): i for i,p in enumerate(vectors)}


def projector(v, k):
    k = np.asarray(k, float)
    return v - k * np.sum(v*k, axis=-1, keepdims=True) / np.dot(k,k)


def helical(v, p, sign):
    p = np.asarray(p, float)
    return (v + 1j*sign*np.cross(p/np.linalg.norm(p), v))/2


def fh_terms(vectors, coeff, kf):
    """Return ordered (axis, helicity, sign-p) terms, shape (12, targets, 3)."""
    im = idx_map(vectors)
    out = np.zeros((3, 2, 2, 3, 3), dtype=complex)
    for ti, k in enumerate(TARGETS):
        for axis, direction in enumerate(TARGETS):
            if ti == axis:
                continue
            for si, sign in enumerate((1, -1)):
                p = sign*kf*direction
                q = k-p
                up = coeff[im[tuple(p)]]
                uq = coeff[im[tuple(q)]]
                for hi, hs in enumerate((1, -1)):
                    uh = helical(up, p, hs)
                    out[axis,hi,si,ti] = projector(
                        -1j*((uh @ q)*uq + (uq @ p)*uh), k)
    # only four transverse axes per target are nonzero; keep the full fixed layout.
    return out


def flatten_terms(terms):
    # fixed phase order: +p h=+,- then -p h=+,- for axis 0,1,2.
    return np.transpose(terms, (2,0,1,3,4)).reshape(2,6,3,3)


def phase_terms(terms):
    flat = flatten_terms(terms)
    return flat[0].reshape(6,9), flat[1].reshape(6,9)


def phase_rotated(coeff, vectors, kf, theta):
    """Rotate +p helical amplitudes; enforce u_-p = conjugate(u_+p)."""
    out = coeff.copy()
    im = idx_map(vectors)
    for axis, direction in enumerate(TARGETS):
        ip = im[tuple(kf*direction)]
        iminus = im[tuple(-kf*direction)]
        up = coeff[ip]
        rot = np.zeros(3, complex)
        for hi, hs in enumerate((1,-1)):
            rot += np.exp(1j*theta[2*axis+hi]) * helical(up,kf*direction,hs)
        out[ip] = rot
        out[iminus] = rot.conj()
    return out


def independent_rhs_terminal(path):
    """Independent physical-space convolution against saved final_state."""
    z = np.load(path, allow_pickle=False)
    params = json.loads(str(z['parameters']))
    n, kf, nu, amp = int(params['n']), int(params['kf']), float(params['nu']), float(params['amp'])
    force = params['force']
    phase_axis = params.get('phase_axis')
    relative = params.get('relative_phase')
    if phase_axis is None:
        phase_axis = [relative if relative is not None else (0.0 if force == 'ABC' else np.pi/2)]*3
    q = np.rint(fft.fftfreq(n)*n).astype(int)
    k = np.stack(np.meshgrid(q,q,q,indexing='ij')).astype(float)
    k2 = np.sum(k*k,axis=0)
    mask = np.all(np.abs(k)<n/3,axis=0)
    mask[0,0,0] = False
    inv = np.divide(1.,k2,out=np.zeros_like(k2),where=k2!=0)
    def project(a):
        dot=np.sum(k*a,axis=0)*inv
        return (a-k*dot)*mask
    x0=2*np.pi*np.arange(n)/n
    x,y,zz=np.meshgrid(x0,x0,x0,indexing='ij')
    x=kf*x; y=kf*y; zz=kf*zz
    f=amp*np.stack((np.sin(zz+phase_axis[2])+np.cos(y),
                    np.sin(x+phase_axis[0])+np.cos(zz),
                    np.sin(y+phase_axis[1])+np.cos(x)))
    fhat=project(fft.fftn(f,axes=(-3,-2,-1),norm='forward',workers=1))
    a=z['final_state']
    u=fft.ifftn(a,axes=(-3,-2,-1),norm='forward',workers=1).real
    omega_hat=1j*np.stack((k[1]*a[2]-k[2]*a[1],
                            k[2]*a[0]-k[0]*a[2],
                            k[0]*a[1]-k[1]*a[0]))
    omega=fft.ifftn(omega_hat,axes=(-3,-2,-1),norm='forward',workers=1).real
    n_hat=project(fft.fftn(np.stack((u[1]*omega[2]-u[2]*omega[1],
                                     u[2]*omega[0]-u[0]*omega[2],
                                     u[0]*omega[1]-u[1]*omega[0])),
                           axes=(-3,-2,-1),norm='forward',workers=1))
    rhs=n_hat-nu*k2*a+fhat
    idx=tuple(TARGETS.T)
    err=float(np.max(np.abs(rhs[(slice(None),)+idx].T-z['duk'][-1])))
    return err


def harmonic_ceiling(terms13):
    """Triangle bound on sum of all Fourier coefficients of ||v(theta)||²."""
    # terms13 shape (13,9), first constant then z_j and z_j^-1.
    freq=np.vstack((np.zeros(6,dtype=int),np.eye(6,dtype=int),-np.eye(6,dtype=int)))
    co={}
    for i,fi in enumerate(freq):
        for j,fj in enumerate(freq):
            key=tuple((fi-fj).tolist())
            co[key]=co.get(key,0)+np.vdot(terms13[j],terms13[i])
    return float(sum(abs(x) for x in co.values()))


def load_rows(root):
    out=[]
    for folder in ('analysis-final-v1','analysis-continuation-final'):
        out.extend(json.loads((root/'equilibrium'/folder/'results.json').read_text()))
    return out


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=Path('.'))
    p.add_argument('--observed',type=Path,default=Path('verification/observed_modes'))
    p.add_argument('--seed',type=int,default=396003)
    p.add_argument('--json',type=Path,default=Path('verification/phase/direct-check.json'))
    args=p.parse_args()
    root=args.root.resolve(); observed=args.observed.resolve()
    rows=load_rows(root)
    rng=np.random.default_rng(args.seed)
    results=[]
    for row in rows:
        name=row['file']; run=np.load(root/'dns/runs'/name,allow_pickle=False)
        obs=np.load(observed/name,allow_pickle=False)
        times=run['time']; assert np.array_equal(times,obs['time'])
        vectors=obs['vectors']; coeffs=obs['coefficients']; kf=int(row['parameters']['kf'])
        assert np.array_equal(vectors,vectors_for(kf))
        assert np.max(np.abs(coeffs[:,:3]-coeffs[:,3:6].conj()))<1e-14
        trans=float(np.max(np.abs(np.einsum('vi,tvi->tv',vectors,coeffs))))
        assert trans<1e-12
        fh=np.zeros_like(run['groups'][:,:,4])
        max_recon=0.; max_phase=0.; max_triangle_violation=0.; phase_lb=[]
        mask=(times>=row['window'][0])&(times<row['window'][1])
        for ti in np.flatnonzero(mask):
            terms=fh_terms(vectors,coeffs[ti],kf)
            fhs=terms.sum(axis=(0,1,2))
            fh[ti]=fhs
            max_recon=max(max_recon,float(np.max(np.abs(fhs-run['groups'][ti,:,4]))))
            plus,minus=phase_terms(terms)
            base=run['duk'][ti]-fhs
            terms13=np.vstack((base.reshape(9),plus,minus))
            bound=harmonic_ceiling(terms13)
            ph=rng.uniform(-np.pi,np.pi,6); z=np.exp(1j*ph)
            candidate=(base.reshape(9)+np.einsum('ij,i->j',plus,z)+
                       np.einsum('ij,i->j',minus,z.conj())).reshape(3,3)
            max_triangle_violation=max(max_triangle_violation,float(np.sum(abs(candidate)**2)-bound))
            if ti==np.flatnonzero(mask)[0]:
                # Direct phase modification must equal the Laurent reconstruction.
                mod=phase_rotated(coeffs[ti],vectors,kf,ph)
                direct=fh_terms(vectors,mod,kf).sum(axis=(0,1,2))
                max_phase=max(max_phase,float(np.max(np.abs(direct-(
                    np.einsum('ij,i->j',plus,z).reshape(3,3)+
                    np.einsum('ij,i->j',minus,z.conj()).reshape(3,3))))))
            u2=float(np.sum(abs(run['uk'][ti])**2)); phase_lb.append((u2,bound))
        ratio_lb=float(np.sqrt(sum(u for u,b in phase_lb)/sum(b for u,b in phase_lb))/row['full']['total_tau_eq_fixed'])
        results.append({'name':name,'samples':int(mask.sum()),'max_fh_reconstruction_error':max_recon,
                        'max_phase_reconstruction_error':max_phase,
                        'max_triangle_bound_violation':max_triangle_violation,
                        'harmonic_ratio_lower_bound':ratio_lb})
    # Independent physical convolution on representative ABC/CBA/phase terminal states.
    terminals=['abc-k4-n40-fixed-t80.npz','cba-k4-n40-fixed-t80.npz','cba-mixedphase-k4-n24-t80.npz']
    rhs_errors={name:independent_rhs_terminal(root/'dns/runs'/name) for name in terminals}
    for e in rhs_errors.values(): assert e<1e-12
    assert max(x['max_fh_reconstruction_error'] for x in results)<1e-12
    assert max(x['max_phase_reconstruction_error'] for x in results)<1e-12
    assert max(x['max_triangle_bound_violation'] for x in results)<1e-10
    out={'algorithm':'independent direct Fourier FH reconstruction, phase mutation and terminal physical-space FFT check',
         'seed':args.seed,'results':results,'terminal_rhs_errors':rhs_errors}
    args.json.parent.mkdir(parents=True,exist_ok=True); args.json.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2)); print('DIRECT FOURIER / PHASE / PHYSICAL FFT CHECKS PASS')


if __name__=='__main__': main()
