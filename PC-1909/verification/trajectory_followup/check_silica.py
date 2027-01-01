"""Independently verify SiO2 geometry classifications and denominators."""
import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'

def classify_window(values):
    n=len(values)
    one=math.fsum(abs(values[i]-values[i-1]) for i in range(2,n))
    two=math.fsum(abs(values[i]-values[i-2]) for i in range(2,n))
    amplitude=one/(n-2)/(math.fsum(values)/n)
    ratio=two/one if one else None
    return amplitude,ratio,(one>0 and amplitude>=0.001 and ratio<=0.25)

with (HERE/'silica_features.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
counts=Counter()
for row in rows:
    status=row['status']
    counts[(status,'selected')]+=1
    if row['error']:
        counts[(status,'error')]+=1
        continue
    with (RAW/(row['identifier']+'_silica.json')).open(encoding='utf-8') as f:
        data=json.load(f)
    volumes=[float(s['lattice']['volume']) for s in data['structure']]
    n=len(volumes)
    assert n==int(row['frames'])==int(row['summary_steps'])
    counts[(status,'valid')]+=1
    if n>=40:
        counts[(status,'tail_evaluable')]+=1
        amplitude,ratio,flag=classify_window(volumes[-min(200,n//2):])
        assert math.isclose(amplitude,float(row['tail_volume_amplitude']),rel_tol=1e-9,abs_tol=1e-12)
        assert (ratio is None and not row['tail_volume_ratio']) or math.isclose(ratio,float(row['tail_volume_ratio']),rel_tol=1e-9,abs_tol=1e-10)
        assert str(flag)==row['tail_volume_cycle']
        counts[(status,'tail_positive')]+=int(flag)
    if n>=100:
        counts[(status,'rolling_evaluable')]+=1
        detection=None
        for start in range(n-99):
            if classify_window(volumes[start:start+100])[2]:
                detection=start+100
                break
        expected=int(row['first_cycle_end']) if row['first_cycle_end'] else None
        assert detection==expected,(row['identifier'],detection,expected)
        counts[(status,'rolling_positive')]+=int(detection is not None)
        if status=='clean' and detection is not None:
            print('CLEAN_FALSE_TRIGGER',row['identifier'],'detection',detection,'clean_end',n)

for status in ('clean','ionic_limit','electronic_false'):
    print(status,{field:counts[(status,field)] for field in
                  ('selected','valid','error','tail_evaluable','tail_positive','rolling_evaluable','rolling_positive')})
print('Independent SiO2 temporal classification PASS')
