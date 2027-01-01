"""Inventory non-finite numeric entries in selected SiO2 force arrays."""
import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup'
for batch in ('03','04'):
    selection=HERE/('silica_selection.csv' if batch=='03' else 'silica04_selection.csv')
    suffix='silica' if batch=='03' else 'silica04'
    with selection.open(newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    counts=Counter()
    for row in rows:
        path=RAW/(row['identifier']+'_'+suffix+'.json')
        if not path.exists():
            counts[(row['status'],'missing')]+=1
            continue
        with path.open(encoding='utf-8') as f:
            d=json.load(f)
        affected=[]
        components=0
        for i,frame in enumerate(d['forces'],1):
            bad=sum(not math.isfinite(float(v)) for atom in frame for v in atom)
            if bad:
                affected.append(i)
                components+=bad
        counts[(row['status'],'objects')]+=1
        if affected:
            counts[(row['status'],'with_nonfinite')]+=1
            print(batch,row['identifier'],row['status'],'frames',len(d['forces']),
                  'nonfinite_frames',affected,'nonfinite_components',components)
    print('BATCH',batch,dict(counts))
