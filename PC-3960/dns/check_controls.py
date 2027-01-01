#!/usr/bin/env python3
"""Recheck matched controls and energy budgets using saved derived data."""
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dns.solver import NSE


def load(name):
    return np.load(Path('dns/runs')/name, allow_pickle=False)


def relative(x, y):
    return float(np.linalg.norm(x-y)/np.linalg.norm(y))


def force_diagnostics(model):
    f=model.f
    e=0.5*np.sum(abs(f)**2)
    h=0.5*np.vdot(f,model.curl(f)).real
    # Individual wavevector energy and helicity, avoiding any phase sensitivity.
    wk=0.5*np.sum(abs(f)**2,axis=0)
    hk=0.5*np.sum(np.conj(f)*model.curl(f),axis=0).real
    return float(e),float(h),wk,hk


def main():
    a=load('pilot-triad.npz'); b=load('pilot-shift.npz')
    phase=np.exp(1j*np.array([.17,-.23,.31]))
    translation={
        'measure_max_abs':float(np.max(abs(a['measures']-b['measures']))),
        'velocity_max_abs':float(np.max(abs(a['uk']*phase[None,:,None]-b['uk']))),
        'rhs_max_abs':float(np.max(abs(a['duk']*phase[None,:,None]-b['duk']))),
        'group_max_abs':float(np.max(abs(a['groups']*phase[None,:,None,None]-b['groups']))),
    }
    assert max(translation.values())<1e-12

    n40=load('pilot-n40-integer.npz')
    grid_initial={
        'low_energy_abs_difference':float(abs(a['measures'][0,5]-n40['measures'][0,5])),
        'low_helicity_abs_difference':float(abs(a['measures'][0,6]-n40['measures'][0,6])),
        'target_velocity_max_abs_difference':float(np.max(abs(a['uk'][0]-n40['uk'][0]))),
        'target_rhs_max_abs_difference':float(np.max(abs(a['duk'][0]-n40['duk'][0]))),
    }
    assert max(grid_initial.values())<1e-12

    coarse=load('abc-k4-n24-t80.npz'); fine=load('abc-k4-n24-dt002-t20.npz')
    n=len(fine['time'])
    assert np.max(abs(coarse['time'][:n]-fine['time']))<1e-12
    dt={key+'_relative_l2':relative(coarse[key][:n],fine[key])
        for key in ('uk','duk','groups')}
    dt['final_energy_relative']=float(abs(coarse['measures'][n-1,0]-fine['measures'][-1,0])/
                                      fine['measures'][-1,0])
    assert max(dt.values()) < 1e-3

    standard=NSE(24,4,.025,.32,'CBA')
    modified=NSE(24,4,.025,.32,'CBA',phase_axis=[np.pi/2,np.pi/2,-np.pi/2])
    e0,h0,w0,hk0=force_diagnostics(standard)
    e1,h1,w1,hk1=force_diagnostics(modified)
    phase_match={'energy_standard':e0,'energy_mixed':e1,'helicity_standard':h0,
                 'helicity_mixed':h1,'modal_energy_max_abs_difference':float(np.max(abs(w0-w1))),
                 'modal_helicity_max_abs_difference':float(np.max(abs(hk0-hk1))),
                 'field_difference_l2':float(np.linalg.norm(standard.f-modified.f))}
    assert abs(e0-e1)<1e-12 and abs(h0-h1)<1e-12
    assert phase_match['modal_energy_max_abs_difference']<1e-12
    assert phase_match['modal_helicity_max_abs_difference']<1e-12
    assert phase_match['field_difference_l2']>0.1
    z=load('cba-k4-n24-t80.npz'); z2=load('cba-mixedphase-k4-n24-t80.npz')
    phase_match['initial_target_max_abs_difference']=float(np.max(abs(z['uk'][0]-z2['uk'][0])))
    assert phase_match['initial_target_max_abs_difference']<1e-14

    budgets={}
    for path in sorted(Path('dns/runs').glob('*-t80.npz')):
        z=np.load(path,allow_pickle=False); t=z['time']; m=z['measures']
        inp=np.trapezoid(m[:,2],t); diss=np.trapezoid(m[:,3],t)
        residual=(m[-1,0]-m[0,0])-(inp-diss)
        budgets[path.name]={'delta_energy':float(m[-1,0]-m[0,0]),
                            'integrated_input':float(inp),'integrated_dissipation':float(diss),
                            'trapezoid_residual':float(residual),
                            'relative_to_integrated_input':float(abs(residual)/abs(inp))}
        assert abs(residual)/abs(inp)<0.01
    print(json.dumps({'translation_control':translation,'matched_integer_grid_initial':grid_initial,
                      'timestep_control':dt,
                      'matched_nontrivial_force_phase':phase_match,
                      'energy_budgets':budgets},indent=2,sort_keys=True))
    print('CONTROL CHECKS PASS (energy integration uses sampled diagnostics)')


if __name__=='__main__':
    main()
