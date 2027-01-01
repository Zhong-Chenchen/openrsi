#!/usr/bin/env python3
"""Independent physical-space/triad audit of the DNS implementation."""
import json
import importlib.util
import sys
from pathlib import Path
import numpy as np
from scipy import fft

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
spec = importlib.util.spec_from_file_location(
    'pc3960_dns_solver', Path(__file__).resolve().parents[1]/'dns'/'solver.py')
solver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solver)
NSE = solver.NSE


def physical(a):
    return fft.ifftn(a, axes=(-3,-2,-1), norm='forward', workers=1)


def direct_triads(u, target):
    n = u.shape[1]
    k = np.asarray(target, dtype=int)
    nlo, nhi = -(int(np.ceil(n/3))-1), int(np.ceil(n/3))-1
    x = np.arange(nlo,nhi+1)
    p = np.stack(np.meshgrid(x,x,x,indexing='ij'),-1).reshape(-1,3)
    q = k-p
    valid = np.all((q >= nlo) & (q <= nhi),axis=1)
    p,q = p[valid],q[valid]
    up = u[:, p[:,0] % n, p[:,1] % n, p[:,2] % n].T
    uq = u[:, q[:,0] % n, q[:,1] % n, q[:,2] % n].T
    # Incompressibility permits k dot u(p) in place of q dot u(p).
    tmp = np.sum((up@k)[:,None]*uq,axis=0)
    return -1j*(tmp-k*np.dot(k,tmp)/np.dot(k,k))


def advance(m, a, dt, T):
    a = a.copy()
    steps = round(T/dt)
    assert abs(steps*dt-T) < 1e-12
    for _ in range(steps):
        a = m.step(a, dt)
    return a


def main():
    m = NSE(24, 4, 0.025, 0.32, 'ABC')
    # The pilot snapshot is an input; this test never modifies it.
    a = np.load('dns/runs/pilot-abc.npz', allow_pickle=False)['final_state']
    obs, _, _, _ = m.measure(a)
    u, omega, forcing = physical(a), physical(m.curl(a)), physical(m.f)
    e_phys = np.mean(np.sum(u.real*u.real, axis=0))/2
    h_phys = np.mean(np.sum(u.real*omega.real, axis=0))/2
    injection_phys = np.mean(np.sum(u.real*forcing.real, axis=0))
    diss_phys = 0.
    for j in range(3):
        g = physical(1j*m.k[j]*a).real
        diss_phys += m.nu*np.mean(np.sum(g*g,axis=0))
    nl = m.nl(a)
    d = m.rhs(a)
    dE = np.real(np.vdot(a,d))
    dH = np.real(np.vdot(m.curl(a),d))
    nonlinear_work = np.real(np.vdot(a,nl))
    nonlinear_helicity = np.real(np.vdot(m.curl(a),nl))
    injection_h = np.real(np.vdot(m.curl(a),m.f))
    diss_h = m.nu*np.real(np.vdot(m.curl(a),m.k2*a))
    targets = [[1,0,0], [0,1,0], [0,0,1], [4,0,0], [7,7,7], [7,-7,6]]
    triads = {}
    for t in targets:
        exact = direct_triads(a,t)
        observed = nl[:, t[0]%m.n, t[1]%m.n, t[2]%m.n]
        triads[str(t)] = {'direct_norm':float(np.linalg.norm(exact)),
                           'absolute_error':float(np.linalg.norm(exact-observed))}
    T = 0.4
    dts = [0.08, 0.04, 0.02, 0.01]
    ref_dt = 0.0025
    reference = advance(m,a,ref_dt,T)
    errors = []
    for dt in dts:
        state = advance(m,a,dt,T)
        errors.append(float(np.linalg.norm(state-reference)/np.linalg.norm(reference)))
    result = {
        'n':m.n, 'kf':m.kf, 'nu':m.nu, 'amplitude':m.amp,
        'physical_vs_spectral': {'energy_phys':e_phys, 'energy_spec':obs[0],
            'helicity_phys':h_phys, 'helicity_spec':obs[1],
            'injection_phys':injection_phys, 'injection_spec':obs[2],
            'dissipation_phys':diss_phys, 'dissipation_spec':obs[3],
            'u_imag_max':float(np.max(abs(u.imag)))},
        'budgets': {'dE_direct':dE,'dE_injection_minus_diss':obs[2]-obs[3],
            'energy_residual':dE-(obs[2]-obs[3]), 'nonlinear_energy_work':nonlinear_work,
            'dH_direct':dH, 'dH_injection_minus_diss':injection_h-diss_h,
            'helicity_residual':dH-(injection_h-diss_h),
            'nonlinear_helicity_work':nonlinear_helicity},
        'triads':triads, 'time_convergence': {'T':T, 'dt':dts,
            'reference_dt':ref_dt, 'relative_L2_errors':errors,
            'error_ratios':[errors[i]/errors[i+1] for i in range(len(errors)-1)]}}
    print(json.dumps(result,indent=2,sort_keys=True))
    assert max(x['absolute_error'] for x in triads.values()) < 1e-12
    assert abs(dE-(obs[2]-obs[3])) < 1e-12
    assert abs(dH-(injection_h-diss_h)) < 1e-11
    assert abs(e_phys-obs[0]) < 1e-12
    assert abs(h_phys-obs[1]) < 1e-12
    assert abs(injection_phys-obs[2]) < 1e-12
    assert abs(diss_phys-obs[3]) < 1e-12
    assert errors[2] < 1e-5 and min(result['time_convergence']['error_ratios'][:2]) > 10


if __name__ == '__main__':
    main()
