"""Analyze frozen matched-start JSON trajectories without external packages."""
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / 'sources' / 'raw' / 'trajectory_followup'
sys.path.insert(0, str(ROOT / 'verification' / 'li15_budget'))
from baseline import classify, read_arm

def volume_signature(volumes):
    if len(volumes) < 3:
        return None
    a1 = statistics.fmean(abs(volumes[i] - volumes[i-1]) for i in range(2,len(volumes)))
    a2 = statistics.fmean(abs(volumes[i] - volumes[i-2]) for i in range(2,len(volumes)))
    mean_v = statistics.fmean(volumes)
    amplitude = a1 / mean_v
    ratio = a2 / a1 if a1 else None
    flag = ratio is not None and amplitude >= 0.001 and ratio <= 0.25
    return amplitude, ratio, flag

def first_window(volumes):
    for start in range(len(volumes)-99):
        amplitude, ratio, flag = volume_signature(volumes[start:start+100])
        if flag:
            return start+1, start+100
    return None

def determinant(m):
    return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
            - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
            + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))

def features(path, summary):
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open(encoding='utf-8') as f:
        data=json.load(f)
    arrays=[data[k] for k in ('structure','forces','stress','e_fr_energy')]
    lengths=[len(a) for a in arrays]
    if not lengths[0] or len(set(lengths)) != 1:
        raise ValueError('unaligned or empty arrays: '+str(lengths))
    n=lengths[0]
    expected_steps = int(summary[8]) if summary[8].isdigit() else None
    if expected_steps != n:
        raise ValueError('summary steps %s != frames %s' % (expected_steps,n))
    first=arrays[0][0]
    nsites=len(first['sites'])
    if any(len(s['sites']) != nsites for s in arrays[0]) or any(len(f) != nsites for f in arrays[1]):
        raise ValueError('site/force count varies between frames')
    vols=[float(s['lattice']['volume']) for s in arrays[0]]
    if any(not math.isfinite(v) or v <= 0 for v in vols):
        raise ValueError('nonpositive or nonfinite volume')
    det_error=max(abs(abs(determinant(s['lattice']['matrix']))-v) for s,v in zip(arrays[0],vols))
    forces=[]
    nonfinite_force_frames=[]
    for frame_index,frame in enumerate(arrays[1],1):
        finite_atoms=[math.sqrt(sum(float(v)**2 for v in force)) for force in frame
                      if all(math.isfinite(float(v)) for v in force)]
        if not finite_atoms:
            raise ValueError('no finite atom force at frame '+str(frame_index))
        if len(finite_atoms)!=len(frame):
            nonfinite_force_frames.append(frame_index)
        # With missing components this is only a lower bound on the true maximum.
        forces.append(max(finite_atoms))
    stress=[]
    for frame in arrays[2]:
        components=[float(v) for row in frame for v in row]
        if not all(math.isfinite(v) for v in components):
            raise ValueError('nonfinite stress component')
        stress.append(max(abs(v) for v in components))
    energies=[float(e) for e in arrays[3]]
    if not all(math.isfinite(v) for series in (forces,stress,energies) for v in series):
        raise ValueError('nonfinite force, stress or energy')
    w=min(200,n//2)
    sig=volume_signature(vols[-w:]) if w>=20 else None
    first_detect=first_window(vols)
    result={'sha256':digest,'frames':n,'nsites':nsites,'vol0':vols[0], 'vol_end':vols[-1],
            'max_det_error':det_error,'force0':forces[0],'force_end':forces[-1],
            'force_max':max(forces),'nonfinite_force_frames':','.join(map(str,nonfinite_force_frames)),
            'stress0':stress[0],'stress_end':stress[-1],
            'stress_max':max(stress),'energy0_per_atom':energies[0]/nsites,
            'energy_end_per_atom':energies[-1]/nsites,'window':w,
            'tail_force_gt_001':sum(v > 0.01 for v in forces[-w:])/w if w else None,
            'tail_volume_amplitude':sig[0] if sig else None,
            'tail_volume_ratio':sig[1] if sig else None,
            'tail_volume_cycle':sig[2] if sig else None,
            'first_cycle_start':first_detect[0] if first_detect else None,
            'first_cycle_end':first_detect[1] if first_detect else None}
    for step in (100,500,1000):
        result['force_at_'+str(step)]=forces[step-1] if n>=step else None
    return result, first, arrays[1][0], energies[0]

def first_frame_match(left,right):
    a,b=left,right
    sa,sb=a['sites'],b['sites']
    if len(sa)!=len(sb):
        return False,None,None,False
    species_ok=all(x['species']==y['species'] for x,y in zip(sa,sb))
    lattice=max(abs(x-y) for ra,rb in zip(a['lattice']['matrix'],b['lattice']['matrix']) for x,y in zip(ra,rb))
    frac=max(abs((x-y)-round(x-y)) for aa,bb in zip(sa,sb) for x,y in zip(aa['abc'],bb['abc']))
    return species_ok and lattice<=1e-6 and frac<=1e-6,lattice,frac,species_ok

def main():
    with (HERE/'selection.csv').open(newline='',encoding='utf-8') as f:
        selected=list(csv.DictReader(f))
    arms={'default':read_arm('default'),'p':read_arm('p')}
    records=[]
    for sample in selected:
        identifier=sample['identifier']
        pair={'identifier':identifier,'transition':sample['transition'],'split':sample['split'],
              'rank':sample['rank']}
        loaded={}
        for arm in ('default','p'):
            path=RAW/(identifier+'_'+arm+'.json')
            summary=arms[arm][identifier]
            pair[arm+'_status']=classify(summary)
            if not path.is_file():
                pair[arm+'_error']='missing_file'
                continue
            try:
                stats,structure,force0,e0=features(path,summary)
                loaded[arm]=(structure,force0,e0)
                pair.update({arm+'_'+key:value for key,value in stats.items()})
                pair[arm+'_error']=''
            except (ValueError,KeyError,TypeError,IndexError,json.JSONDecodeError) as exc:
                pair[arm+'_error']=type(exc).__name__+': '+str(exc)
        if len(loaded)==2:
            match,lat,frac,species=first_frame_match(loaded['default'][0],loaded['p'][0])
            pair.update({'first_match':match,'first_lattice_maxdiff':lat,
                         'first_frac_maxdiff':frac,'first_species_match':species,
                         'first_force_component_maxdiff':max(abs(x-y) for a,b in zip(loaded['default'][1],loaded['p'][1]) for x,y in zip(a,b)),
                         'first_energy_absdiff':abs(loaded['default'][2]-loaded['p'][2])})
        records.append(pair)
    fields=[]
    for row in records:
        for key in row:
            if key not in fields:
                fields.append(key)
    with (HERE/'features.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    print('selected_pairs',len(records))
    print('valid_pairs',sum('first_match' in r for r in records))
    print('first_frame_identity_matches',sum(r.get('first_match') is True for r in records))
    print('errors',dict(Counter((arm,r.get(arm+'_error')) for r in records for arm in ('default','p') if r.get(arm+'_error'))))
    groups=defaultdict(list)
    for r in records:
        groups[(r['transition'],r['split'])].append(r)
    for key,group in sorted(groups.items()):
        valid=[r for r in group if r.get('first_match') is True]
        print('group',key,'selected',len(group),'matched_valid',len(valid))
        for arm in ('default','p'):
            hits=[r for r in valid if r.get(arm+'_tail_volume_cycle') is True]
            detected=[r for r in valid if r.get(arm+'_first_cycle_end') is not None]
            print(' ',arm,'tail_cycles',len(hits),'earliest_window_detected',len(detected),
                  'median_end_force',statistics.median(r[arm+'_force_end'] for r in valid) if valid else None,
                  'median_frames',statistics.median(r[arm+'_frames'] for r in valid) if valid else None)
            for threshold in (0.1,0.25,0.5,1.0):
                count=sum(r[arm+'_tail_volume_ratio'] is not None and r[arm+'_tail_volume_amplitude']>=0.001 and r[arm+'_tail_volume_ratio']<=threshold for r in valid)
                print('   ratio_threshold',threshold,'count',count)
        for r in valid:
            print(' ',r['identifier'],'frames',r['default_frames'],r['p_frames'],
                  'tail_cycle',r['default_tail_volume_cycle'],r['p_tail_volume_cycle'],
                  'ratio',r['default_tail_volume_ratio'],r['p_tail_volume_ratio'],
                  'first_detect',r['default_first_cycle_end'],r['p_first_cycle_end'],
                  'end_force',r['default_force_end'],r['p_force_end'],
                  'end_energy_diff_p_minus_default_per_atom',r['p_energy_end_per_atom']-r['default_energy_end_per_atom'])

if __name__ == '__main__':
    main()
