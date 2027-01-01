"""Independently check frozen SiO2_04 cohort and matching constraints."""
import csv
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
summary={}
for line in (ROOT/'sources'/'raw'/'SiO2_04_summary.txt').read_text(encoding='utf-8').splitlines():
    f=line.split(', ',8)
    assert len(f)==9 and f[0] not in summary
    summary[f[0]]=f

eligible=[]
for identifier,f in summary.items():
    if f[7]=='2' and 'Electronic convergence reached: False' in f[1]:
        eligible.append(identifier)
with (HERE/'silica04_selection.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==42
assert len({row['identifier'] for row in rows})==len(rows)
assert set(eligible)=={row['identifier'] for row in rows if row['status']=='electronic_false'}
triplets=defaultdict(list)
sg=Counter()
max_difference=Decimal(0)
for row in rows:
    triplets[row['triplet']].append(row)
    f=summary[row['identifier']]
    assert f[7]=='2' and f[3]==row['space_group'] and Decimal(f[5])==Decimal(row['initial_volume'])
    failure=summary[row['failure_id']]
    assert failure[7]=='2' and 'Electronic convergence reached: False' in failure[1]
    difference=abs(Decimal(f[5])-Decimal(failure[5]))/Decimal(failure[5])
    assert difference<=Decimal('0.05')
    max_difference=max(max_difference,difference)
    assert row['space_group_match']==str(f[3]==failure[3])
    sg[(row['status'],row['space_group_match'])]+=1
    if row['status']=='electronic_false':
        assert row['identifier']==row['failure_id']
    elif row['status']=='ionic_limit':
        assert 'Electronic convergence reached: True' in f[1] and 'Ionic convergence reached: False' in f[1]
    elif row['status']=='clean':
        assert f[1]=='' and f[2].endswith(' eV')
    else:
        raise AssertionError(row['status'])
for triplet,group in triplets.items():
    assert {row['status'] for row in group}=={'clean','ionic_limit','electronic_false'}
    assert len({row['failure_id'] for row in group})==1
print('all eligible explicit electronic-false six-atom cases',len(eligible))
print('triplets',len(triplets),'unique trajectories',len(rows),'space_group_counts',dict(sg))
print('maximum_relative_initial_volume_difference',max_difference)
print('Independent matching checks PASS')
