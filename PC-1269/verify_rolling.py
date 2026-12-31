#!/usr/bin/env python3
"""Check rolling sample boundaries, direct fits and independent 2010 reruns."""
import json
import numpy as np

import analyze
from verify_adversarial import direct


def main():
    rolling=json.load(open('results/rolling-checks.json'))['settings']
    reference=json.load(open('results/adversarial.json'))['settings']
    time,motion,_=analyze.read_c01()
    t,z=analyze.envelope(time,motion,8.,.848)
    for key,case in rolling.items():
        split=case['split_year']
        assert abs(case['training_centers'][1]+4-split)<1e-7
        assert abs(case['target_centers'][0]-4-(split+1))<1e-7
        training=(t>=1905.-1e-7)&(t<=split-4.+1e-7)
        target=(t>=split+5.-1e-7)&(t<=split+11.5+1e-7)
        rms=np.sqrt(np.mean(abs(z[training])**2))
        assert abs(rms-case['training_rms_mas'])<1e-8
        j=np.flatnonzero(target)[np.argmin(abs(z[target]))]
        assert abs(t[j]-case['observed_minimum_year'])<1e-7
        assert abs(abs(z[j])-case['observed_minimum_mas'])<1e-8
        independent=direct(time,motion,float(t[j]),8.,.848)
        assert abs(independent-z[j])<2e-8
        assert case['observed_hit']==bool(abs(z[j])<=.1*rms)
        print(f'PASS {key}: train through {split:g}, target minimum '
              f'{t[j]:.2f}, independent direct-fit error={abs(independent-z[j]):.3g}')
    for q in (50,127):
        roll=rolling[f'Q{q}_2010']['conditional_hit_probability']
        base=reference[f'8y_0.848cpy_Q{q}_Tf1y']['thresholds']['0.1']['conditional_probability']
        p1,p2=roll['fraction'],base['fraction']
        se=np.sqrt(p1*(1-p1)/roll['n']+p2*(1-p2)/base['n'])
        assert abs(p1-p2)<=5*se+.002,(q,p1,p2,se)
        print(f'PASS Q{q} 2010 independent seeds: rolling={roll["count"]}/{roll["n"]}, '
              f'original={base["count"]}/{base["n"]}, combined_se={se:.6f}')
    print('PASS rolling checks; retrospective, not an official checker')


if __name__=='__main__':
    main()
