"""Freeze the six-atom SiO2 outcome-stratified trajectory sample."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'sources'/'raw'/'SiO2_03_summary.txt'
SEED='PC1909-silica-20270101'
groups={'clean':[],'ionic_limit':[],'electronic_false':[]}
for line in SOURCE.read_text(encoding='utf-8').splitlines():
    fields=line.split(', ',8)
    if len(fields)!=9 or fields[7]!='2':
        continue
    identifier,message,energy,sg0,sg1,vol0,vol1,nfu,steps=fields
    if 'Electronic convergence reached: False' in message:
        status='electronic_false'
    elif 'Electronic convergence reached: True' in message and 'Ionic convergence reached: False' in message:
        status='ionic_limit'
    elif message=='' and energy.endswith(' eV') and steps.isdigit():
        status='clean'
    else:
        continue
    digest=hashlib.sha256((SEED+'|'+identifier).encode()).hexdigest()
    groups[status].append((digest,identifier,sg0,vol0,steps))
assert {k:len(v) for k,v in groups.items()}=={'clean':44,'ionic_limit':271,'electronic_false':12}
with (HERE/'silica_selection.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(('status','split','rank','identifier','digest','space_group','initial_volume','summary_steps','url'))
    for status,items in groups.items():
        for rank,(digest,identifier,sg,volume,steps) in enumerate(sorted(items)[:12],1):
            suffix=identifier.removeprefix('SiO2_03_')
            url='https://storage.googleapis.com/gresearch/crystal-relaxations/SiO2_03/data/03_'+suffix+'.json'
            w.writerow((status,'discovery' if rank%2 else 'holdout',rank,identifier,digest,sg,volume,steps,url))
print('seed',SEED)
print('eligible populations', {k:len(v) for k,v in groups.items()})
print('selected',len(groups)*12)
print('selection_sha256',hashlib.sha256((HERE/'silica_selection.csv').read_bytes()).hexdigest())
print('summary_sha256',hashlib.sha256(SOURCE.read_bytes()).hexdigest())
