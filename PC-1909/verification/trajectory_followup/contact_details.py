"""Describe atom pairs at first verified SiO2 short-contact frames."""
import ast
import csv
import itertools
import json
import math
from collections import Counter
from pathlib import Path
from silica_explore import cross,dot,CONTACT

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'

def shortest_below_threshold(structure):
    lattice=structure['lattice']['matrix']
    determinant=dot(lattice[0],cross(lattice[1],lattice[2]))
    reciprocal=[[x/determinant for x in cross(lattice[1],lattice[2])],
                [x/determinant for x in cross(lattice[2],lattice[0])],
                [x/determinant for x in cross(lattice[0],lattice[1])]]
    bounds=[CONTACT*math.sqrt(dot(v,v)) for v in reciprocal]
    sites=structure['sites']
    best=None
    for i,j in itertools.combinations(range(len(sites)),2):
        delta=[a-b for a,b in zip(sites[i]['abc'],sites[j]['abc'])]
        ranges=[range(math.ceil(-d-r-1e-12),math.floor(-d+r+1e-12)+1) for d,r in zip(delta,bounds)]
        for shift in itertools.product(*ranges):
            frac=[d+s for d,s in zip(delta,shift)]
            cart=[sum(frac[k]*lattice[k][q] for k in range(3)) for q in range(3)]
            distance=math.sqrt(dot(cart,cart))
            if distance<CONTACT and (best is None or distance<best[0]):
                best=(distance,i,j,shift)
    return best

events=[]
for line in (HERE/'silica_explore_output.txt').read_text(encoding='utf-8').splitlines():
    if line.startswith('{'):
        row=ast.literal_eval(line)
        if row.get('first_contact') is not None:
            events.append(('03',row['id'],row['status'],row['first_contact'],row['frames'],row['first_force_event']))
with (HERE/'silica04_features.csv').open(newline='',encoding='utf-8') as f:
    for row in csv.DictReader(f):
        if row.get('first_contact'):
            events.append(('04',row['identifier'],row['status'],int(row['first_contact']),
                           int(row['frames']),int(row['first_force_event']) if row['first_force_event'] else None))
out=[]
for batch,identifier,status,frame,n,force_event in events:
    suffix='silica' if batch=='03' else 'silica04'
    with (RAW/(identifier+'_'+suffix+'.json')).open(encoding='utf-8') as f:
        data=json.load(f)
    structure=data['structure'][frame-1]
    contact=shortest_below_threshold(structure)
    assert contact is not None
    distance,i,j,shift=contact
    species=[structure['sites'][k]['species'][0]['element'] for k in (i,j)]
    finite=[(math.sqrt(sum(v*v for v in atom)),idx) for idx,atom in enumerate(data['forces'][frame-1])
            if all(math.isfinite(v) for v in atom)]
    maxforce,index=max(finite)
    out.append((batch,identifier,status,frame,n,n-frame,force_event,
                '-'.join(sorted(species)),i+1,j+1,distance,shift,index+1,index in (i,j),maxforce))
with (HERE/'contact_details.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(('batch','identifier','status','contact_frame','total_frames','returned_frames_remaining',
                'force_event','pair_species','site_i_1based','site_j_1based','distance_A','image_shift',
                'max_finite_force_site_1based','max_force_site_in_pair','max_finite_force_eV_A'))
    w.writerows(out)
print('contact_events',len(out),'pair_species',dict(Counter(row[7] for row in out)))
print('max_finite_force_site_in_contact_pair',sum(row[13] for row in out),'of',len(out))
for row in out:
    print(*row)
