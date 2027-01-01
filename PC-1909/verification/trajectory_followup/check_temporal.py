"""Independently check the frozen volume rule using rolling sums."""
import csv
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'

def signature(values):
    one=math.fsum(abs(values[i]-values[i-1]) for i in range(2,len(values)))
    two=math.fsum(abs(values[i]-values[i-2]) for i in range(2,len(values)))
    amplitude=(one/(len(values)-2))/(math.fsum(values)/len(values))
    return amplitude,(two/one if one else None)

def first_detection(values):
    if len(values)<100:
        return None
    one=math.fsum(abs(values[i]-values[i-1]) for i in range(2,100))
    two=math.fsum(abs(values[i]-values[i-2]) for i in range(2,100))
    total=math.fsum(values[:100])
    for start in range(len(values)-99):
        if one>0 and (one/98)/(total/100)>=0.001 and two/one<=0.25:
            return start+100
        if start+100 < len(values):
            old=start+2
            new=start+100
            one+=abs(values[new]-values[new-1])-abs(values[old]-values[old-1])
            two+=abs(values[new]-values[new-2])-abs(values[old]-values[old-2])
            total+=values[new]-values[start]
    return None

with (HERE/'features.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
checked=0
for row in rows:
    for arm in ('default','p'):
        path=RAW/(row['identifier']+'_'+arm+'.json')
        if row[arm+'_error']:
            continue
        with path.open(encoding='utf-8') as f:
            data=json.load(f)
        volumes=[s['lattice']['volume'] for s in data['structure']]
        width=min(200,len(volumes)//2)
        amplitude,ratio=signature(volumes[-width:])
        expected_amplitude=float(row[arm+'_tail_volume_amplitude'])
        assert math.isclose(amplitude,expected_amplitude,rel_tol=1e-9,abs_tol=1e-12)
        stored_ratio=row[arm+'_tail_volume_ratio']
        assert (ratio is None and not stored_ratio) or math.isclose(ratio,float(stored_ratio),rel_tol=1e-9,abs_tol=1e-10)
        detected=first_detection(volumes)
        expected=int(row[arm+'_first_cycle_end']) if row[arm+'_first_cycle_end'] else None
        assert detected==expected,(row['identifier'],arm,detected,expected)
        checked+=1
print('Independent temporal checks PASS',checked,'arms')
