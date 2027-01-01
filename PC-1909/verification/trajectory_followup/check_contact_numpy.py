"""Independent vectorized check of first force and periodic-contact events.

Uses 27 images after wrapping each fractional difference. The reciprocal bound
is checked at every examined frame so that no image outside this cube can be
closer than 0.75 Å. Inputs are the frozen 03 and 04 trajectory samples.
"""
import ast
import csv
import itertools
import json
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'
OFFSETS=np.array(list(itertools.product((-1,0,1),repeat=3)),dtype=float)
LEFT,RIGHT=np.triu_indices(6,1)

def earliest(path,limit):
    with path.open(encoding='utf-8') as f:
        d=json.load(f)
    n=len(d['structure'])
    forces=np.asarray(d['forces'],dtype=float)
    finite_atoms=np.isfinite(forces).all(axis=2)
    if not finite_atoms[0].all() or np.any(~finite_atoms.any(axis=1)):
        raise ValueError('initial force unknown or a frame has no finite atomic force')
    norms=np.linalg.norm(forces,axis=2)
    maxforce=np.where(finite_atoms,norms,-np.inf).max(axis=1)
    threshold=max(10.0,2*float(maxforce[0]))
    hits=np.flatnonzero(maxforce>=threshold)
    first_force=int(hits[0])+1 if len(hits) else None
    stop=min(n,limit) if limit is not None else n
    first_contact=None
    max_reciprocal_bound=0.0
    for begin in range(0,stop,100):
        segment=d['structure'][begin:min(begin+100,stop)]
        lattice=np.array([s['lattice']['matrix'] for s in segment],dtype=float)
        fractional=np.array([[x['abc'] for x in s['sites']] for s in segment],dtype=float)
        inverse=np.linalg.inv(lattice)
        bound=0.75*np.linalg.norm(inverse,axis=1)
        max_reciprocal_bound=max(max_reciprocal_bound,float(np.max(bound)))
        if np.any(bound>=1.5):
            raise ValueError('27-image sufficiency bound failed at frame '+str(begin+1))
        delta=fractional[:,LEFT,:]-fractional[:,RIGHT,:]
        delta-=np.rint(delta)
        fractional_images=delta[:,:,None,:]+OFFSETS[None,None,:,:]
        cart=np.einsum('fpki,fij->fpkj',fractional_images,lattice,optimize=True)
        near=np.any(np.einsum('...i,...i->...',cart,cart)<0.75**2,axis=(1,2))
        if np.any(near):
            first_contact=begin+int(np.flatnonzero(near)[0])+1
            break
    return n,first_force,first_contact,max_reciprocal_bound

def optional_int(value):
    return int(value) if value not in ('',None) else None

expected03={}
with (HERE/'silica_explore_output.txt').open(encoding='utf-8') as f:
    for line in f:
        if line.startswith('{'):
            row=ast.literal_eval(line)
            expected03[row['id']]=row
with (HERE/'silica04_features.csv').open(newline='',encoding='utf-8') as f:
    expected04=list(csv.DictReader(f))

total=0
global_bound=0.0
for batch,items in [('03',list(expected03.values())),('04',expected04)]:
    checked=0
    for row in items:
        if row.get('error'):
            continue
        identifier=row['id'] if batch=='03' else row['identifier']
        expected_contact=optional_int(row['first_contact'])
        expected_force=optional_int(row['first_force_event'])
        expected_n=optional_int(row['frames'])
        path=RAW/(identifier+'_silica.json' if batch=='03' else identifier+'_silica04.json')
        n,force,contact,bound=earliest(path,expected_contact)
        assert (n,force,contact)==(expected_n,expected_force,expected_contact),(identifier,n,force,contact,expected_n,expected_force,expected_contact)
        global_bound=max(global_bound,bound)
        checked+=1
        print(batch,identifier,'frames',n,'force',force,'contact',contact,'max_reciprocal_bound',format(bound,'.8g'))
    print('batch',batch,'independently_checked',checked,'selected',len(items))
    total+=checked
print('Independent numpy force/contact check PASS',total,'objects',
      'maximum_reciprocal_bound',format(global_bound,'.8g'),'< 1.5')
