"""Evaluate frozen force and contact rules on SiO2_04 matched controls."""
import csv
import json
import math
from collections import Counter,defaultdict
from pathlib import Path
from silica_explore import any_short_contact

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'

def measure(sample):
    row=dict(sample)
    path=RAW/(row['identifier']+'_silica04.json')
    if not path.is_file():
        row['error']='missing_file'
        return row
    try:
        with path.open(encoding='utf-8') as f:
            data=json.load(f)
        n=len(data['structure'])
        if n==0 or n!=len(data['forces']) or n!=len(data['stress']) or n!=len(data['e_fr_energy']):
            raise ValueError('empty or unaligned frame arrays')
        if n!=int(sample['summary_steps']):
            raise ValueError('summary/trajectory frame count mismatch')
        for structure,forces in zip(data['structure'],data['forces']):
            species=Counter(s['species'][0]['element'] for s in structure['sites'])
            if species!=Counter({'Si':2,'O':4}) or len(forces)!=6:
                raise ValueError('unexpected composition or force count')
        forces=[]
        nonfinite=[]
        for frame_index,frame in enumerate(data['forces'],1):
            finite=[math.sqrt(sum(float(v)**2 for v in atom)) for atom in frame
                    if all(math.isfinite(float(v)) for v in atom)]
            if not finite:
                raise ValueError('no finite atomic force at frame '+str(frame_index))
            if len(finite)!=len(frame):
                nonfinite.append(frame_index)
            forces.append(max(finite))
        if nonfinite and nonfinite[0]==1:
            raise ValueError('initial force threshold unknown')
        threshold=max(10.0,2*forces[0])
        force_event=next((i+1 for i,v in enumerate(forces) if v>=threshold),None)
        contact_event=None
        first_unknown=None
        for i,structure in enumerate(data['structure']):
            contact=any_short_contact(structure)
            if contact is None and first_unknown is None:
                first_unknown=i+1
            if contact is True:
                contact_event=i+1
                break
        row.update({'error':'','frames':n,'first_force':forces[0],
                    'force_threshold':threshold,'first_force_event':force_event,
                    'nonfinite_force_frames':','.join(map(str,nonfinite)),
                    'force_first_may_be_earlier':bool(nonfinite and (force_event is None or nonfinite[0]<force_event)),
                    'force_lead_returned_frames':n-force_event if force_event else None,
                    'first_contact':contact_event,
                    'contact_lead_returned_frames':n-contact_event if contact_event else None,
                    'first_contact_indeterminate':first_unknown,
                    'terminal_force':forces[-1]})
    except (ValueError,KeyError,TypeError,IndexError,json.JSONDecodeError) as exc:
        row['error']=type(exc).__name__+': '+str(exc)
    return row

with (HERE/'silica04_selection.csv').open(newline='',encoding='utf-8') as f:
    samples=list(csv.DictReader(f))
records=[measure(sample) for sample in samples]
fields=[]
for row in records:
    for key in row:
        if key not in fields:fields.append(key)
with (HERE/'silica04_features.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)

print('selected',len(records),'errors',dict(Counter(r['error'] for r in records if r['error'])))
groups=defaultdict(list)
for row in records:
    groups[row['status']].append(row)
for status,group in sorted(groups.items()):
    valid=[r for r in group if not r['error']]
    print('GROUP',status,'selected',len(group),'valid',len(valid),
          'space_group_matches',sum(r['space_group_match']=='True' for r in group))
    for event in ('force','contact'):
        events=[r for r in valid if r['first_'+event+('_event' if event=='force' else '')] is not None]
        print(' ',event,'ever',len(events),'before_last',sum(r[event+'_lead_returned_frames']>=1 for r in events),
              'lead_ge_5',sum(r[event+'_lead_returned_frames']>=5 for r in events),
              'lead_ge_10',sum(r[event+'_lead_returned_frames']>=10 for r in events))
    print(' contact_indeterminate',sum(r['first_contact_indeterminate'] is not None for r in valid))
    both=[r for r in valid if r['first_force_event'] is not None and r['first_contact'] is not None]
    print(' both_events',len(both),'force_first',sum(r['first_force_event']<r['first_contact'] for r in both),
          'same_frame',sum(r['first_force_event']==r['first_contact'] for r in both),
          'contact_first',sum(r['first_force_event']>r['first_contact'] for r in both))
    for r in group:
        if r['error']:
            print(' ',r['identifier'],'ERROR',r['error'])
        else:
            print(' ',r['identifier'],'frames',r['frames'],'force',r['first_force_event'],
                  'force_lead',r['force_lead_returned_frames'],'contact',r['first_contact'],
                  'contact_lead',r['contact_lead_returned_frames'],
                  'indeterminate',r['first_contact_indeterminate'])
