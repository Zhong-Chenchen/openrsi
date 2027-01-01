"""Apply the frozen volume descriptor to the selected six-atom SiO2 paths."""
import csv
import json
from collections import Counter,defaultdict
from pathlib import Path
from analyze import features

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/'sources'/'raw'/'trajectory_followup'
summary={}
for line in (ROOT/'sources'/'raw'/'SiO2_03_summary.txt').read_text(encoding='utf-8').splitlines():
    row=line.split(', ',8)
    assert len(row)==9 and row[0] not in summary
    summary[row[0]]=row
with (HERE/'silica_selection.csv').open(newline='',encoding='utf-8') as f:
    selected=list(csv.DictReader(f))

records=[]
for sample in selected:
    row=dict(sample)
    path=RAW/(sample['identifier']+'_silica.json')
    if not path.exists():
        row['error']='missing_file'
    else:
        try:
            stats,first,force0,e0=features(path,summary[sample['identifier']])
            row.update(stats)
            row['error']=''
        except (ValueError,KeyError,TypeError,IndexError,json.JSONDecodeError) as exc:
            row['error']=type(exc).__name__+': '+str(exc)
    records.append(row)
fields=[]
for row in records:
    for key in row:
        if key not in fields: fields.append(key)
with (HERE/'silica_features.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)

print('selected',len(records),'errors',dict(Counter(r['error'] for r in records if r['error'])))
groups=defaultdict(list)
for r in records:
    groups[(r['status'],r['split'])].append(r)
for key,group in sorted(groups.items()):
    valid=[r for r in group if not r['error']]
    tail=[r for r in valid if r['window']>=20]
    rolling=[r for r in valid if r['frames']>=100]
    print('GROUP',key,'selected',len(group),'valid',len(valid),
          'tail_evaluable',len(tail),'tail_cycles',sum(r['tail_volume_cycle'] is True for r in tail),
          'rolling_evaluable',len(rolling),'rolling_detected',sum(r['first_cycle_end'] is not None for r in rolling))
    print(' space_groups',dict(Counter(r['space_group'] for r in group)))
    print(' initial_volume_range_A3',min(float(r['initial_volume']) for r in group),max(float(r['initial_volume']) for r in group))
    for threshold in (0.1,0.25,0.5,1.0):
        count=sum(r['tail_volume_ratio'] is not None and r['tail_volume_amplitude']>=0.001
                  and r['tail_volume_ratio']<=threshold for r in tail)
        print(' ratio_threshold',threshold,'tail_cycles',count,'denominator',len(tail))
    for r in group:
        if r['error']:
            print(' ',r['identifier'],'ERROR',r['error'])
        else:
            print(' ',r['identifier'],'frames',r['frames'],'tail_ratio',r['tail_volume_ratio'],
                  'tail_amplitude',r['tail_volume_amplitude'],'tail_cycle',r['tail_volume_cycle'],
                  'first_detect_end',r['first_cycle_end'],'end_force',r['force_end'])
