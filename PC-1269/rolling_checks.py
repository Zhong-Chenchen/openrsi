#!/usr/bin/env python3
"""Retrospective rolling-origin checks with a fixed 0.1 training-RMS threshold."""
import argparse
import json
from pathlib import Path

import numpy as np
import adversarial as model
import analyze

SPLITS = (1940., 1950., 1960., 1970., 1980., 1990., 2000., 2010.)


def run(time, motion, split, q, count, seed):
    t, observed = analyze.envelope(time, motion, 8., .848)
    edge = split - 4.
    training = (t >= 1905.-1e-7) & (t <= edge+1e-7)
    target = (t >= split+5.-1e-7) & (t <= split+11.5+1e-7)
    condition = np.argmin(abs(t-edge))
    assert abs(t[condition]-edge) < 1e-7
    assert t[training][-1]+4 <= split+1e-7
    assert t[target][0]-4 >= split-1e-7
    rms = float(np.sqrt(np.mean(abs(observed[training])**2)))
    raw = time[(time >= split-8.-1e-7) & (time <= split+15.5+1e-7)]
    sim_t = raw[80:-80]
    cond_i = np.argmin(abs(sim_t-edge))
    target_i = np.flatnonzero((sim_t >= split+5.-1e-7) & (sim_t <= split+11.5+1e-7))
    assert np.allclose(sim_t[target_i],t[target])
    offsets = np.rint((sim_t[target_i]-sim_t[cond_i])/model.DT).astype(int)
    covariance = model.covariance_lags(8.,.848,q,1.,int(offsets.max()))
    scale = rms/np.sqrt(covariance[0].real)
    gain = covariance[offsets]/covariance[0].real
    rng = np.random.default_rng(seed)
    hits = 0
    for start in range(0,count,200):
        n = min(200,count-start)
        raw_data = model.trajectories(raw,q,1.,.848,scale,n,rng)
        _, sim = analyze.envelope(raw,raw_data,8.,.848)
        adjusted = sim[:,target_i] + (observed[condition]-sim[:,cond_i])[:,None]*gain[None,:]
        minimum = np.min(abs(adjusted),axis=1)
        hits += np.count_nonzero(minimum <= .1*rms)
    obs_min_index = np.argmin(abs(observed[target]))
    obs_min = float(abs(observed[target][obs_min_index]))
    return {'split_year': split, 'Q': q, 'seed': seed, 'forcing_correlation_years':1.,
            'training_centers':[float(t[training][0]),float(t[training][-1])],
            'conditioning_center':float(t[condition]),
            'conditioning_value_mas':[float(observed[condition].real),float(observed[condition].imag)],
            'target_centers':[float(t[target][0]),float(t[target][-1])],
            'training_rms_mas':rms,'threshold_mas':.1*rms,
            'observed_minimum_mas':obs_min,
            'observed_minimum_year':float(t[target][obs_min_index]),
            'observed_hit':bool(obs_min <= .1*rms),
            'conditional_hit_probability':model.binomial(int(hits),count)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--simulations',type=int,default=5000)
    parser.add_argument('--seed',type=int,default=7561269)
    args=parser.parse_args()
    time,motion,_=analyze.read_c01()
    report={'description':'Retrospective rolling-origin sensitivities; modern revised C01, overlapping histories and no aggregate significance test.',
            'settings':{}}
    for iq,q in enumerate((50,127)):
        for j,split in enumerate(SPLITS):
            label=f'Q{q}_{int(split)}'
            report['settings'][label]=run(time,motion,split,q,args.simulations,args.seed+iq*100000+j*1000)
            print(f'Completed {label}',flush=True)
    Path('results/rolling-checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
