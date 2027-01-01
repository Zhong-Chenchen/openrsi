"""Describe the unique clean-to-ionic-limit pair in the frozen sample.

This analysis was added after seeing the frozen classifier result. It is an
exploratory description, not an independently prespecified hypothesis test.
"""
import itertools
import json
import math
import statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
RAW=ROOT/'sources'/'raw'/'trajectory_followup'
ID='Li15Si4_02_600044'

def force_norms(forces):
    return [math.sqrt(sum(x*x for x in vector)) for vector in forces]

def min_image_displacement(a,b,lattice):
    # Use the later cell and search 125 images around componentwise wrapping.
    delta=[x-y-round(x-y) for x,y in zip(a,b)]
    candidates=[]
    for offset in itertools.product(range(-2,3),repeat=3):
        frac=[delta[i]+offset[i] for i in range(3)]
        cart=[sum(frac[i]*lattice[i][j] for i in range(3)) for j in range(3)]
        candidates.append(sum(x*x for x in cart))
    return math.sqrt(min(candidates))

def geometry_rms(s1,s2):
    matrix=s2['lattice']['matrix']
    distances=[min_image_displacement(a['abc'],b['abc'],matrix)
               for a,b in zip(s1['sites'],s2['sites'])]
    return math.sqrt(statistics.fmean(x*x for x in distances))

def force_cos(a,b):
    aa=[x for row in a for x in row]
    bb=[x for row in b for x in row]
    dot=sum(x*y for x,y in zip(aa,bb))
    denom=math.sqrt(sum(x*x for x in aa)*sum(x*x for x in bb))
    return dot/denom if denom else None

def describe(arm):
    with (RAW/(ID+'_'+arm+'.json')).open(encoding='utf-8') as f:
        data=json.load(f)
    structures=data['structure']
    forces=data['forces']
    energies=data['e_fr_energy']
    n=len(structures)
    print('ARM',arm,'frames',n,'atoms',len(structures[0]['sites']))
    for frame in (1,2,10,13,14,15,20,50,100,112,113,114,180,181,182,500,1000,1998,1999,2000):
        if frame>n:
            continue
        i=frame-1
        print('frame',frame,'volume_A3',format(structures[i]['lattice']['volume'],'.9f'),
              'max_force_eV_A',format(max(force_norms(forces[i])),'.9f'),
              'energy_eV_atom',format(energies[i]/len(structures[i]['sites']),'.9f'))
    if n<2000:
        return
    start=n-200
    vols=[s['lattice']['volume'] for s in structures[start:]]
    phase0=vols[::2]
    phase1=vols[1::2]
    print('tail200_volume_phase0_mean_min_max',statistics.fmean(phase0),min(phase0),max(phase0))
    print('tail200_volume_phase1_mean_min_max',statistics.fmean(phase1),min(phase1),max(phase1))
    print('tail200_volume_phase_difference',abs(statistics.fmean(phase0)-statistics.fmean(phase1)))
    ds1=[]
    ds2=[]
    cos=[]
    for i in range(n-100,n):
        ds1.append(geometry_rms(structures[i],structures[i-1]))
        ds2.append(geometry_rms(structures[i],structures[i-2]))
        cos.append(force_cos(forces[i],forces[i-1]))
    print('tail100_index_matched_rms_A_lag1_mean_min_max',statistics.fmean(ds1),min(ds1),max(ds1))
    print('tail100_index_matched_rms_A_lag2_mean_min_max',statistics.fmean(ds2),min(ds2),max(ds2))
    print('tail100_force_cosine_lag1_mean_min_max',statistics.fmean(cos),min(cos),max(cos))

for arm in ('default','p'):
    describe(arm)
