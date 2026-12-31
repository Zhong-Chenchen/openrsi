"""Equal-time-block summary of a budget archive from budgets.py."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from budgets import EXTRA, OBS, PAIRS, TERMS


COLUMNS = TERMS + ['solver_minus_full', 'endpoint', 'closure']


def average(samples):
    """Trapezoid over an inclusive, equispaced interval."""
    return (samples[1:]+samples[:-1]).mean(axis=0)/2


def block_means(series, dt, length):
    steps = round(length/dt)
    intervals = len(series)-1
    if not steps or intervals % steps or abs(steps*dt-length) > 1e-9:
        raise ValueError('Require an integral number of steps and full blocks')
    mid = (series[1:]+series[:-1])/2
    mean = mid.reshape(-1, steps, *series.shape[1:]).mean(axis=1)
    value, pump, damping, full, projected = np.moveaxis(mean, -1, 0)
    endpoint = np.diff(series[::steps,:,:,0], axis=0)/length
    # If the realized Ito martingale, quadrature and splitting errors were
    # zero, the projected drift would give the endpoint exactly.
    closure = endpoint+projected-pump-damping
    return np.concatenate([mean, (projected-full)[...,None],
                           endpoint[...,None], closure[...,None]], axis=-1)


def se(blocks):
    return blocks.std(axis=0, ddof=1)/np.sqrt(len(blocks))


def stats(archive, start=100.):
    for label, expected in [('obs', OBS), ('terms', TERMS), ('extra_names', EXTRA), ('pair_names', PAIRS)]:
        assert list(archive[label]) == expected
    times = archive['t']
    first = np.flatnonzero(np.isclose(times, start, rtol=0., atol=1e-10)).item()
    times = times[first:]
    dt = times[1]-times[0]
    assert np.allclose(np.diff(times), dt) and dt > 0
    assert np.isclose(times[-1]-times[0], 500.)
    series, pair, extra = [archive[key][first:] for key in ['table', 'pair', 'extra']]
    params = {k: archive[k].item() for k in ('M','nu','alpha','q','kmin','kmax','seed','dt','size')}
    cutoffs = archive['cutoffs']
    filters = [(typ, int(K)) for typ in ['sharp', 'gaussian'] for K in cutoffs]
    assert series.shape == (len(times),len(filters),len(OBS),len(TERMS))
    blocks = {width: block_means(series, dt, width) for width in [25, 50, 100, 250]}
    mean = blocks[50].mean(axis=0)
    for rows in blocks.values():
        np.testing.assert_allclose(rows.mean(axis=0), mean, atol=2e-11, rtol=1e-10)
    sampling = block_means(series[::2], 2*dt, 500)[0]-mean
    projection = series[:,:,:,4]-series[:,:,:,3]
    fields = dict(mean=mean, first250=blocks[250][0], last250=blocks[250][1],
                  se25=se(blocks[25]), se50=se(blocks[50]), se100=se(blocks[100]),
                  double_spacing_minus_mean=sampling)
    values = []
    for j,(kind,K) in enumerate(filters):
        for col,name in enumerate(OBS):
            row = dict(filter=kind, K=K, observable=name)
            for label, data in fields.items():
                row[label] = data[j,col].tolist()
            row['projection_rms'] = np.sqrt(average(projection[:,j,col]**2))
            row['projection_max_abs'] = float(abs(projection[:,j,col]).max())
            values.append(row)
    M, Z4, D0, full, projected, Zloss, Eloss = average(extra)
    A = 6*params['q']*M
    summary = dict(M=M, Z4=Z4, flatness=Z4/M**2, A=A, D0=D0,
                   full_drift=full, solver_drift=projected,
                   full_drift_max_abs=float(abs(extra[:,3]).max()),
                   solver_drift_max_abs=float(abs(extra[:,4]).max()),
                   Z_damping_magnitude=Zloss, E_damping_magnitude=Eloss,
                   Z4_endpoint=(extra[-1,1]-extra[0,1])/(times[-1]-times[0]))
    summary['Z4_closure'] = summary['Z4_endpoint']-projected-A+D0
    comparison = []
    for k,K in enumerate(cutoffs):
        j = k+len(cutoffs)
        mg, qg, shift, R = average(pair[:,j])
        c, r, d = qg/params['q'], mg/M, shift/(params['q']*M)
        B, S = mean[j,3], mean[j,5]
        Lb, Ls = -B[2], -S[2]
        gram = (D0+R)*(3*Lb-R)-4*Ls*Ls
        g0 = extra[:,2]
        R0 = pair[:,j,3]
        gap = ((g0+R0)*(-3*series[:,j,3,2]-R0)-4*series[:,j,5,2]**2)/g0**2
        assert min(gap) >= -1e-10 and gram >= -1e-10*D0**2
        assert 2*(1-c)*(1-r)-1e-12 <= 2*(1-c-r+d) <= 4*min(1-c,1-r)+1e-12
        comparison.append(dict(K=int(K), c=c, r=r, d=d, e_star=2*(1-c-r+d),
                               B_over_M2=B[0]/M**2, R0_over_A=R/A,
                               Gram_over_D0_squared=gram/D0**2,
                               minimum_instantaneous_Gram_over_D0_squared=float(gap.min()),
                               increment_loss_over_2A=(D0-4*Ls+3*Lb)/A,
                               C_loss_over_bound=-mean[j,2,2]/((4*params['alpha']+3*params['nu']*K*K)*B[0])))
        assert 0 <= comparison[-1]['C_loss_over_bound'] <= 1+1e-10
    paired = []
    for j, (kind,K) in enumerate(filters):
        for left, right in [('C','B'), ('S','B'), ('C','S')]:
            delta = blocks[50][:,j,OBS.index(left),3]-blocks[50][:,j,OBS.index(right),3]
            paired.append(dict(filter=kind,K=K,contrast=left+'-'+right,mean=delta.mean(),se50=se(delta)))
    out = dict(parameters=params, start=times[0], end=times[-1], snapshot_dt=dt,
               frames=len(times), columns=COLUMNS, global_summary=summary,
               gaussian_pair=comparison, flux_contrasts=paired, rows=values)
    return out, blocks[25], filters


def save(path, start, stem):
    with np.load(path) as archive:
        out, short, filters = stats(archive, start)
    with stem.with_suffix('.csv').open('w',newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['start','end','filter','K','observable',*COLUMNS])
        for i,block in enumerate(short):
            for j,(kind,K) in enumerate(filters):
                for k,name in enumerate(OBS):
                    writer.writerow([start+25*i,start+25*(i+1),kind,K,name,*block[j,k]])
    stem.with_suffix('.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps(out['global_summary']))
    for row in out['rows']:
        if row['K'] in (3,4,6,12,32) and row['observable'] in ('C','B','S'):
            print(row['filter'],row['K'],row['observable'],
                  ' '.join(f'{a:.6g} +/- {b:.3g}' for a,b in zip(row['mean'][1:],row['se50'][1:])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive',type=Path)
    parser.add_argument('stem',type=Path)
    parser.add_argument('--start',type=float,default=100.)
    args = parser.parse_args()
    save(args.archive,args.start,args.stem)
