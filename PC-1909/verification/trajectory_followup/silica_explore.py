"""Post hoc force-blowup and short-contact scan in selected SiO2 archives.

Thresholds were chosen after observing terminal force summaries. They are
descriptive and have not been validated on a new independent sample.
"""
import csv
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'
CONTACT=0.75
MAX_CANDIDATES=5000

def cross(a,b):
    return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def any_short_contact(structure):
    """Return True/False/None using a reciprocal-vector bound for all images."""
    lattice=structure['lattice']['matrix']
    volume=dot(lattice[0],cross(lattice[1],lattice[2]))
    if not math.isfinite(volume) or abs(volume)<1e-12:
        return None
    reciprocal=[[x/volume for x in cross(lattice[1],lattice[2])],
                [x/volume for x in cross(lattice[2],lattice[0])],
                [x/volume for x in cross(lattice[0],lattice[1])]]
    bounds=[CONTACT*math.sqrt(dot(v,v)) for v in reciprocal]
    sites=structure['sites']
    for a,b in itertools.combinations(sites,2):
        delta=[x-y for x,y in zip(a['abc'],b['abc'])]
        ranges=[range(math.ceil(-d-bound-1e-12),math.floor(-d+bound+1e-12)+1)
                for d,bound in zip(delta,bounds)]
        sizes=[len(r) for r in ranges]
        if math.prod(sizes)>MAX_CANDIDATES:
            return None
        for shift in itertools.product(*ranges):
            frac=[d+s for d,s in zip(delta,shift)]
            cart=[sum(frac[i]*lattice[i][j] for i in range(3)) for j in range(3)]
            if dot(cart,cart)<CONTACT**2:
                return True
    return False

def main():
    with (HERE/'silica_selection.csv').open(newline='',encoding='utf-8') as f:
        selected=list(csv.DictReader(f))
    groups=defaultdict(list)
    for row in selected:
        path=RAW/(row['identifier']+'_silica.json')
        result={'id':row['identifier'],'status':row['status'],'split':row['split']}
        if not path.exists():
            result['error']='missing'
            groups[row['status']].append(result)
            continue
        with path.open(encoding='utf-8') as f:
            data=json.load(f)
        forces=[]
        nonfinite=[]
        for i,frame in enumerate(data['forces'],1):
            finite=[math.sqrt(sum(float(v)**2 for v in atom)) for atom in frame
                    if all(math.isfinite(float(v)) for v in atom)]
            if not finite:
                raise ValueError('no finite atomic force at frame '+str(i))
            if len(finite)!=len(frame):
                nonfinite.append(i)
            forces.append(max(finite))
        if nonfinite and nonfinite[0]==1:
            raise ValueError('initial force threshold unknown')
        threshold=max(10.0,2*forces[0])
        result['frames']=len(forces)
        result['force_threshold']=threshold
        result['first_force_event']=next((i+1 for i,v in enumerate(forces) if v>=threshold),None)
        result['nonfinite_force_frames']=nonfinite
        result['force_first_may_be_earlier']=bool(nonfinite and
            (result['first_force_event'] is None or nonfinite[0]<result['first_force_event']))
        result['first_contact']=None
        result['first_undetermined']=None
        for i,structure in enumerate(data['structure']):
            contact=any_short_contact(structure)
            if contact is None and result['first_undetermined'] is None:
                result['first_undetermined']=i+1
            if contact is True:
                result['first_contact']=i+1
                break
        groups[row['status']].append(result)
        print(result)
    for status,items in sorted(groups.items()):
        valid=[x for x in items if 'error' not in x]
        print('GROUP',status,'selected',len(items),'valid',len(valid),
              'force_events',sum(x['first_force_event'] is not None for x in valid),
              'short_contact_events',sum(x['first_contact'] is not None for x in valid),
              'any_undetermined_before_stop',sum(x['first_undetermined'] is not None for x in valid))

if __name__=='__main__':
    main()
