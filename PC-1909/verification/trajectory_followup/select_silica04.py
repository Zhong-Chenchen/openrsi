"""Freeze all six-atom electronic-false SiO2_04 cases and matched controls."""
import csv
import hashlib
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'sources'/'raw'/'SiO2_04_summary.txt'
SEED='PC1909-silica04-validation-20270101'
groups={'clean':[],'ionic_limit':[],'electronic_false':[]}
for line in SOURCE.read_text(encoding='utf-8').splitlines():
    f=line.split(', ',8)
    if len(f)!=9 or f[7]!='2':
        continue
    identifier,message,energy,sg0,sg1,vol0,vol1,nfu,steps=f
    if 'Electronic convergence reached: False' in message:
        status='electronic_false'
    elif 'Electronic convergence reached: True' in message and 'Ionic convergence reached: False' in message:
        status='ionic_limit'
    elif message=='' and energy.endswith(' eV') and steps.isdigit():
        status='clean'
    else:
        continue
    digest=hashlib.sha256((SEED+'|'+identifier).encode()).hexdigest()
    groups[status].append({'id':identifier,'sg':sg0,'volume':Decimal(vol0),'steps':steps,'digest':digest})
assert {key:len(value) for key,value in groups.items()}=={'clean':47,'ionic_limit':257,'electronic_false':14}
used={'clean':set(),'ionic_limit':set()}
selected=[]
for rank,failure in enumerate(sorted(groups['electronic_false'],key=lambda x:x['digest']),1):
    selected.append((rank,'electronic_false',failure,failure))
    for status in ('clean','ionic_limit'):
        candidates=[c for c in groups[status] if c['id'] not in used[status]
                    and abs(c['volume']-failure['volume'])<=Decimal('0.05')*failure['volume']]
        if not candidates:
            print('missing_control',rank,status,failure['id'])
            continue
        choice=min(candidates,key=lambda c:(c['sg']!=failure['sg'],abs(c['volume']-failure['volume']),c['id']))
        used[status].add(choice['id'])
        selected.append((rank,status,choice,failure))
output=HERE/'silica04_selection.csv'
with output.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(('triplet','status','identifier','failure_id','space_group','failure_space_group',
                'space_group_match','initial_volume','failure_volume','absolute_volume_diff','summary_steps','url'))
    for rank,status,item,failure in selected:
        suffix=item['id'].removeprefix('SiO2_04_')
        url='https://storage.googleapis.com/gresearch/crystal-relaxations/SiO2_04/data/04_'+suffix+'.json'
        w.writerow((rank,status,item['id'],failure['id'],item['sg'],failure['sg'],
                    item['sg']==failure['sg'],item['volume'],failure['volume'],
                    abs(item['volume']-failure['volume']),item['steps'],url))
print('seed',SEED)
print('eligible populations', {k:len(v) for k,v in groups.items()})
print('selected',len(selected))
print('space_group_matches',dict(Counter(status for _,status,item,failure in selected if item['sg']==failure['sg'])))
print('max_absolute_volume_difference_A3',max(abs(item['volume']-failure['volume']) for _,status,item,failure in selected if status!='electronic_false'))
print('max_relative_volume_difference',max(abs(item['volume']-failure['volume'])/failure['volume'] for _,status,item,failure in selected if status!='electronic_false'))
print('selection_sha256',hashlib.sha256(output.read_bytes()).hexdigest())
print('summary_sha256',hashlib.sha256(SOURCE.read_bytes()).hexdigest())
